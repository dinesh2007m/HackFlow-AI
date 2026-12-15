# HackFlow AI · 04:30 judge walkthrough

TEAM TECH, Bannari Amman Institute of Technology

The video uses timed captures from a running local instance with fictional data, two architecture diagrams and synthetic English narration. No production deployment or institutional submission is shown. The screen sequence includes a scripted transfer of an approved packet into the companion function. The Chrome toolbar itself is outside the recording.

## Prepare and reset

Install the test dependencies and Chromium as described in the README. Run `python scripts/judge_walkthrough.py` from the repository root to reproduce the 34 screen captures in `test-results/frames`. A new temporary database and loopback server start for each run and close afterwards. The script intercepts every request to the six-question fixture and blocks unrelated traffic. Use the offline script for these steps. Never enter the mock URL into a real Google account.

For a shorter manual pitch, start `python run.py`, choose **Explore a demo workspace**, import the built-in Harbour announcement and use the saved local practice template. Each new demo seeds fictional people, five events and a sample certificate. Sign out and enter a new demo to reset the visible workspace. Old demo accounts expire on a later demo creation after eight days. Dates depend on the demo clock.

## Recording cues

Each cue is 7.5 seconds. The first column gives its start time. The final frame ends at 04:30.

| Start | Screen action | Narration |
| --- | --- | --- |
| 00:00.0 | Open the sign-up page. Leave all credentials blank. | Meet Mira. She has three deadlines, two college forms, and one team to organise. |
| 00:07.5 | Choose Explore a demo workspace. | HackFlow brings her dates, tasks and evidence together. These records belong to a fictional demo account. |
| 00:15.0 | Open Teams and point out Team Meridian. | Mira can reuse a team with permission from its members. Each event keeps its own roster. |
| 00:22.5 | Open My hackathons, Import event, then Use fictional announcement. | Here is the Harbour Code Sprint announcement. Mira can also import a public page, brochure or screenshot. |
| 00:30.0 | Extract details and compare the suggested labels with the source. | The local model recognises phrases like files to submit. The score measures how closely the labels match. |
| 00:37.5 | Select Team Meridian and review the location and dates. | Mira checks the date and venue, then assigns Team Meridian. Every suggested field is editable. |
| 00:45.0 | Scroll to Deadlines and reminders. Leave the checklist selected. | Registration and both rounds have different closing times. HackFlow proposes a reminder for each one. |
| 00:52.5 | Save the hackathon. Review the roster and brief. | The saved event now connects three people, a venue and the entry requirements. |
| 01:00.0 | Open Project & tasks. | The deadline list also includes separate tasks for the project deck and repository link. |
| 01:07.5 | Open College and Edit requirements. Mark registration and On-Duty pending, logger and faculty permission requested. | Mira records a logger request and tracks her faculty permission. The college still makes the decision. |
| 01:15.0 | Save requirements. Review the separate statuses. | One place shows what the team requested and which steps still need attention. |
| 01:22.5 | Open Form assistant and review the reusable templates. | The next problem is repeated data entry. Can the team reuse answers without losing control of submission? |
| 01:30.0 | Run the companion inspection on the intercepted six-question fixture. | This offline form has six required questions. The companion reads just the visible section after a user action. |
| 01:37.5 | Add template. Use Paste a visible section from the companion, then Add captured questions. | Mira checks the captured questions before saving the template. The fixture never contacts a college or Google. |
| 01:45.0 | Save template. Choose Prepare form, Harbour Code Sprint and Campus registration. | Choosing an event tells HackFlow which team and which people belong in this form. |
| 01:52.5 | Choose Match answers. Review the student and event fields. | The assistant can distinguish the student, the hackathon, and a numbered teammate. Each suggestion is editable. |
| 02:00.0 | Scroll to the academic discipline and project nickname fields. | Academic discipline maps to the department. The nickname has no dependable match, so the assistant leaves it blank. |
| 02:07.5 | Enter Tidepool and choose Preview answers. | Mira adds Tidepool and reviews all six answers, including the email of her first teammate. |
| 02:15.0 | Choose Approve Google Forms handoff. Keep the approved packet off screen. | Approval releases the answers to the companion. The event remains in the awaiting confirmation state. |
| 02:22.5 | Apply the approved packet to the same offline fixture. Check all six values. | Here are the actual filled fields. Submit is disabled in this fixture. A real form requires a human click. |
| 02:30.0 | Return to Form assistant. Choose the college practice template for Harbour. Match, add Tidepool and preview. | For a safe end to end test, Mira switches to the private practice form. |
| 02:37.5 | Approve practice submission and view the new local receipt. | The practice form stores a local receipt. Mira can check it against the answers she approved. |
| 02:45.0 | Verify the practice receipt. Close the dialog and reload. | After a reload, only the practice entry is verified. The external handoff is still waiting for evidence. |
| 02:52.5 | Open Tasks and reminders. | Open tasks from different events share a timeline. Mira can finish a task or change its deadline. |
| 03:00.0 | Open Notifications and show Snooze and Reschedule. | Reminders use the workspace time zone. Browser notifications need an open app. Email requires a separate worker. |
| 03:07.5 | Open College approvals, Draft a message, Harbour Code Sprint, On-Duty permission and Prepare draft. | Mira checks a permission request built from her event and roster. Nothing is sent automatically. |
| 03:15.0 | Open Document vault and Add document. Select Harbour, Registration proof and fictional receipt.txt. | Mira links a fictional registration receipt to this event. The vault validates the file before storage. |
| 03:22.5 | Choose Add to vault. Open Harbour registration proof and its version history. | The preview shows the saved proof and its version. A later upload preserves the earlier file. |
| 03:30.0 | Ask Which submissions are pending in AI assistant. | The assistant looks up unfinished deliverables. It can find the project deck even without a due date. |
| 03:37.5 | Ask Which team members belong to Harbour Code Sprint. | Asking about this specific event returns the saved roster. These answers come from direct record queries. |
| 03:45.0 | Show the component diagram and follow a request down to storage. | One FastAPI service hosts the interface and checks each request. The database scopes every record to its owner. |
| 03:52.5 | Show the field matching decision diagram. | The model compares labels with training examples on the server. Weak or ambiguous matches go back to the student. |
| 04:00.0 | Open Settings. Show the fictional profile and reminder preferences. | Passwords use a salted hash. The server encrypts record contents and files. Login addresses remain visible to the operator. |
| 04:07.5 | Choose Download backup and leave the passphrase blank. Close the dialog. | A separate passphrase protects exported backups. Recovery requires an empty account to avoid overwriting existing work. |
| 04:15.0 | Open Achievements. Inspect the portfolio totals. | The portfolio summarises participation and awards from saved records. An uploaded certificate still needs review. |
| 04:22.5 | Return to Dashboard and reload the workspace. | Mira started with five events. She now has six, with team details, deadlines and evidence connected. This is HackFlow. |
