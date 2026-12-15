# Round 2 verification report

**15 December 2026 · HackFlow AI · TEAM TECH**

[Public repository](https://github.com/dinesh2007m/HackFlow-AI) · [Verified runtime revision](https://github.com/dinesh2007m/HackFlow-AI/commit/d5c1b482b6e4ae7477e5786917906fa857924af3) · [Successful GitHub run 3](https://github.com/dinesh2007m/HackFlow-AI/actions/runs/49499403925)

## Results

| Check | Observed result |
| --- | --- |
| Source recovery | Compared decoded app files with the original ZIP, restored the companion and tests, preserved the original repository history. The current tree runs from readable files. |
| Baseline | All 21 original backend tests passed before changes. |
| Extended backend suite | **31/31 passed** locally in 8.578 seconds and on the GitHub runner in 9.570 seconds. No skips. [Local output](backend-results.txt) |
| Web interface | Chromium passed the 1440 × 945 desktop flow and 390 × 844 mobile navigation and dashboard width check. It exercised event import, team selection, review, receipt, reload and assistant lookup. |
| User journey | All 34 capture checkpoints completed. The local test runs at 1344 × 638. It captured six visible required questions and filled all six in an intercepted HTML fixture. The external attempt stayed Awaiting confirmation after reload. The practice attempt alone reached Verified. [Checkpoints](walkthrough-results.txt) |
| Docker release | A standard Linux runner built the root Dockerfile, started the container, checked HTTP health and static assets, registered a fresh account and wrote an event and synthetic file. After restart, the session worked, the event persisted and decrypted bytes matched. Logout revoked access and a new login succeeded. |
| Dependency and source review | Resolved runtime packages passed pip-audit in run 3. Anonymous raw source downloaded and matched the checkout byte for byte. The source scanner ran in CI. See [selected job output](ci-results.txt) and [security review](SECURITY.md). |
| Local performance | 332 measured operations completed. [Method, timings and qualifications](BENCHMARKS.md) |
| Model checks | 26 authored prompts. [Predictions and abstentions](label-evaluation.txt) |
| Demo video | H.264 with AAC audio, 1344 × 756, 3,240 frames, 270.000 s. FFprobe checked the streams and duration. FFmpeg decoded the entire file without errors. |

## Functional and security coverage

- **Accounts and isolation** — signup, login, logout, password checks, expiration, invalid cookies, HTTPS cookie flags, CSRF errors, cross-site requests, host filtering, private files and foreign event IDs.
- **Data and teams** — profile validation, consent, roster history, team ownership, status conflicts, duplication and rollback of invalid deadlines.
- **Imports** — synthetic URL and Schema.org fixtures, Unstop-style date spans, text, real local OCR for generated images and image-only PDF, malformed URLs, private address rejection, form redirect limits and reviewable suggestions.
- **Form state** — matching, remembered corrections, choices and required answers, conditional sections, file hints, duplicate approval races, failed submissions, wrong confirmation context and owner-authorized response checks with simulated Google responses.
- **Student workflow** — event and task generation, time zones, reminder offsets, snooze, dismiss, completion, mocked email delivery, On-Duty drafts, BIP and college status changes kept separate from drafts.
- **Files and recovery** — invalid and oversized files, versions, certificate review, calendar, Excel, backup contents, failed restore rollback, v1 migration, wrong or missing key and full demo restore into a fresh account.
- **Interface** — the test fails on unhandled page errors and unexpected request failures. An initial unauthenticated state request legitimately returns 401. The fixture intercepts the Google-shaped URL within Playwright. No real form received a response.

## Reproduce

```sh
python -m pip install -r requirements-test.txt
python -m playwright install chromium
python -m unittest discover -s tests -v
python tests/browser_smoke.py
python scripts/judge_walkthrough.py
python scripts/evaluate_labels.py
python scripts/benchmark.py benchmark-local.json
python scripts/check_sources.py
```

Install Tesseract English data to exercise OCR. The local Playwright download endpoint rejected browser downloads. Local runs used an isolated, installed Chromium-based Qt WebEngine view through a loopback compatibility adapter. The GitHub runner separately installed Playwright Chromium and ran the supplied scripts without that adapter. The local test client emitted an HTTPX deprecation warning. The backend passed with the runner's newer packages.

## What the earlier failures revealed

[Run 1](https://github.com/dinesh2007m/HackFlow-AI/actions/runs/49497820546) exposed a stale template list when the next dialog opened immediately. The editor now waits for a state refresh before closing. [Run 2](https://github.com/dinesh2007m/HackFlow-AI/actions/runs/49498852866) passed the walkthrough and image build, then the first HTTP probe received a connection reset during startup. The replacement verifier waits for readiness on both sides of a restart and also compares the recovered file. Run 3 passed both checks.

## Public service

The [live service](https://hackflow-ai-production-caed056c.up.railway.app) passed browser checks on 15 December 2026. The [restart checks](LIVE_VERIFICATION.md) covered account creation, event and task persistence, recovery of the same encrypted demo document, fresh login, workspace isolation and practice verification. The production release is pinned to [2f690d2](https://github.com/dinesh2007m/HackFlow-AI/commit/2f690d28f1ee49dfb86fd0142817032ec9965394), which passed [run 4](https://github.com/dinesh2007m/HackFlow-AI/actions/runs/49500278017).

## What remains unverified

The original Railway service and its build logs were inaccessible. The live tests concern the replacement service. Full byte-for-byte upload recovery was tested in Docker. Live browser recovery used the demo's seeded versioned document. Real access-restricted Unstop pages, live Google API credentials, institutional forms, SMTP delivery, the extension toolbar in a managed browser and a live Ollama model were outside the executed fixtures. No email or student submission was sent. No external platform or real users were load tested.
