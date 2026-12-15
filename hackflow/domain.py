import re
from datetime import date, datetime, time, timedelta, timezone
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .db import DEFAULT_SETTINGS, fail, identifier, now
from .importer import google_url, safe_url

STATUSES = ["Discovered","Interested","Registration Pending","Registered","Internal Form Pending","Internal Form Submitted",
            "Round In Progress","Submitted","Shortlisted","Finalist","Completed","Rejected","Withdrawn",
            "Not shortlisted","Winner","Runner-up","Result pending"]
TERMINAL = {"Completed","Rejected","Withdrawn","Not shortlisted","Winner","Runner-up"}
ADMIN = ["Internal registration form","Faculty permission","BIP logger","On-Duty application","Round approval",
         "Registration proof","Shortlisting proof","Participation certificate","Achievement certificate","Activity Points","Reimbursement"]
ADMIN_STATES = ["Not tracked","Pending","Requested","Approved","Done","Rejected"]
PROFILE = ["name","register","collegeEmail","personalEmail","phone","college","department","year","semester","lab","skills","github","linkedin","resume"]
EVENT_FIELDS = ["name","organizer","website","category","mode","venue","start","end","teamSize","fees","eligibility","tracks",
                "problem","rounds","requirements","judging","prizes","contact","certificate","team","notes","github","demo","links","source"]
TASK_TYPES = ["Registration","Internal form","Submission","Round","Prototype","Interview","Presentation","On-Duty","BIP logger",
              "Certificate","Activity Points","Results","Travel","Other"]
DOC_TYPES = ["Registration proof","Confirmation email","Presentation","Abstract","Architecture","Shortlisting proof",
             "Participation certificate","Achievement certificate","Resume","Permission letter","Travel","Repository","Demo video","Other"]
Q_TYPES = ["text","long","choice","dropdown","checkbox","date","time","file","manual"]
VALID_EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def txt(val, size=4000):
    if val is None:
        return ""
    if not isinstance(val, (str,int,float)) or isinstance(val,bool):
        fail("A text value was expected.")
    val = str(val).strip()
    if len(val)>size:
        fail(f"Text is limited to {size} characters.")
    return val


def required(val, limit=180):
    v=txt(val,limit)
    if not v:
        fail("A required name or label is missing.")
    return v


def option(v, choices):
    if v not in choices:
        fail("Choose one of the supported options.")
    return v


def listing(v, limit=100):
    if not isinstance(v,list) or len(v)>limit:
        fail(f"Use a list of up to {limit} items.")
    return v


def obj(v):
    if not isinstance(v,dict):
        fail("An object with named fields is required.")
    return v


def kv(v, limit=50):
    return {required(k,160):txt(a) for k,a in list(obj(v).items())[:limit]}


def zone_name(s):
    try:
        ZoneInfo(s)
    except (ZoneInfoNotFoundError,ValueError,TypeError):
        fail("Choose a valid IANA time zone, such as Asia/Kolkata.")
    return s


def iso_value(value, zone, only_date=False):
    if not value:
        return ""
    try:
        if len(value)==10 or only_date:
            return date.fromisoformat(value).isoformat()
        moment=datetime.fromisoformat(value.replace("Z","+00:00"))
        if moment.tzinfo is None:
            moment=moment.replace(tzinfo=ZoneInfo(zone))
        return moment.astimezone(timezone.utc).isoformat(timespec="minutes")
    except (TypeError,ValueError,AttributeError):
        fail("Enter a valid date or date and time.")


def due_dt(value, zone, end_of_day=False):
    if len(value)==10:
        return datetime.combine(date.fromisoformat(value),time(23,59,59) if end_of_day else time(9),ZoneInfo(zone))
    stamp=datetime.fromisoformat(value)
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=ZoneInfo(zone))


def offsets(v):
    if not isinstance(v,list) or len(v)>12 or any(type(i) is not int or not 0<=i<=525600 for i in v):
        fail("Reminder offsets must be minutes between zero and one year.")
    return sorted(set(v),reverse=True)


def norm(value):
    return " ".join(re.findall(r"[a-z0-9]+",str(value).lower()))


def url_identity(url):
    if not url:
        return ""
    p = urlsplit(safe_url(url))
    # A query can identify distinct events on the same portal. Drop tracking parameters only.
    from urllib.parse import parse_qsl, urlencode
    args=sorted((k,v) for k,v in parse_qsl(p.query) if not k.startswith("utm_") and k not in ("fbclid","gclid"))
    return p.netloc.lower().removeprefix("www.")+p.path.rstrip("/") + ("?"+urlencode(args) if args else "")


def duplicate(events, value, exclude=None):
    for e in events:
        if e["id"]==exclude:
            continue
        same_url=value.get("website") and url_identity(e.get("website",""))==url_identity(value["website"])
        same_title=norm(e["name"])==norm(value.get("name","")) and (
            not e.get("organizer") or not value.get("organizer") or norm(e["organizer"])==norm(value["organizer"]))
        different_year=bool(e.get("start") and value.get("start") and e["start"][:4]!=value["start"][:4])
        if (same_url or same_title) and not different_year:
            return e
    return None


def clean_profile(data):
    out = {k:txt(data.get(k),500 if k!="skills" else 3000) for k in PROFILE}
    for k in ("collegeEmail","personalEmail"):
        if out[k] and not VALID_EMAIL.match(out[k]):
            fail("Enter a valid email address.")
    for k in ("github","linkedin"):
        if out[k]:
            safe_url(out[k])
    out["custom"]=kv(data.get("custom",{}))
    return out


def save_record(store,db,user,kind,data,key=None):
    old = store.find(db,user,kind,key) if key else {}
    def ref(k,v):
        if v:
            store.find(db,user,k,v)
        return v or ""
    settings = {**DEFAULT_SETTINGS,**(store.find(db,user,"settings","main",False) or {})}
    tz=settings["timezone"]
    if kind in ("settings","profile") and key!="main":
        fail("Use the workspace profile or settings endpoint.")
    if old and data.get("rev")!=old["rev"]:
        fail("Refresh to use the latest version of this item.",409)
    if kind in ("profile","people"):
        val=clean_profile(data)
        if val["resume"]:
            ref("documents",val["resume"])
        if kind=="people":
            val["name"]=required(val["name"])
            if data.get("consent") is not True:
                fail("Confirm that this teammate agreed to save and reuse these details.")
            val["consent"]=True
            val["consentAt"]=old.get("consentAt") or now()
    elif kind=="settings":
        val={"timezone":zone_name(txt(data.get("timezone",tz))),"theme":option(data.get("theme","light"),["light","dark","system"]),
             "offsets":offsets(data.get("offsets",settings["offsets"])), "emailReminders":data.get("emailReminders") is True,
             "filePattern":txt(data.get("filePattern",settings["filePattern"]),140),"mappings":settings["mappings"],
             "adminFields":[required(k,100) for k in listing(data.get("adminFields",[]),30)]}
    elif kind=="teams":
        members=list(dict.fromkeys(ref("people",required(v,80)) for v in listing(data.get("members",[]),60)))
        leader=data.get("leader") or "self"
        if leader!="self" and leader not in members:
            fail("The team leader must be part of the team.")
        val={"name":required(data.get("name")),"members":members,"leader":leader,"type":option(data.get("type","Temporary"),["Temporary","Permanent"])}
    elif kind=="events":
        val={k:txt(data.get(k),90000 if k=="source" else 12000) for k in EVENT_FIELDS}
        val["name"]=required(val["name"])
        for k in ("github","demo","website"):
            if val[k]:
                safe_url(val[k])
        for k in ("start","end"):
            val[k]=iso_value(val[k],tz,True)
        if val["start"] and val["end"] and val["end"]<val["start"]:
            fail("The event end must be on or after the start.")
        val["team"]=ref("teams",val["team"])
        team=store.find(db,user,"teams",val["team"]) if val["team"] else {}
        if old and old.get("team")==val["team"]:
            val["roster"]=old.get("roster",[])
        else:
            val["roster"]=team.get("members",[])
        for p in val["roster"]:
            ref("people",p)
        val["status"]=option(data.get("status","Discovered"),STATUSES)
        val["admin"]={}
        for k,v in obj(data.get("admin",{})).items():
            val["admin"][required(k,120)]={"status":option(obj(v).get("status","Pending"),ADMIN_STATES),
                                          "reference":txt(v.get("reference"),500)}
        val["history"]=list(old.get("history",[]))
        if old.get("status")!=val["status"]:
            val["history"].append({"status":val["status"],"at":now()})
        dup=duplicate(store.all(db,user,"events"),val,key)
        if dup:
            fail("This event already exists: "+dup["name"],409)
    elif kind=="tasks":
        val={"title":required(data.get("title")),"event":ref("events",data.get("event")),"round":txt(data.get("round"),180),
             "assignee":ref("people",data.get("assignee")),"type":option(data.get("type","Other"),TASK_TYPES),
             "due":iso_value(data.get("due",""),tz),"offsets":offsets(data.get("offsets",settings["offsets"])),
             "importance":option(data.get("importance","Normal"),["High","Normal","Low"]),
             "done":data.get("done") is True,"created":old.get("created",now()),
             "snooze":iso_value(data.get("snooze",""),tz),"dismissed":old.get("dismissed","")}
        if old and (old["due"]!=val["due"] or old.get("done") and not val["done"]):
            val["dismissed"]=""
            val["snooze"]=""
    elif kind=="messages":
        val={"event":ref("events",required(data.get("event"),80)),"subject":required(data.get("subject"),300),
             "body":required(data.get("body"),15000),"at":now()}
        store.log(db,user,"Message draft saved",val["subject"],val["event"])
    elif kind=="templates":
        mock=data.get("practice") is True
        url="" if mock else google_url(required(data.get("url"),2000), False)
        val={"name":required(data.get("name")),"url":url,"purpose":txt(data.get("purpose"),500),
             "adminTarget":option(data.get("adminTarget","Internal registration form"),["",*ADMIN,*settings["adminFields"]]),
             "practice":mock,"questions":[],"apiFormId":txt(data.get("apiFormId",""),200)}
        if val["apiFormId"] and not re.fullmatch(r"[\w-]+",val["apiFormId"]):
            fail("Invalid Forms API form ID.")
        for i,q in enumerate(listing(data.get("questions",[]),100)):
            q=obj(q)
            entry=txt(q.get("entry"),70)
            if entry and not re.fullmatch(r"entry\.\d+",entry):
                fail("A prefill field ID must look like entry.12345.")
            typ=option(q.get("type","text"),Q_TYPES)
            choices=[required(x,600) for x in listing(q.get("options",[]),150)]
            val["questions"].append({"id":f"q{i+1}","label":required(q.get("label"),600),"type":typ,"entry":entry,
                                      "required":q.get("required") is True,"options":choices})
        if not val["questions"]:
            fail("Add at least one visible question or import a form section.")
    else:
        fail("This type cannot be edited here.",404)
    result=store.put(db,user,kind,val,key,old.get("rev"))
    if kind=="events" and not old:
        for d in listing(data.get("deadlines",[]),80):
            save_record(store,db,user,"tasks",{**obj(d),"event":result["id"],"type":d.get("type") or infer_type(d.get("title",""))})
        if data.get("makeChecklist") is True:
            for req in re.split(r"[\n;]+",val["requirements"]):
                if req.strip():
                    save_record(store,db,user,"tasks",{"title":req.strip()[:180],"event":result["id"],"type":"Submission"})
    if kind in ("events","teams","people","templates") or (kind=="tasks" and (not old or old["done"]!=result["done"])):
        store.log(db,user,{"events":"Event","teams":"Team","people":"Teammate","templates":"Form template","tasks":"Task"}[kind]+(" updated" if old else " added"),
                  result.get("name") or result.get("title",""),result["id"] if kind=="events" else result.get("event",""))
    return result


def infer_type(label):
    label=label.lower()
    for word,kind in (("internal","Internal form"),("registr","Registration"),("ppt","Submission"),("abstract","Submission"),
                      ("submi","Submission"),("interview","Interview"),("round","Round"),("present","Presentation"),("result","Results")):
        if word in label:
            return kind
    return "Other"


def alerts(state, moment=None):
    moment=moment or datetime.now(timezone.utc)
    zone=state["settings"]["timezone"]
    found=[]
    for t in state["tasks"]:
        if t["done"] or not t["due"]:
            continue
        due=due_dt(t["due"],zone)
        reached=[due-timedelta(minutes=m) for m in [*t["offsets"],0] if due-timedelta(minutes=m)<=moment]
        if not reached:
            continue
        at=max(reached)
        if t.get("snooze"):
            snooze=due_dt(t["snooze"],zone)
            if snooze>moment:
                continue
            at=max(at,snooze)
        stamp=at.astimezone(timezone.utc).isoformat(timespec="seconds")
        if t.get("dismissed") and datetime.fromisoformat(t["dismissed"])>=at:
            continue
        found.append({"task":t["id"],"title":t["title"],"event":t["event"],"due":t["due"],"at":stamp})
    return sorted(found,key=lambda r:r["at"],reverse=True)


def priorities(state,moment=None):
    moment=moment or datetime.now(timezone.utc)
    zone=state["settings"]["timezone"]
    items=[]
    for t in state["tasks"]:
        if t["done"]:
            continue
        base={"High":30,"Normal":15,"Low":5}[t["importance"]]
        h=(due_dt(t["due"],zone,True)-moment).total_seconds()/3600 if t["due"] else 100000
        points,reason=next((val for bound,val in [(0,(70,"Overdue")),(24,(60,"Due within 24 hours")),(72,(45,"Due within 3 days")),
                               (168,(25,"Due this week"))] if h<=bound),(0,"No near deadline"))
        items.append({"id":t["id"],"score":base+points,"reason":f"{reason} (+{points}) · {t['importance'].lower()} importance (+{base})","hours":round(h,2)})
    return sorted(items,key=lambda p:(-p["score"],p["hours"]))


def insights(state):
    zone=state["settings"]["timezone"]
    today=datetime.now(ZoneInfo(zone)).date().isoformat()
    active=[e for e in state["events"] if e["status"] not in TERMINAL]
    signals=[]
    for i,e in enumerate(active):
        def add(msg):
            signals.append({"event":e["id"],"text":msg})
        for other in active[i+1:]:
            if e["start"] and other["start"] and max(e["start"],other["start"])<=min(e["end"] or e["start"],other["end"] or other["start"]):
                shared=set(e["roster"])&set(other["roster"])
                add("Schedule overlaps with "+other["name"]+(f" · {len(shared)} shared teammate(s)" if shared else ""))
        size=e["teamSize"]
        nums=[int(x) for x in re.findall(r"\d+",size)]
        total=1+len(e["roster"])
        if nums:
            lo,hi=(min(nums),max(nums)) if len(nums)>1 else ((1,nums[0]) if re.search(r"up to|max",size,re.I) else (nums[0],999) if re.search(r"at least|min",size,re.I) else (nums[0],nums[0]))
            if not lo<=total<=hi:
                add(f"Team size is {total}. The event lists {size}.")
        year=re.search(r"(?:only\s+)?(?:year\s*([1-5])|([1-5])(?:st|nd|rd|th)?[\s-]+year)\s*(?:students?\s*)?only\b",e["eligibility"],re.I)
        profile_year=re.search(r"\d",state["profile"].get("year",""))
        if year and profile_year and (year[1] or year[2])!=profile_year[0]:
            add("Check eligibility against your saved year of study.")
        for label,record in e["admin"].items():
            if record["status"] in ("Pending","Requested"):
                add(label+" · "+record["status"].lower())
        doc_types={d["type"] for d in state["documents"] if d["event"]==e["id"]}
        for kind in ("Registration proof","Shortlisting proof","Participation certificate","Achievement certificate"):
            if e["admin"].get(kind,{}).get("status") in ("Pending","Requested") and kind not in doc_types:
                add("Missing document: "+kind)
        for p in state["people"]:
            if p["id"] in e["roster"] and (not p.get("register") or not p.get("collegeEmail")):
                add("Missing register number or college email for "+p["name"])
        if e["status"]=="Registration Pending" and not state["profile"].get("register"):
            add("Add your register number to finish registration details.")
    for e in state["events"]:
        if e["status"] not in TERMINAL:
            continue
        for label,record in e["admin"].items():
            if record["status"] in ("Pending","Requested"):
                signals.append({"event":e["id"],"text":label+" · "+record["status"].lower()})
    return signals


def remove_record(store,db,user,kind,key,rev):
    old=store.find(db,user,kind,key)
    if old["rev"]!=rev:
        fail("Refresh before deleting this item.",409)
    state=store.state(db,user)
    used=False
    if kind=="teams":
        used=any(e["team"]==key for e in state["events"])
    elif kind=="people":
        used=any(key in t["members"] for t in state["teams"]) or any(key in e["roster"] for e in state["events"]) or any(t["assignee"]==key for t in state["tasks"])
    elif kind=="templates":
        used=any(a["template"]==key for a in state["attempts"])
    elif kind=="documents":
        used=any(a.get("document")==key for a in state["attempts"]) or any(p.get("resume")==key for p in [state["profile"],*state["people"]])
        if not used:
            db.execute("DELETE FROM file_versions WHERE owner=? AND document=?",(user,key))
    elif kind=="events":
        used=any(r.get("event")==key for k in ("tasks","attempts","documents","messages") for r in state[k])
    elif kind not in ("tasks","messages"):
        fail("This record cannot be deleted here.")
    if used:
        fail("This item is used by other records. Remove its links first, or keep it for your history.",409)
    store.remove(db,user,kind,key)
