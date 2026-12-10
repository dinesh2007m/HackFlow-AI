# HackFlow AI

HackFlow is a private, local web app for students managing hackathons, teammates, deadlines, internal forms, college approvals and participation evidence. The core runs without API keys. It uses a FastAPI backend, SQLite and a browser interface served from the same process.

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

## Tests

Run the backend tests in the activated environment.

```bash
python -m unittest discover -s tests -v
```

For the additional desktop/mobile Chromium and companion fixture test, run the following. It starts and stops an isolated test server and intercepts external URLs.

```bash
python -m pip install -r requirements-test.txt
python -m playwright install chromium
python tests/browser_smoke.py
```

The backend suite covers sign-in, account isolation, profile and team changes, import and OCR, deadlines, field mappings, multi-section handoffs, receipt checks, concurrent duplicate prevention, reminder delivery, file versions, certificate review, reports and encrypted backup/restore. All tests use fictional data. Google read verification and SMTP delivery use test doubles. Live institutional accounts, live email delivery and hosted multi-user deployment require separate integration testing.
