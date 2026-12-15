# Public service verification

**15 December 2026 · [HackFlow AI](https://hackflow-ai-production-caed056c.up.railway.app) · [Readiness endpoint](https://hackflow-ai-production-caed056c.up.railway.app/healthz)**

## Release configuration

- Railway production, single HackFlow service, one replica and one Uvicorn worker. The container listens on port 8000 behind the HTTPS domain.
- The source is pinned to [2f690d2](https://github.com/dinesh2007m/HackFlow-AI/commit/2f690d28f1ee49dfb86fd0142817032ec9965394). [GitHub run 4](https://github.com/dinesh2007m/HackFlow-AI/actions/runs/49500278017) passed the release checks. Later evidence, video and scan changes do not modify the app.
- The attached 500 MB volume is mounted at `/data`. Both `workspace.sqlite3` and `vault.key` use that directory. The service uses `HACKFLOW_SECURE_COOKIE=1` and the exact public hostname for trusted-host checks. The model is the built-in TF-IDF index.
- The connected workspace could not open the previous project, so one replacement HackFlow project was deployed using the existing trial allowance. This is a clean workspace. There was no access to migrate or verify historical hosted records. No other application was changed.

## Browser evidence

| Step | Observed result |
| --- | --- |
| Open public HTTPS address and probe | The sign-up screen, branding and interactive controls loaded. The readiness response returned `{"status":"ok"}`. |
| Create isolated fictional account | Registration opened a new empty workspace. No credentials are retained in this report. |
| Use the fictional announcement | The importer suggested eligibility, team size, deliverables and three deadlines. Saving opened Harbour Code Sprint. |
| Sign out and open a demo | A separate demo showed Mira Vale's fictional records. The version 1 Signal Systems Cup sample certificate decrypted and displayed the fictional award text. |
| Restart the same service | Railway recorded the same mounted volume, shutdown and fresh application startup at approximately 14:20 IST. The deployment returned to SUCCESS. |
| Reload the vault after restart | The existing session reopened the same version, timestamp and preview text. The service could read data written with the previous process's key. |
| Sign in again with the first account | The dashboard showed one tracked Harbour Code Sprint event and five open tasks. The other workspace's sample certificate did not appear in this vault. |
| Cleanup and launch another demo | Only the temporary account created for this test was removed. A fresh demo opened successfully. |
| Test the local practice form on the hosted app | The form populated a fictional roll number and a member field, returned a 92% label similarity for academic discipline and left the nickname blank. Approval and receipt verification reached Verified submission in the private practice flow. The session was then signed out. |

The live checks used the browser interface. No external Google Form received data. The local and CI walkthroughs used an intercepted fixture to verify the extension's inspection and autofill logic. The Docker CI test also uploaded a new file, restarted the container and compared the downloaded contents byte for byte.

## Operating limits

The public service consumes shared Railway trial resources. Its availability depends on the remaining allowance and trial period. No paid upgrade was configured. The server uses one volume for multiple workspaces, so the per-account quota is not a guarantee of globally available disk. Use fictional demonstration data only. Before handling institutional records, add verified account ownership, disk monitoring, operator backup rotation and abuse controls.
