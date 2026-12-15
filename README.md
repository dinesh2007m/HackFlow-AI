# HackFlow AI

**TEAM TECH · ActTrident AI Hackathon 2026 · Round 2 · Open Innovation**

A student who registers for a hackathon may still need a college form, permission, proof and several round submissions. HackFlow keeps this work in one event record. It reuses a consented team roster and tracks the difference between a proposed answer, a handoff, a receipt and independent verification.

DINESH M (team leader), SAKTHIVEL V and Gowtham J · Bannari Amman Institute of Technology

[Open the live app](https://hackflow-ai-production-caed056c.up.railway.app) · [Watch or download the 4:30 demo](https://raw.githubusercontent.com/dinesh2007m/HackFlow-AI/main/docs/HackFlow-AI-Demo.mp4) · [Public source](https://github.com/dinesh2007m/HackFlow-AI) · [Architecture and five diagrams](docs/ARCHITECTURE.md) · [Security](docs/SECURITY.md) · [Test report](docs/TEST_REPORT.md) · [Benchmarks](docs/BENCHMARKS.md) · [Demo script](docs/DEMO_SCRIPT.md) · [AI disclosure](docs/AI_DISCLOSURE.md)

**Release status** — Local and Docker workflows passed, including file recovery after a container restart. The [public HTTPS service](https://hackflow-ai-production-caed056c.up.railway.app) passed signup, event import, restart recovery, fresh login and a private practice submission. See [live evidence](docs/LIVE_VERIFICATION.md). The [verification run](https://github.com/dinesh2007m/HackFlow-AI/actions/runs/49499403925) includes a clean checkout, browser tests, public source comparison and dependency audit.

## Judge walkthrough

Choose **Explore a demo workspace** for isolated fictional data. In My hackathons, choose **Import event → Use fictional announcement → Extract details**. Check the source, three deadlines and suggested field matches. Choose Team Meridian, save the event, and try the local practice form. Close the session and use the demo button again for a fresh copy. Use fictional information throughout.

## Implementation

One FastAPI application serves the HTML, JavaScript and CSS interface. Domain services handle forms, tasks, event extraction, notifications and evidence. An owner-scoped SQLite store encrypts record contents and versioned files with Fernet. Python 3.12 was used for testing. Install Tesseract with English data for image OCR. No paid provider or API key is needed.

A local TF-IDF nearest-neighbour model compares field labels with hand-authored examples. Match scores are text similarity, never a measured probability of correctness. Setting `HACKFLOW_MATCHER=rules` disables model suggestions. Workspace questions use deterministic record queries. Optional Ollama summaries require consent. OpenAI Codex assisted with engineering, testing and documentation.

## System and database setup

Use Python 3.12, pip and a current desktop browser. Clone the repository or extract a source archive. The optional companion requires a Chromium browser with permission to load an unpacked extension. Use a writable directory with room for the SQLite database, encrypted files and backups.

Copy `.env.example` to `.env` for local overrides. Keep the default loopback host for local testing. The default local web address is http://127.0.0.1:8000. Running `python -m hackflow.init_db` initializes the database and key without starting the server. Normal startup performs the same work. Back up an existing instance and its key together before migration. An existing encrypted store without the matching key will fail closed.

## Start on Windows

1. Install Python 3.11 or newer. Extract the entire ZIP into a writable folder.
2. Open **Start-HackFlow.bat**. The first launch installs the dependencies and opens the app in your browser. Keep the terminal window open while using it.
3. Choose **Explore a demo workspace** for fictional records or **Create account** for your own workspace. Accounts are local to this installation.

If the browser does not open, visit **http://127.0.0.1:8000** on the same computer. The virtual environment and database are created automatically. On Windows the launcher uses the Python launcher or the python command.

## Start from a terminal

From the extracted project directory, run the following on macOS or Linux.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python run.py --open
```

On Windows PowerShell, the equivalent commands are below.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py --open
```

## Try one complete workflow

1. In the demo, open **Form assistant → Prepare form**. Choose **Orbit Buildathon** and **College event registration**.
2. Check the roll number, event name, team and teammate email. Choose **Preview answers → Approve practice submission → Verify practice receipt**. The practice receiver creates a real local receipt. Practice submissions are labeled separately and never update college approvals.
3. For your own records, enter **Settings → Edit profile**, add consenting teammates and create a team. Under **My hackathons → Import event**, paste an announcement or select a brochure. Review the extracted dates, select the team and save. Each dated item becomes a task.
4. Use the event workspace to add round deliverables, proof, notes and project links. Under **College**, track separate logger requests, On-Duty applications and Activity Points. Add custom round-specific requirements in Settings. Message drafts can be edited, saved per event and copied for sending.

## Use a college Google Form

1. In **Form assistant → Add template**, paste a Google Forms responder link and choose **Inspect accessible form**. Review the labels, required flags and options. A short link can be inspected first. For a restricted form, open it with your authorized account and use the expanded responder URL in the template.
2. For signed-in or multi-section forms, open your Chrome or Edge extensions page, enable Developer mode and select **Load unpacked**. Choose this project's **extension** directory. Open the Google responder tab and use **Inspect visible section**. Paste its output into the template and select **Add captured questions**. Store only forms you are permitted to use.
3. Select the event and prepare answers. Review missing information and suggested files. Under **Field mapping**, you can choose the correct source and remember that choice. **Member 1** refers to the first additional teammate in the saved event roster. Confirm the numbering against the college form.
4. Select **Preview answers → Approve Google Forms handoff → Open reviewed form**. Supported fields with known prefill IDs are included in the link. For other supported controls, copy the approved answer packet into the companion and select **Fill visible section**. Inspect later sections and use **Add next visible section** in the open handoff when necessary.
5. Complete sign-in, file uploads, remaining controls and the final **Submit** on Google. To capture a standard English confirmation, use the companion in the same tab where you filled the packet, select **Read confirmation**, then paste it into HackFlow. For a customized or translated confirmation, upload a screenshot or receipt to the event vault, select that file and attest that it shows acceptance.

Opening a form leaves the attempt at **Awaiting confirmation**. A saved confirmation becomes **Submitted**, with its origin shown. Independent **Verified** status for a live response requires authorized Google read access, the API form ID and response ID, a matching collected email, submission time and event-name answer. A token supplied for that check is used once. A recorded provider error permits a retry. Reopening an existing event/form combination opens the same attempt. Google controls responses submitted outside HackFlow.

Google lists get and list operations for respondent responses and documents the pre-filled link workflow. The companion acts only on the tab a user selects. [Forms responses API](https://developers.google.com/workspace/forms/api/reference/rest/v1/forms.responses) · [Pre-filled forms](https://support.google.com/docs/answer/2839588?hl=en) · [Chrome activeTab](https://developer.chrome.com/docs/extensions/develop/concepts/activeTab)

## What is included

| Area | Working features |
| --- | --- |
| Events and calendar | Public-page and structured event import, pasted text, screenshots, PDF brochures, manual entry, duplicate checks, editable timelines, list/table/Kanban/month views and calendar export |
| Profile and teams | Reusable details, custom fields, resumes, consent, permanent and temporary teams, team leaders, event rosters, teammate history, copying and JSON team import/export |
| Project and college work | Separate participation and administration statuses, assigned tasks, per-round deliverables, idea notes, progress, required-document checks, logger IDs and editable correspondence |
| Documents | Encrypted files, event and round links, tags, search, previews, downloads, automatic naming, retained file versions and suggested proof |
| Reminders | Persistent deadlines, configurable offsets, in-app alerts, browser notifications, optional email worker, snooze, dismiss, reschedule and completion |
| Assistant and reporting | Workspace-grounded questions, reviewable commands, conflicts and priority explanations, filtered CSV/Excel reports, printable portfolio, participant-reviewed certificate evidence, global search and dark mode |
| Data controls | Local sign-in, account-scoped access, private sample workspaces, encrypted backups, restore and account deletion |

## Configuration and limits

- **Reminders.** The default time zone is Asia/Kolkata. Date-only items display a date and use 09:00 local time for reminder calculations. The open app checks every minute and catches up on return. Browser notifications need permission. Calendar export creates an ICS snapshot with alarms.
- **Background email.** Copy .env.example to .env and configure the HACKFLOW_SMTP settings for a TLS SMTP service. Enable email in Settings and run `python -m hackflow.worker` in a second terminal using the same environment and data directory. Email requires the computer, worker and connection to remain available. Delivery retries can repeat a message if the worker stops after sending and before recording delivery.
- **OCR and imports.** Screenshot and image-only PDF import needs Tesseract with English language data installed and available on PATH. Text PDFs work with the Python dependencies. Imports inspect the first 20 text pages or up to three scanned pages. Restricted, unavailable or heavily scripted pages may need pasted text. Review extracted dates and ambiguous eligibility rules. Blank fields mean the information still needs checking.
- **Forms and portals.** The companion supports common visible controls. Grids, unusual widgets, ambiguous labels and some conditional questions need manual review. DOM changes at Google can affect matching. College portal approvals are manually tracked. Shared-team editing and automatic portal synchronization are outside this release.
- **Evidence.** The vault accepts files up to 10 MB, with a 150 MB allowance per account. Images and text have inline previews. PDFs show extracted text and Office documents can be downloaded. The reviewed-certificate portfolio records the participant's check against a particular file version and event status. It does not authenticate the issuer.
- **Optional local AI.** Set HACKFLOW_OLLAMA_MODEL to an installed model in a local Ollama service. The summary button asks permission to send event names, statuses, task titles and deadlines to the loopback service. Regular workspace questions use saved records and work offline while the app is running.
- **Persistence.** The instance directory contains SQLite data and the local encryption key. Personal records and file contents are encrypted. The local account email and operational database metadata are readable to the system owner. Keep that directory private. Use **Settings → Download backup** for a passphrase-protected portable copy. Restore into an empty account. Preserve the passphrase. The demo uses a separate temporary account.
- **Operation.** The default is a single-computer deployment. Internet-facing use requires a separately configured HTTPS reverse proxy, trusted hosts, secure cookies, operator backups and operational testing. The project includes the configuration template and an idempotent initialization command, `python -m hackflow.init_db`.

## Railway deployment

The demo runs on a single replacement Railway service pinned to [the verified runtime](https://github.com/dinesh2007m/HackFlow-AI/commit/2f690d28f1ee49dfb86fd0142817032ec9965394). Later documentation and media commits do not change that runtime. For a future update, reconnect the same service to a tested commit and retain its volume. Point it to the root of the main branch, the Dockerfile and railway.toml. Clear obsolete build and start overrides. Attach the existing persistent volume at /data. Take a backup of any existing database and matching key before an upgrade. Configure HACKFLOW_DATA=/data, HACKFLOW_SECURE_COOKIE=1 and HACKFLOW_ALLOWED_HOSTS as the public hostname without scheme or path. Railway supplies PORT. The application checks the mount variable before opening SQLite. Use one replica and /healthz. Test signup, login, document persistence and restart through HTTPS before sharing a public URL.

Railway mounts the data directory at runtime. The Docker entrypoint starts one worker and binds to PORT. Do not use the retired bootstrap loader. The old repository contained a base64 archive instead of a directly importable package. A historical Procfile referenced `hackflow.app` before that package existed in the root tree. Those are verified packaging defects. The original Railpack preparation log was inaccessible, so the exact cause of that earlier build failure remains undetermined.

A local container rehearsal uses a named development volume. The following command creates or reuses that volume.

```sh
docker build -t hackflow-local .
docker run --rm -p 127.0.0.1:8000:8000 -v hackflow-development:/data hackflow-local
```

On Railway, the managed volume must be present before startup. Keep its existing key, check the host configuration, set one replica and leave SMTP and Ollama unset for the demonstration. If a previous volume contains an application database at a different path, snapshot it first and migrate the matching database and key as a pair. Do not point a release at a new empty store while older records remain elsewhere.

## API overview

| Route group | Use |
| --- | --- |
| `GET /healthz` | Unauthenticated readiness check with no account data |
| `POST /api/auth/{signup,login,demo,logout,delete}` | Workspace access and session lifecycle |
| `GET /api/state` | Account snapshot, reminder information and CSRF value |
| `/api/records/{kind}` | Create records or update and delete a specific ID with its revision |
| `POST /api/import/{event,file,teams}` | Review an event or import consented team records |
| `/api/forms` | Inspect, prepare, preview, approve, obtain a handoff packet, capture, mark failure or verify |
| `/api/tasks`, `/api/documents` | Snooze, dismiss, save, review and retrieve owner-scoped versions |
| `/api/assistant`, `/api/draft` | Query saved records and prepare text for review |
| `/api/export`, `/api/backup`, `/api/restore` | Reports, team transfer and passphrase-protected recovery |

Mutations require `X-HackFlow: 1`. Authenticated mutations also need the session cookie and `X-CSRF` value. The browser client sends these automatically. Per-account data must never be placed in shared logs.

## Tests

Run the backend tests in the activated environment.

```bash
python -m unittest discover -s tests -v
```

For the additional desktop and mobile Chromium and companion fixture test, run the following. It starts and stops an isolated test server and intercepts external URLs.

```bash
python -m pip install -r requirements-test.txt
python -m playwright install chromium
python tests/browser_smoke.py
```

The backend suite covers sign-in, account isolation, profile and team changes, import and OCR, deadlines, field mappings, multi-section handoffs, receipt checks, concurrent duplicate prevention, reminder delivery, file versions, certificate review, reports and encrypted backup/restore. All tests use fictional data. Google read verification and SMTP delivery use test doubles. Live institutional accounts, email delivery and load with many simultaneous users require separate testing.

For a reproducible walkthrough and additional evidence, run the following from the repository root after installing the test requirements.

```sh
python scripts/judge_walkthrough.py
python scripts/evaluate_labels.py
python scripts/benchmark.py benchmark-local.json
python scripts/check_sources.py
```

## Measured performance

The synthetic local run recorded 332 operations. The workspace API took 48.019 ms at p50 and 52.836 ms at p95. A signed-in dashboard reload took 267.208 ms at p95. Seven in-memory question matches took 1.007 ms at p50. The [raw samples](docs/benchmark-results.json) include the dataset size and platform. These results describe local execution only.

## Release boundaries

The integrated service targets one host and one writer. The companion fills supported visible fields and leaves the final click to the student. College decisions are tracked manually. Independent external verification depends on authorized Google read access. Automatic account recovery, verified emails, distributed throttling and multi-replica operation are outside this prototype. Read the [risk review](docs/SECURITY.md) before handling real student records.
