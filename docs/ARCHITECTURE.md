# HackFlow AI architecture

**TEAM TECH · Open Innovation · Round 2**

The unit of work is a student's event. It links the roster selected for that event to its deadlines, project files, college requirements and form attempts. Each login owns a separate workspace. Teammates are records shared by consent within that workspace. They do not automatically get accounts or access.

## 1. Runtime components

```mermaid
flowchart TD
  UI[Student browser] -->|Same origin| API[FastAPI and static assets]
  API --> Guard[Session, owner and CSRF checks]
  Guard --> Events[Events and tasks]
  Guard --> Forms[Form attempts]
  Guard --> Vault[Documents and exports]
  Guard --> QA[Workspace questions]
  Events --> Import[Public import and OCR]
  Import --> Match[Local label classifier]
  Forms --> Match
  Events --> Repo[Store]
  Forms --> Repo
  Vault --> Repo
  QA --> Repo
  Repo --> DB[(SQLite WAL)]
  Worker[Optional email worker] --> Repo
  Worker --> SMTP[TLS SMTP]
```

`hackflow/app.py` creates the service, attaches middleware, serves `static/` and binds JSON and multipart routes. The browser loads a snapshot from `GET /api/state`. After a mutation, it refreshes the snapshot before closing the active editor. Dates, status histories, choices, team references, reminder offsets and project checks are enforced in `domain.py`. The assistant can propose changes but the editor requires a save.

## 2. Import and review

```mermaid
flowchart TD
  Input{Source} -->|Public URL| Web[HTTPS and public address checks]
  Input -->|File| Type[Type and size validation]
  Input -->|Paste| Text[Bounded plain text]
  Web --> HTML[Schema.org or visible HTML]
  Web -->|Brochure| Type
  HTML --> Text
  Type --> Read[Text extraction or English OCR]
  Read --> Text
  Text --> Extract[Labels, date spans and classifier]
  Extract --> Preview[Source and editable suggestions]
  Preview --> Review{Save and validate}
  Review -->|Duplicate or error| Preview
  Review -->|Valid| Commit[Commit event and tasks together]
```

Public pages, including Unstop-style pages, must expose readable content without a login or scripts. The importer validates each redirect and pins the connection to a resolved public IP while retaining hostname verification. A page that needs client rendering can be pasted or supplied as a screenshot. For a dated interval, the closing timestamp is the deadline. Date-only reminders use 09:00 in the workspace zone. The initial zone is Asia/Kolkata. Correct unusual date formats manually.

The domain compares the normalized URL and title/organizer, dropping known tracking parameters and distinguishing different known start years. It checks again under the write lock. Selected requirements split on lines or semicolons. A bad deadline rolls back the event and all generated tasks. Event status is an editable vocabulary with history because students can join mid-round. Form transitions use a stricter state machine.

## 3. Form approval and evidence

```mermaid
flowchart TD
  Visible[Inspect visible questions] --> Match[Profile, numbered teammate and event]
  Match --> Draft[Draft or Autofilled]
  Draft --> Review{Validate required answers}
  Review -->|Missing| Draft
  Review -->|Ready| Preview[Awaiting Approval]
  Preview -->|Edit| Draft
  Preview -->|Approve local practice| Local[Create private receipt]
  Local --> Submitted[Submitted]
  Preview -->|Approve external| Packet[Awaiting confirmation]
  Packet -->|New section| Draft
  Packet -->|Explicit failure| Failure[Submission Failed]
  Failure --> Draft
  Packet -->|User transfers packet| Fill[Companion fills supported controls]
  Fill --> Human[Student reviews and submits on Google]
  Human --> Proof{Matching evidence}
  Proof -->|Absent| Packet
  Proof -->|Receipt or attested file| Submitted
  Submitted -->|Local receipt or independent Google read| Verified[Verified]
```

`Autofilled` describes populated draft fields. It says nothing about delivery. The companion uses Manifest V3 and a user click on the active responder tab. The user transfers visible questions as JSON to the template editor and approved answers back to the companion. It checks the exact form, labels and control types. Only the form URL and nonce are kept in extension session storage for confirmation. There is no automatic Submit click. Files, inaccessible sections, ambiguous controls and sign-in remain manual.

A standard confirmation must match the form response path, handoff nonce, message and time. A student can instead attest to a versioned proof linked to the event. Both are user-provided evidence. Independent Google verification requires an authorized form read, response ID, respondent email, timing and matching event-name answer. Without access, the record stays Submitted. A practice receipt is verifiable only as local test evidence and never changes college approval. No integration writes to a college portal.

## 4. Identity and data protection

```mermaid
sequenceDiagram
  participant U as Browser
  participant A as FastAPI
  participant S as Store
  participant D as SQLite
  U->>A: Sign in with origin and application header
  A->>S: Look up account and compare scrypt hash
  S->>D: Save session digest, expiry and CSRF value
  A-->>U: HttpOnly cookie and CSRF value
  U->>A: Save item with cookie, CSRF and revision
  A->>S: Resolve unexpired session and owner
  S->>D: Check owner, record and revision
  alt Valid update
    S->>D: Encrypt payload and commit next revision
    A-->>U: Saved item
  else Missing, stale or invalid
    A-->>U: Reject or ask for refresh
  end
```

| Table | Key and data |
| --- | --- |
| accounts | Random ID, unique login, salted password hash, demo flag and creation time |
| sessions | SHA-256 digest, owning account, CSRF value and Unix expiry |
| records | Owner, kind and record ID form the primary key. Revision and encrypted JSON follow. |
| file_versions | Owner, document ID and version identify encrypted bytes and filename. Media, byte count and time support storage checks. |
| receipts | One entry per owner and attempt, with a per-owner unique receipt ID and encrypted evidence |
| email_delivery | Owner and task/time digest deduplicate worker deliveries |
| key_check | One encrypted sentinel detects use of the wrong key at startup |

All workspace tables link to the account with cascading deletion. Profile and settings use the fixed ID `main` within the owner. Other record links are validated by the application. SQLite foreign keys do not inspect encrypted JSON. Transactions use WAL, a 12-second busy timeout, `BEGIN IMMEDIATE` for writes and optimistic revisions. The additive v2 migration verifies a legacy encrypted record before installing a key check. A missing key alongside an existing database prevents initialization.

## 5. Deployment target

```mermaid
flowchart TD
  Client[HTTPS browser] --> Edge[Railway public domain and TLS]
  Git[GitHub main] --> Image[Dockerfile at repository root]
  Image --> API[One Uvicorn process on PORT]
  Edge --> API
  Health[Railway health check] -->|GET /healthz| API
  API --> Volume[Persistent mount /data]
  Volume --> DB[(workspace.sqlite3 and WAL)]
  Volume --> Key[vault.key]
  API -->|User initiated| Backup[Encrypted portable backup]
```

This topology was deployed to [Railway](https://hackflow-ai-production-caed056c.up.railway.app) with one replica and a 500 MB volume at /data. The live restart check recovered both the encrypted document and saved event. See [the verification record](LIVE_VERIFICATION.md). The image contains English OCR and drops privileges before serving traffic. The integrated process works without SMTP or an external model. The optional worker belongs only on a trusted installation with the same store and configured SMTP. Browser notifications need both permission and an open app.

## Implementation choices

| Pattern | Implementation and trade-off |
| --- | --- |
| Application factory | `create_app` accepts an isolated directory and host list. Tests get a fresh store without a second architecture. |
| Repository | `Store.find/all/put` centralize owner scoping, revision checks and encryption. File streams and receipt rows use parameterized SQL in their services. |
| Service layer | `save_record`, `save_document`, `prepare` and `ready_attempt` enforce business rules across routes. |
| Strategy | Exact labels and remembered mappings take priority. `label_model.predict` selects cached TF-IDF matching or abstains in rules-only mode. Both return suggestions for review. |
| Adapters | Public HTML, OCR, the browser companion, optional Ollama and SMTP each handle an external format separately. |
| State machine | `forms.py` and the stage route constrain reviews, approvals, failures, captures and verification. Unique receipts and revisions prevent repeated confirmation. |

## Capacity and failure boundaries

One SQLite writer, one process and one persistent volume are deliberate prototype limits. The workspace snapshot decrypts all current records. A large history increases response time and memory. File encryption, backup and OCR also use memory. Benchmark locally before increasing limits. Separate busy work from web requests with a bounded queue if OCR becomes frequent. Paginate events and activity before expanding account size. Move transactional metadata to PostgreSQL with owner constraints, files to encrypted object storage, and rate counters and jobs to shared services before running multiple replicas. Test migration with per-owner counts, decrypted sample hashes and receipt uniqueness, then cut over under a write freeze with a rollback snapshot.

