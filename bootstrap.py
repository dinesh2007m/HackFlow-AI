import base64
import io
import os
import sys
import zipfile
from pathlib import Path

bundle = Path("source_bundle.b64").read_text(encoding="ascii")
root = Path("/tmp/hackflow-source")
root.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(io.BytesIO(base64.b64decode(bundle))) as archive:
    archive.extractall(root)

# The source bundle preserves the project's original folders.
sys.path.insert(0, str(root / "hackflow"))
import uvicorn

uvicorn.run(
    "hackflow.app:app",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", "8000")),
    access_log=False,
)
