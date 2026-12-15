"""Conservative, offline pre-publication review of intended source files and supplied history."""
import base64,hashlib,io,re,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
deny=re.compile(r"(?i)(?:^|/)(?:uploads?|backups?|private|instance|\.venv|data|logs)/|(?:^|/)\.env(?:$|\.(?!example$))|\.(?:key|db|sqlite3?|log|hfb|pem|crt|p12|zip|b64|pdf|png|jpg|jpeg|webp|csv|mp4|pptx|docx|xlsx|eml)$")
secret=re.compile(r"(?i)-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?:gh[pousr]_|github_pat_|sk-proj-|AIza|xox[baprs]-|AKIA)[A-Za-z0-9_-]{15,}|(?:https?|postgres|mysql)://[^/\s:@]+:[^/\s]+@|(?:password|api_key|client_secret|secret_key|access_token|HACKFLOW_KEY)\s*=\s*['""]([a-zA-Z0-9_=/+.-]{24,})['""]")
mail=re.compile(r"(?i)\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b")
issues=[]
def scan(name,data):
    # Permit only this reviewed fictional walkthrough. All other video files remain blocked.
    if name=="docs/HackFlow-AI-Demo.mp4" and hashlib.sha256(data).hexdigest()=="694785dc5f1618f79671157ab4b39b1ba758a98dc5684d00715e067586c8f4c9":
        return
    if deny.search(name) or b"\0" in data:
        issues.append((name,"unexpected private or binary file"))
        return
    for i,line in enumerate(data.decode("utf8").splitlines(),1):
        if secret.search(line):
            issues.append((name,i,"credential pattern"))
        if any(not s.lower().endswith((".test",".invalid","@example.com","@example.org")) for s in mail.findall(line)):
            issues.append((name,i,"review email address"))
def files():
    for p in sorted(ROOT.rglob("*")):
        if any(x in {".git",".venv","__pycache__","instance","test-results","node_modules",".pytest_cache"} for x in p.relative_to(ROOT).parts):
            continue
        if p.is_symlink():
            raise ValueError("Do not publish symlinks")
        if p.is_file():
            yield p.relative_to(ROOT).as_posix(),p.read_bytes()
if __name__=="__main__":
    src=list(files())
    for name,blob in src:
        scan(name,blob)
    extra=0
    for name in sys.argv[1:]:
        data=Path(name).read_bytes()
        if name.endswith(".b64"):
            with zipfile.ZipFile(io.BytesIO(base64.b64decode(data))) as z:
                for item in z.infolist():
                    if not item.is_dir():
                        scan(item.filename,z.read(item))
                        extra+=1
        else:
            scan(Path(name).name,data)
            extra+=1
    print(f"Reviewed {len(src)} source files and {extra} additional historical files or patches.")
    for issue in issues:
        print(*issue)
    if issues:
        raise SystemExit(1)
    print("No matching secret, private file, binary or non-fixture email patterns.")

