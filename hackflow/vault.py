import base64
import csv
import io
import json
import mimetypes
import re
import secrets
import sqlite3
from datetime import datetime,timezone,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from cryptography.fernet import InvalidToken
from openpyxl import Workbook

from .db import KINDS, backup_cipher, fail, identifier, now, pack
from .domain import DOC_TYPES, VALID_EMAIL, due_dt, option, required, txt
from .importer import file_kind, safe_url


def clean_filename(name):
    name=Path(name.replace("\\","/")).name
    return re.sub(r"[^\w.\- ()]+","-",name).strip(" .-")[:160] or "document"


def save_document(s,d,u,meta,filename="",content=None):
    key=meta.get("id") or identifier()
    if meta.get("id") and not s.find(d,u,"documents",key,False):
        fail("Document unavailable in this workspace.",404)
    old=s.find(d,u,"documents",key,False) or {}
    if old and str(meta.get("rev",""))!=str(old["rev"]):
        fail("Refresh before adding another version.",409)
    event=meta.get("event","")
    event_data=s.find(d,u,"events",event) if event else {}
    kind=option(meta.get("type","Other"),DOC_TYPES)
    val={"name":required(meta.get("name") or filename),"type":kind,"event":event,"round":txt(meta.get("round"),180),
         "tags":txt(meta.get("tags"),1000),"url":txt(meta.get("url"),2000),"version":old.get("version",0),"updated":now()}
    if val["url"]:
        safe_url(val["url"])
    if content is not None:
        used=d.execute("SELECT COALESCE(SUM(bytes),0) FROM file_versions WHERE owner=?",(u,)).fetchone()[0]
        if used+len(content)>150*1024**2:
            fail("This workspace has reached its 150 MB file allowance.")
        media=file_kind(filename,content)
        val["version"]+=1
        settings=s.find(d,u,"settings","main")
        prof=s.find(d,u,"profile","main")
        ext=Path(filename).suffix.lower()
        stem=settings.get("filePattern","")
        for term,replace in {"event":event_data.get("name","General"),"type":kind,"register":prof.get("register",""),
                             "round":val["round"],"version":str(val["version"]),"date":now()[:10],"original":Path(filename).stem}.items():
            stem=stem.replace("{"+term+"}",replace)
        resolved=clean_filename(stem)+ext if stem else clean_filename(filename)
        d.execute("INSERT INTO file_versions VALUES (?,?,?,?,?,?,?,?)",(u,key,val["version"],s.encode(resolved),media,len(content),
                                                                        now(),s.cipher.encrypt(content)))
        val.update(filename=resolved,media=media,size=len(content))
    elif old:
        val.update({k:old[k] for k in ("filename","media","size") if k in old})
        if old.get("review") and old["event"]==event and old["type"]==kind:
            val["review"]=old["review"]
    if not val["url"] and not val["version"]:
        fail("Choose a file or enter a document link.")
    result=s.put(d,u,"documents",val,key,old.get("rev"))
    s.log(d,u,"Document saved",val["name"],event)
    return result


def safe_cell(v):
    v=str(v or "")
    return "'"+v if v.lstrip().startswith(("=","+","-","@")) or v.startswith(("\t","\r")) else v


def report_rows(state,filters):
    rows=[]
    for e in state["events"]:
        if any(filters.get(k) and filters[k].lower() not in e.get(k,"").lower() for k in ("organizer","category")):
            continue
        if filters.get("status") and filters["status"]!=e["status"]:
            continue
        if filters.get("from") and (e["end"] or e["start"] or "")<filters["from"]:
            continue
        if filters.get("to") and (not e["start"] or e["start"]>filters["to"]):
            continue
        evidence=[d for d in state["documents"] if d["event"]==e["id"] and d["type"] in ("Achievement certificate","Participation certificate") and d.get("version")]
        verified=[a for a in state["attempts"] if a["event"]==e["id"] and a["status"]=="Verified" and not a["practice"]]
        reviewed=[d for d in evidence if d.get("review",{}).get("status")==e["status"] and d["review"]["version"]==d["version"]]
        if filters.get("portfolio")=="reviewed" and not reviewed:
            continue
        if filters.get("portfolio")=="1" and not (evidence or verified):
            continue
        team=next((t["name"] for t in state["teams"] if t["id"]==e["team"]),"Solo")
        rows.append([e["name"],e["organizer"],e["category"],e["start"],e["end"],e["status"],team,
                    ", ".join(d["name"] for d in evidence),", ".join(a["evidence"] for a in verified),
                    ", ".join(d["name"]+" v"+str(d["version"])+" reviewed "+d["review"]["at"][:10] for d in reviewed)])
    return [["Event","Organizer","Category","Start","End","Participation status (self-tracked)","Team","Attached certificate evidence","Verified form receipt","Certificate checked by participant"]]+rows


def table_export(rows,fmt):
    if fmt=="csv":
        buf=io.StringIO()
        csv.writer(buf).writerows([[safe_cell(v) for v in row] for row in rows])
        return buf.getvalue().encode("utf-8-sig")
    book=Workbook()
    sheet=book.active
    sheet.title="HackFlow"
    for row in rows:
        sheet.append([safe_cell(v) for v in row])
    sheet.freeze_panes="A2"
    sheet.auto_filter.ref=sheet.dimensions
    for col in sheet.columns:
        sheet.column_dimensions[col[0].column_letter].width=min(65,max(len(str(c.value or "")) for c in col)+3)
    out=io.BytesIO()
    book.save(out)
    return out.getvalue()


def ics(state):
    zone=state["settings"]["timezone"]
    def escape(s):
        return str(s).replace("\\","\\\\").replace("\r","").replace("\n","\\n").replace(",","\\,").replace(";","\\;")
    def dt(s):
        return due_dt(s,zone).astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//HackFlow AI//Student Workspace//EN","CALSCALE:GREGORIAN","METHOD:PUBLISH"]
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    def add(key,title,start,end=None,alarms=()):
        lines.extend(["BEGIN:VEVENT","UID:"+key+"@hackflow.local","DTSTAMP:"+stamp,"SUMMARY:"+escape(title)])
        if len(start)==10:
            lines.append("DTSTART;VALUE=DATE:"+start.replace("-",""))
            after=datetime.fromisoformat(end or start)+timedelta(days=1)
            lines.append("DTEND;VALUE=DATE:"+after.strftime("%Y%m%d"))
        else:
            lines.append("DTSTART:"+dt(start))
        for m in alarms:
            lines.extend(["BEGIN:VALARM","TRIGGER:-PT"+str(m)+"M","ACTION:DISPLAY","DESCRIPTION:"+escape(title),"END:VALARM"])
        lines.append("END:VEVENT")
    for e in state["events"]:
        if e.get("start"):
            add(e["id"],e["name"],e["start"],e["end"])
    for task in state["tasks"]:
        if task["due"] and not task["done"]:
            add(task["id"],task["title"],task["due"],alarms=task["offsets"])
    lines.append("END:VCALENDAR")
    folded=[]
    for line in lines:
        part=""
        for ch in line:
            if len((part+ch).encode())>73:
                folded.append(part)
                part=" "
            part+=ch
        folded.append(part)
    return ("\r\n".join(folded)+"\r\n").encode()


def export_backup(s,d,u,password):
    if not 10<=len(password)<=200:
        fail("Use a backup passphrase of 10 to 200 characters.")
    data={"format":1,"records":{k:s.all(d,u,k) for k in KINDS},"files":[],"receipts":[]}
    for x in d.execute("SELECT * FROM file_versions WHERE owner=?",(u,)):
        data["files"].append([x["document"],x["version"],s.decode(x["filename"]),x["media"],x["created"],
                              base64.b64encode(s.cipher.decrypt(x["content"])).decode()])
    for r in d.execute("SELECT attempt,id,evidence FROM receipts WHERE owner=?",(u,)):
        data["receipts"].append([r[0],r[1],s.decode(r[2])])
    salt=secrets.token_bytes(16)
    return b"HFBAK1"+salt+backup_cipher(password,salt).encrypt(pack(data))


def restore_backup(s,d,u,password,raw):
    if not raw.startswith(b"HFBAK1") or not 10<=len(password)<=200:
        fail("Choose a HackFlow backup and enter its passphrase.")
    if any(s.all(d,u,k) for k in ("events","people","tasks","teams","attempts","documents","templates","messages")):
        fail("Restore into an empty account to protect existing records.",409)
    try:
        data=json.loads(backup_cipher(password,raw[6:22]).decrypt(raw[22:]))
        if data["format"]!=1 or set(data["records"])!=set(KINDS):
            raise ValueError
        total=0
        for k,records in data["records"].items():
            if not isinstance(records,list) or len(records)>10000:
                raise ValueError
            seen=set()
            for record in records:
                key=record["id"]
                if key in seen or not re.fullmatch("main" if k in ("profile","settings") else r"[a-f0-9]{24}",key):
                    raise ValueError
                seen.add(key)
                if k in ("attempts","templates") and not record.get("practice"):
                    from .importer import google_url
                    google_url(record["identity" if k=="attempts" else "url"],False)
                    if k=="attempts" and record.get("status")=="Verified":
                        record.update(status="Submitted",evidence="Imported receipt requires a fresh provider check.")
                for field in ("website","url","github","demo","linkedin"):
                    if k in ("documents","profile","events","people") and record.get(field):
                        safe_url(record[field])
                for field in ("event","team","template","document","suggestedDoc"):
                    if record.get(field) and not re.fullmatch(r"[a-f0-9]{24}",record[field]):
                        raise ValueError
                if k in ("attempts","templates"):
                    for question in record["questions"]:
                        if not re.fullmatch(r"q[0-9]+",question["id"]):
                            raise ValueError
                s.put(d,u,k,record,key)
        if any(len(data["records"][k])!=1 for k in ("profile","settings")):
            raise ValueError
        for doc,v,name,media,created,encoded in data["files"]:
            s.find(d,u,"documents",doc)
            content=base64.b64decode(encoded,validate=True)
            actual=file_kind(name,content)
            total+=len(content)
            if total>150*1024**2 or type(v) is not int or v<1 or actual!=media:
                raise ValueError
            d.execute("INSERT INTO file_versions VALUES (?,?,?,?,?,?,?,?)",(u,doc,v,s.encode(clean_filename(name)),media,len(content),created,s.cipher.encrypt(content)))
        for attempt,key,evidence in data["receipts"]:
            if not s.find(d,u,"attempts",attempt)["practice"]:
                continue
            d.execute("INSERT INTO receipts VALUES (?,?,?,?)",(u,attempt,key,s.encode(evidence)))
    except (ValueError,KeyError,TypeError,InvalidToken,AttributeError,sqlite3.IntegrityError,OverflowError,RecursionError):
        fail("The backup is invalid or the passphrase is incorrect.")
    s.log(d,u,"Workspace restored")
