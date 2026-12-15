"""Network and file imports return editable suggestions. Source text has no execution privileges."""
import http.client
import io
import ipaddress
import json
import re
import socket
import ssl
import subprocess
import zipfile
from datetime import date, datetime
from pathlib import Path
from urllib.parse import parse_qsl, urljoin, urlsplit, urlunsplit
from zoneinfo import ZoneInfo

from lxml import html, etree
from .label_model import predict
from PIL import Image
from pypdf import PdfReader

from .db import fail

MAX_FILE = 10 * 1024 * 1024
MAX_TEXT = 90000
MONTH = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
DATE = rf"(?:\d{{4}}-\d{{2}}-\d{{2}}|\d{{1,2}}[./-]\d{{1,2}}[./-]\d{{4}}|\d{{1,2}}(?:st|nd|rd|th)?[\s-]+{MONTH}[\s,-]+\d{{2,4}}|{MONTH}\s+\d{{1,2}}(?:st|nd|rd|th)?[\s,]+\d{{4}})"
TIME = r"(?<![\d-])(\d{1,2})(?::(\d{2}))?\s*(AM|PM)\b|(?<![\d-])([01]?\d|2[0-3]):([0-5]\d)\b"
FIELDS = {
    "name": r"event(?: name| title)?|hackathon name|competition name|title",
    "organizer": r"organi[sz]er|organi[sz]ed by|hosted by",
    "venue": r"venue|location", "mode": r"mode|format", "teamSize": r"team size|team limit",
    "eligibility": r"eligibility|who can (?:apply|participate)", "fees": r"fees?|registration fee",
    "tracks": r"tracks?|innovation tracks?|themes?", "problem": r"problem statements?|challenge statement",
    "requirements": r"submission requirements?|deliverables?|what to submit",
    "judging": r"judging(?: criteria)?|evaluation criteria", "prizes": r"prizes?|prize pool|awards?",
    "contact": r"contact(?: details)?|coordinator", "certificate": r"certificates?(?: availability)?",
    "category": r"category|event type", "rounds": r"rounds?|timeline", "website": r"website|event (?:url|link)"
}


def safe_url(value, https_only=False):
    try:
        p = urlsplit(str(value).strip())
        port = p.port
    except ValueError:
        fail("Enter a valid web address.")
    if p.scheme not in (("https",) if https_only else ("http", "https")) or not p.hostname or p.username or p.password:
        fail("Use an HTTP or HTTPS web address without credentials.")
    if any(c.isspace() or ord(c) < 32 for c in value) or "\\" in value:
        fail("The link contains invalid characters.")
    if https_only and port not in (443, None):
        fail("Public import supports standard HTTPS websites.")
    return value.strip()


def fetch_public(url, *, forms_only=False):
    for _ in range(5):
        url = safe_url(url, True)
        p = urlsplit(url)
        if forms_only and p.hostname not in ("docs.google.com","forms.gle"):
            fail("This form redirected outside the supported Google Forms hosts.")
        try:
            addresses = socket.getaddrinfo(p.hostname, 443, type=socket.SOCK_STREAM)
            ips = [a[4][0] for a in addresses]
            if not ips or any(not ipaddress.ip_address(ip).is_global or ipaddress.ip_address(ip).is_multicast for ip in ips):
                fail("Only public event pages can be imported.")
            # TLS verifies the requested hostname. The socket only connects to the validated address.
            conn = http.client.HTTPSConnection(p.hostname, timeout=6)
            raw = socket.create_connection((ips[0], 443), timeout=6)
            try:
                conn.sock = ssl.create_default_context().wrap_socket(raw, server_hostname=p.hostname)
                conn.request("GET", urlunsplit(("", "", p.path or "/", p.query, "")),
                             headers={"User-Agent": "HackFlow/1.0 (user-requested event import)", "Accept-Encoding": "identity"})
                res = conn.getresponse()
                if res.status in (301, 302, 303, 307, 308) and res.getheader("Location"):
                    url = urljoin(url, res.getheader("Location"))
                    continue
                if res.status != 200:
                    fail("This page is restricted or unavailable. Paste the announcement or use the form companion.")
                kind = res.getheader("Content-Type", "").split(";")[0].lower()
                if kind not in ("text/html", "application/xhtml+xml", "text/plain", "application/pdf"):
                    fail("The URL must point to a public HTML page, text announcement or PDF.")
                data = res.read(2*1024*1024+1)
                if len(data) > 2*1024*1024:
                    fail("The page is too large. Upload a brochure or paste its text.")
                return url, kind, data
            finally:
                conn.close()
                raw.close()
        except (OSError, ValueError, http.client.HTTPException):
            fail("The page could not be reached. Paste its text or upload the brochure.")
    fail("The website redirects too many times.")


def html_tree(data):
    try:
        tree = html.fromstring(data, parser=html.HTMLParser(encoding="utf-8", no_network=True))
    except (ValueError, TypeError, etree.ParserError):
        fail("This page did not contain readable HTML.")
    for tag in tree.xpath("//script|//style|//noscript|//nav|//footer"):
        tag.drop_tree()
    return tree


def structured_event(data):
    # JSON-LD is public page content. Only the listed fields are treated as suggestions.
    try:
        doc=html.fromstring(data,parser=html.HTMLParser(encoding="utf-8",no_network=True))
    except (ValueError,TypeError,etree.ParserError):
        return {}
    nodes=[]
    for raw in doc.xpath("//script[@type='application/ld+json']/text()")[:20]:
        try:
            obj=json.loads(raw)
        except (ValueError,RecursionError):
            continue
        nodes.extend(obj if isinstance(obj,list) else [obj])
    for item in nodes[:60]:
        if isinstance(item,dict) and isinstance(item.get("@graph"),list):
            nodes.extend(item["@graph"][:60])
    for item in nodes[:160]:
        if not isinstance(item,dict):
            continue
        types=item.get("@type",[])
        types=types if isinstance(types,list) else [types]
        if not any(isinstance(t,str) and t.endswith("Event") for t in types):
            continue
        found={}
        for key,label in (("name","Event name"),("startDate","Start"),("endDate","End"),("organizer","Organizer"),("location","Venue"),("url","Website")):
            value=item.get(key)
            if isinstance(value,dict):
                value=value.get("name")
            if isinstance(value,str) and value.strip():
                found[label]=value[:1000]
        return found
    return {}


def html_text(data):
    structured=structured_event(data)
    tree = html_tree(data)
    title = tree.xpath("string(//h1[1])").strip() or tree.xpath("string(//title)").strip()
    for el in tree.xpath("//p|//div|//br|//li|//h1|//h2|//tr|//section"):
        el.tail = "\n" + (el.tail or "")
    prefix="\n".join(k+": "+v for k,v in structured.items())
    return (prefix+"\n"+title+"\n"+tree.text_content())[:MAX_TEXT]


def file_kind(filename, data):
    ext = Path(filename or "file").suffix.lower()
    if not data or len(data) > MAX_FILE:
        fail("Choose a non-empty file up to 10 MB.")
    if ext == ".pdf" and data[:5] == b"%PDF-":
        if b"%%EOF" not in data[-2048:]:
            fail("The PDF appears incomplete.")
        try:
            reader = PdfReader(io.BytesIO(data), strict=False)
            if reader.is_encrypted or "/Root" not in reader.trailer:
                raise ValueError
        except Exception:
            fail("Choose a readable PDF without password protection.")
        return "application/pdf"
    if ext in (".png", ".jpg", ".jpeg", ".webp"):
        try:
            with Image.open(io.BytesIO(data)) as im:
                if im.width*im.height > 24000000 or im.format not in ("PNG", "JPEG", "WEBP"):
                    raise ValueError
                im.verify()
                actual = Image.MIME[im.format]
                if actual != {".png":"image/png",".jpg":"image/jpeg",".jpeg":"image/jpeg",".webp":"image/webp"}[ext]:
                    raise ValueError
                return actual
        except Exception:
            fail("The image format, size or contents are invalid.")
    office = {".pptx":("ppt/presentation.xml","presentationml.presentation"),
              ".docx":("word/document.xml","wordprocessingml.document"),
              ".xlsx":("xl/workbook.xml","spreadsheetml.sheet")}
    if ext in office:
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                names = z.namelist()
                if len(names)>2500 or sum(i.file_size for i in z.infolist())>80*1024**2:
                    raise ValueError
                if len(set(names)) != len(names) or any(i.flag_bits & 1 or i.filename.startswith(("/", "\\")) or
                        ".." in i.filename.replace("\\", "/").split("/") for i in z.infolist()):
                    raise ValueError
                if "[Content_Types].xml" not in names or office[ext][0] not in names or any("vbaproject" in n.lower() for n in names):
                    raise ValueError
                return "application/vnd.openxmlformats-officedocument." + office[ext][1]
        except (ValueError, zipfile.BadZipFile):
            fail("Choose a valid macro-free Office document.")
    if ext in (".txt", ".md", ".csv", ".eml"):
        try:
            data.decode("utf-8-sig")
            if b"\x00" in data:
                raise ValueError
            return "text/plain"
        except (ValueError, UnicodeError):
            fail("Text documents must be UTF-8.")
    fail("Supported files include PDF, PNG, JPG, WebP, PPTX, DOCX, XLSX, EML and plain text.")


def document_text(name, data):
    kind = file_kind(name, data)
    if kind == "text/plain":
        return data.decode("utf-8-sig")[:MAX_TEXT]
    if kind == "application/pdf":
        try:
            reader = PdfReader(io.BytesIO(data))
            pages = []
            for i in range(min(len(reader.pages), 20)):
                pages.append((reader.pages[i].extract_text() or "")[:10000])
            value = "\n".join(pages).strip()
        except Exception:
            fail("The PDF could not be read. Try pasting the event text.")
        if value:
            return value[:MAX_TEXT]
        # Render a few pages of an image-only brochure, then use the same local OCR as screenshots.
        try:
            import pypdfium2 as pdfium
            with pdfium.PdfDocument(data) as pdf:
                ocr=[]
                for index in range(min(len(pdf),3)):
                    page=pdf[index]
                    width,height=page.get_size()
                    scale=min(2.0,2000/max(width,height,1))
                    bitmap=page.render(scale=scale)
                    image=bitmap.to_pil()
                    buf=io.BytesIO()
                    image.save(buf,format="PNG")
                    bitmap.close()
                    page.close()
                    try:
                        ocr.append(document_text("page.png",buf.getvalue()))
                    except Exception as err:
                        if getattr(err,"detail","").startswith("No text was detected"):
                            continue
                        raise
                if ocr:
                    return "\n".join(ocr)[:MAX_TEXT]
        except (ImportError,ValueError,RuntimeError):
            pass
        fail("No readable PDF text was found. Install Tesseract or paste the announcement.")
    if kind.startswith("image/"):
        try:
            p = subprocess.run(["tesseract", "stdin", "stdout", "-l", "eng"], input=data,
                               capture_output=True, timeout=25, check=True)
            value = p.stdout.decode("utf-8", "replace").strip()
            if not value:
                fail("No text was detected. Try a clearer screenshot.")
            return value[:MAX_TEXT]
        except (OSError, subprocess.SubprocessError):
            fail("Screenshot import requires Tesseract OCR with English data. You can also paste text.")
    fail("For event import, select a PDF, screenshot, email or plain text.")


def date_part(s):
    s = re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", s.strip(), flags=re.I)
    s = re.sub(r"(?i)\bsept\b", "Sep", s)
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    s = re.sub(r"[\s,-]+", " ", s)
    for fmt in ("%d %B %Y", "%d %b %Y", "%B %d %Y", "%b %d %Y", "%d %b %y", "%d %B %y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def extract_date(line, tz):
    match = re.search(DATE, line, re.I)
    if not match:
        return ""
    day = date_part(match[0])
    if not day:
        return ""
    t = re.search(TIME, line[match.end():], re.I)
    if not t:
        return day.isoformat()
    h = int(t[1] or t[4])
    m = int(t[2] or t[5] or 0)
    if (t[3] and not 1 <= h <= 12) or m > 59:
        return day.isoformat()
    if t[3]:
        h = h % 12 + (12 if t[3].lower() == "pm" else 0)
    tail = line[match.end()+t.end():].strip(" ,()-")
    if tail and re.match(r"^(?:[A-Z]{2,5}|[+-]\d{2}:?\d{2})\b", tail) and tail.split()[0] not in ("IST", "UTC", "GMT"):
        return day.isoformat()
    zone = "UTC" if re.search(r"\b(UTC|GMT)\b", tail, re.I) else ("Asia/Kolkata" if re.search(r"\bIST\b", tail, re.I) else tz)
    return datetime(day.year, day.month, day.day, h, m, tzinfo=ZoneInfo(zone)).isoformat(timespec="minutes")


def event_import(text, tz, source=""):
    if not text.strip():
        fail("Add an announcement, a public link or a file.")
    clean = re.sub(r"(?<=[a-zA-Z])['’](?=\d{2}\b)", " ", text[:MAX_TEXT])
    lines = [" ".join(x.split()) for x in clean.splitlines() if x.strip()]
    evidence = {}
    # Unstop often prints the round, start and closing time on separate lines.
    for idx, line in enumerate(lines):
        if re.match(r"^(round\s*\d+|registration\b|stage\s*\d+)",line,re.I) and not re.search(DATE,line,re.I):
            span = []
            for part in lines[idx+1:idx+5]:
                if re.match(r"^(round\s*\d+|stage\s*\d+)",part,re.I):
                    break
                if re.search(DATE,part,re.I):
                    span.append(part)
                if len(span)==2 or re.search(r"end date|deadline",part,re.I):
                    break
            if span and (len(span)==2 or re.search(r"end date|deadline",span[0],re.I)):
                lines[idx]=line+" "+span[-1]
    result = {}
    deadlines = []
    for field, labels in FIELDS.items():
        for i,line in enumerate(lines):
            m = re.match(rf"^(?:{labels})\s*(?:[:|–—]\s*(.+)|$)", line, re.I)
            if m:
                val = m[1] or (lines[i+1] if i+1 < len(lines) else "")
                if val:
                    result[field] = val[:3000]
                    evidence[field] = {"label":line[:96],"method":"Label"}
                break
    for line in lines[:250]:
        m = re.match(r"^([^:|–—]{4,90})\s*[:|–—]\s*(.+)$",line)
        if m:
            key,score = predict("event",m[1].strip())
            if key and key not in result:
                result[key] = m[2][:3000]
                evidence[key] = {"label":m[1],"method":f"{score}% similarity"}
        plain = re.match(r"^(Open to|Teams of)\s+(.+)",line,re.I)
        if plain:
            result.setdefault("eligibility" if plain[1].lower()=="open to" else "teamSize",plain[2][:500])
    if not result.get("name"):
        candidates = [x for x in lines if len(x)<160 and re.search(r"hackathon|buildathon|challenge|sprint|competition|summit",x,re.I) and not re.match(r"dear |welcome |http|register |participate |join |eligibility",x,re.I)]
        if candidates:
            result["name"] = candidates[0]
    if "website" not in result:
        m = re.search(r"https?://[^\s<>]+", text)
        result["website"] = source or (m[0].rstrip(".,);") if m else "")
    if "mode" not in result:
        modes = set(re.findall(r"\b(?:online|offline|hybrid)\b", text, re.I))
        if len({x.lower() for x in modes}) == 1:
            result["mode"] = modes.pop().capitalize()
    for i,line in enumerate(lines):
        combined = line
        if not re.search(DATE, line, re.I) and i+1<len(lines) and re.match(DATE,lines[i+1],re.I):
            combined += " " + lines[i+1]
        dates = list(re.finditer(DATE,combined,re.I))
        due = extract_date(combined[dates[-1].start():] if dates else combined, tz)
        if not due:
            continue
        if re.search(r"deadline|last date|closes?|closing|submit by|submission|round\s*\d|stage\s*\d|^registration\b|interview|presentation",line,re.I):
            label = re.split(DATE, combined, maxsplit=1, flags=re.I)[0].strip(" :-–—,") or "Deadline"
            label = re.sub(r"\s+(?:end date|start date)$","",label,flags=re.I)
            entry = {"title":label[:150], "due":due}
            if entry not in deadlines:
                deadlines.append(entry)
        elif re.match(r"(event dates?|dates?|starts?|ends?|when)\s*[:–—]",line,re.I):
            matches = re.findall(DATE,combined,re.I)
            start = date_part(matches[0])
            end = date_part(matches[-1])
            span = re.search(rf"\b(\d{{1,2}})\s*[–—-]\s*(\d{{1,2}})\s+({MONTH})[\s,]+(\d{{4}})", combined, re.I)
            if span:
                start = date_part(f"{span[1]} {span[3]} {span[4]}")
            if start and end:
                if line.lower().startswith("end"):
                    result["end"] = end.isoformat()
                else:
                    result["start"] = start.isoformat()
                    if start != end:
                        result["end"] = end.isoformat()
    if deadlines:
        result.setdefault("rounds","\n".join(d["title"]+" · "+d["due"] for d in deadlines[:24] if re.match(r"^(round|stage)",d["title"],re.I))[:3000])
    return {"event":result, "deadlines":deadlines[:80], "source":text[:MAX_TEXT], "evidence":evidence}


def google_url(url, allow_short=True):
    safe_url(url, True)
    p = urlsplit(url)
    if allow_short and p.hostname == "forms.gle" and re.fullmatch(r"/[A-Za-z0-9_-]+/?",p.path):
        return "https://forms.gle/" + p.path.strip("/")
    match = re.fullmatch(r"/forms/(?:u/\d+/)?(d/(?:e/)?[A-Za-z0-9_-]+)/(?:viewform|formResponse)/?",p.path)
    if p.hostname != "docs.google.com" or not match:
        fail("Use the Google Forms responder link ending in /viewform, or its forms.gle short link.")
    return "https://docs.google.com/forms/" + match[1] + "/viewform"


def inspect_form(data):
    tree = html_tree(data)
    title = tree.xpath("string(//*[@role='heading' and @aria-level='1'][1])").strip() or tree.xpath("string(//title)").strip()
    questions = []
    for node in tree.xpath("//*[@role='listitem']"):
        heading = node.xpath(".//*[@role='heading']|.//legend|.//label[1]")
        if not heading:
            continue
        label = " ".join(heading[0].text_content().split()).rstrip(" *")
        controls = node.xpath(".//input|.//textarea|.//select|.//*[@role='listbox' or @role='radio' or @role='checkbox']")
        if not label or not controls and not re.search(r"upload|add file",node.text_content(),re.I):
            continue
        entry = next((v for v in node.xpath(".//@name") if re.fullmatch(r"entry\.\d+",v)), "")
        options = []
        for opt in node.xpath(".//*[@role='radio' or @role='checkbox' or @role='option']|.//option"):
            value = (opt.get("aria-label") or opt.get("data-value") or opt.text_content()).strip()
            if value and value not in options:
                options.append(value)
        types = {c.get("role") or c.get("type") or c.tag for c in controls}
        kind = next((value for key,value in (("file","file"),("checkbox","checkbox"),("radio","choice"),
                    ("listbox","dropdown"),("select","dropdown"),("date","date"),("time","time"),("textarea","long"))
                    if key in types), "text")
        if kind=="text" and re.search(r"add file|upload file",node.text_content(),re.I):
            kind="file"
        required = bool(node.xpath(".//*[@required or @aria-required='true']")) or "*" in heading[0].text_content()
        questions.append({"label":label,"type":kind,"required":required,"entry":entry,"options":options[:100]})
    return {"name":title,"questions":questions[:100]}
