# Reproducible prototype measurements

**15 December 2026 · Synthetic data · Loopback only**

The timing run used the application source in [85312b8](https://github.com/dinesh2007m/HackFlow-AI/commit/85312b8ca6e2fdbfb035b7746b71ee6e8f26b446). A subsequent UI fix refreshes the list before closing a saved editor. The measured dashboard reload does not save an editor.

## Results

| Operation | Samples | Concurrency | p50 ms | p95 ms |
| --- | ---: | ---: | ---: | ---: |
| Authenticated workspace API | 25 | 1 | 48.019 | 52.836 |
| Same workspace, concurrent requests | 40 | 4 | 51.341 | 55.872 |
| Announcement text import API | 25 | 1 | 48.026 | 52.000 |
| Match all seven form fields in memory | 100 | 1 | 1.007 | 1.681 |
| SQLite event read and decryption | 50 | 1 | 0.232 | 0.356 |
| SQLite profile read, encryption and commit | 50 | 1 | 0.414 | 2.899 |
| Upload, validate and encrypt 64 KiB | 15 | 1 | 47.985 | 151.983 |
| Download and check 64 KiB | 15 | 1 | 2.971 | 4.893 |
| Reload signed-in dashboard in browser | 12 | 1 | 232.362 | 267.208 |

The run completed **332 measured operations with zero errors**, including 120 timed HTTP API calls. Each measurement group had one uncounted warm-up. HTTP errors and failed assertions abort the run. File sizes are checked after every measured download. The [raw per-operation samples](benchmark-results.json) are included for independent recalculation.

## Environment and method

- Linux x86-64 sandbox. The system exposed 9 logical CPUs and about 9.7 GiB memory. These are visible resources, with no assumption of dedicated cores or equivalence to a Railway trial.
- Python 3.12.16, FastAPI 0.141.1, Uvicorn 0.52.1, HTTPX 0.28.1, cryptography 50.0.0 and SQLite WAL. One server process, temporary local disk, no external calls and no TLS.
- One synthetic workspace had five events, five tasks, three teammates, two teams, one seven-question template and one sample file. File uploads use fresh records, including a setup file and one warm-up. The dashboard uses a separate clean demo.
- The HTTP client reused connections. A four-thread pool made 40 authenticated reads against the same account. These measure concurrent readers, not concurrent writers or independent users.
- The timer was `perf_counter_ns` converted to milliseconds. Each percentile selects sorted sample `ceil(p × n)`, counting from one. With 12 or 15 samples the 95th percentile is the maximum, so those tail estimates are particularly uncertain.
- Dashboard timing starts before reload and ends after the overview heading becomes visible and two animation frames elapse. This includes local network, JavaScript, API and rendering. Playwright 1.62.0 controlled an isolated Qt WebEngine 5.15.2 view with Chromium 83. A separate GitHub workflow exercises current Playwright Chromium. Browser versions and runner hardware affect comparisons.

## Reproduce

Run the commands in a configured virtual environment at the repository root.

```sh
python -m pip install -r requirements-test.txt
python -m playwright install chromium
python scripts/benchmark.py benchmark-local.json
python scripts/evaluate_labels.py
```

The script starts a temporary server on a random loopback port, removes its data on exit and does not target the live service. Use the standard bundled Chromium on a new machine. The local embedded browser adapter used for the recorded run is environment specific.

## Engineering interpretation

The classifier builds its two reference indexes lazily and caches them. Matching seven questions took about a millisecond at the median. The direct database timings are well below end-to-end workspace requests. These measurements do not isolate network scheduling from server overhead. The upload group showed the largest spread among API operations. The integrated design avoids separate HTTP calls per dashboard panel, while the full snapshot will become expensive as history grows.

One reader test cannot establish capacity or a service-level guarantee. Measure larger datasets, memory during backups, OCR and simultaneous writes separately before increasing quotas. No public load test, real Unstop latency, Google API latency or paid infrastructure benchmark is claimed.
