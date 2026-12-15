# AI and open-source disclosure

## What runs in the product

| Feature | Implementation | Data boundary |
| --- | --- | --- |
| Announcement extraction | `importer.py` reads visible HTML, selected Schema.org fields, plain text, PDFs and English OCR. Labels and dates use explicit parsing. Unrecognized headings can use the local classifier. | Source content stays on the app host. An explicit URL import requests the specified public resource. |
| Field matching | `label_model.py` fits a nearest-neighbour text classifier on 30 fictional form labels in nine classes and 28 announcement labels in seven classes. `forms.py` handles known aliases, member numbers, remembered choices, file hints and missing values. | Only labels enter the classifier. Values come from the authenticated workspace after field selection. The index contains no user records. |
| Assistant | `assistant.answer` recognizes supported questions, queries the user's records and returns rows or proposed editor actions. Priority uses due time and user-selected importance. | Deterministic logic runs inside FastAPI. There is no chat model behind these responses. |
| Optional summary | `POST /api/assistant/summary` calls Ollama at loopback with the model explicitly selected by `HACKFLOW_OLLAMA_MODEL`. This setting is blank by default. | Requires an affirmative consent flag. Sends up to 100 event names and statuses and open task titles and dates from the first 100 tasks. No document bytes, profile or teammate object is attached. Free-text titles can still contain private details. |
| OCR | English Tesseract, with pypdfium2 rendering for image-only PDF pages | Runs on the server. Scans are limited to the first three pages for OCR. |

No remote AI API, account, API key or downloaded language model is required. No Ollama model was used in the recorded demonstration. Configure only a locally installed model on a trusted host. A loopback endpoint on a hosted service belongs to the operator's machine. A cloud-backed model would require a separate provider review and disclosure.

## Matching algorithm

The classifier tokenizes lower-case English words, adds character trigrams and four-grams, computes smoothed inverse document frequencies, and normalizes each vector. It scores the closest exemplar per class by cosine similarity. A best score below 0.56 or a gap below 0.13 to the next class produces no suggestion. These are conservative engineering thresholds chosen for the prototype. They are not calibrated probabilities. The displayed integer is cosine similarity multiplied by 100.

Remembered sources are per account. A matching question can reuse a field name, not a value from another event. Sensitive prompts and unsupported controls need manual action. A user may correct a proposed answer or remember a different mapping. `HACKFLOW_MATCHER=rules` disables model matching while retaining explicit extraction, aliases, review and workspace queries.

The model never executes text, follows instructions or grants a capability. The optional summarizer receives untrusted titles as JSON, has no tools and cannot submit or save changes. A hostile title could still mislead the generated summary. Check the underlying records.

## Why this model

A general embedding model such as [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) could recognize more distant paraphrases. It would require distributing model weights and an inference runtime. A [local Ollama model](https://docs.ollama.com/api/chat) can summarize text but adds an operational dependency. The current task has a small field vocabulary, direct user review and a limited hosting budget. The local index exposes which class was selected and can abstain. The weighting approach follows standard [text feature extraction](https://scikit-learn.org/stable/modules/feature_extraction.html). The implementation is pure Python.

## Evidence and limitations

Run `python scripts/evaluate_labels.py`. The [captured output](label-evaluation.txt) uses 26 author-designed examples distinct from the literal training phrases. Among 18 in-scope labels, the classifier returned 15 correct suggestions and abstained three times. It abstained on all eight out-of-scope labels. “Degree discipline”, “Name of your university” and “Your reporting location” needed review. The examples were designed with knowledge of the vocabulary. They are a regression check, with no claim of independent validation or general accuracy. The test isolates the classifier. Real forms also use aliases and context, which may introduce different errors.

Unusual wording, languages other than English, unfamiliar form controls, complex PDF layouts and ambiguous time ranges require review. Broader deployment needs a consented, independently annotated set of forms and announcements, separated by institution. Measure per-field accuracy and abstentions before changing thresholds.

## Development and media

OpenAI Codex assisted with source recovery, code changes, synthetic examples, tests, architecture analysis, scripts, documentation and video preparation. Runtime services do not call OpenAI. The walkthrough uses scripted Playwright captures of the running app, a local HTML fixture, Graphviz diagrams, FFmpeg and synthetic Flite narration. No real institutional submission or student record appears in it.

The application uses Python, FastAPI, Starlette, Uvicorn, SQLite, cryptography, HTTPX, python-multipart, lxml, pypdf, pypdfium2, Pillow, Tesseract, openpyxl, tzdata and python-dotenv. Test tools include unittest and Playwright. The browser companion uses the Manifest V3 browser APIs. The deployment uses the Python base image and gosu. See [runtime packages](../requirements.txt) and [test packages](../requirements-test.txt). The team should be ready to explain the label index, receipt trust levels and key recovery before presenting.

