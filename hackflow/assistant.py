import re
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo

from .domain import STATUSES, TERMINAL, due_dt, insights, norm, priorities

DRAFTS=["BIP logger request","On-Duty permission","Faculty approval","Missing portal record","Certificate request",
        "Activity Point claim","Deadline extension","Travel permission"]
PURPOSE={
"BIP logger request":"create a BIP logger for {event} and share the logger ID so our team can record its participation",
"On-Duty permission":"grant On-Duty permission for our participation in {event}",
"Faculty approval":"review and approve our participation in {event}",
"Missing portal record":"check the missing portal record for {event} and advise us on the correction",
"Certificate request":"share the participation certificate for {event} or let us know when it will be available",
"Activity Point claim":"review our Activity Point claim for {event} and let us know if further evidence is required",
"Deadline extension":"consider an extension for {event} and let us know whether a revised deadline can be offered",
"Travel permission":"grant permission for our team to travel to {event}"}


def draft_message(state,event,kind):
    prof=state["profile"]
    team=next((t for t in state["teams"] if t["id"]==event["team"]),{})
    names=[p["name"] for pid in event["roster"] for p in state["people"] if p["id"]==pid]
    context=[]
    for label,k in (("Organizer","organizer"),("Venue","venue"),("Mode","mode")):
        if event[k]:
            context.append(f"{label}: {event[k]}")
    if event["start"]:
        context.append("Event dates: "+event["start"]+(" to "+event["end"] if event["end"] and event["end"]!=event["start"] else ""))
    if team:
        context.append("Team: "+team["name"])
    if names:
        context.append("Teammates: "+", ".join(names))
    context.append("Participation status: "+event["status"])
    sign="\n".join(v for v in (prof.get("name",""),prof.get("register",""),prof.get("department",""),prof.get("college","")) if v)
    body="Dear Sir/Madam,\n\nI am writing to request that you "+PURPOSE[kind].format(event=event["name"])+".\n\n"+"\n".join(context)
    body+="\n\nPlease let me know if any further details are required.\n\nThank you,\n"+(sign or "[Your name]")
    return {"subject":kind+" – "+event["name"],"body":body}


def answer(st,question):
    q=norm(question)
    tz=st["settings"]["timezone"]
    now=datetime.now(timezone.utc)
    today=now.astimezone(ZoneInfo(tz)).date()
    events=st["events"]
    byid={e["id"]:e for e in events}
    def item(title,detail="",event=""):
        return {"title":title,"detail":detail,"event":event}
    def out(summary,rows=(),action=None):
        return {"summary":summary,"rows":list(rows)[:100],"action":action}
    def event_rows(es):
        return [item(e["name"],e["status"],e["id"]) for e in es]
    target=next((e for e in sorted(events,key=lambda e:-len(e["name"])) if norm(e["name"]) in q),None)
    m=re.match(r"(?:create|add)(?: an?| new)? (?:event|hackathon)\s+(.+)",question.strip(),re.I)
    if m:
        return out("Review this new event before saving it.",action={"type":"event","name":m[1].strip(" '\"")[:180]})
    if re.match(r"^(set|mark|update|move|change)\b",q):
        status=next((s for s in sorted(STATUSES,key=len,reverse=True) if norm(s) in q),None)
        if target and status:
            return out("Review this participation update.",action={"type":"status","event":target["id"],"status":status})
        return out("Include the saved event name and a status, for example “Mark Orbit Buildathon as Shortlisted”.")
    if re.match(r"^(remind|schedule|add (?:a )?reminder|create (?:a )?task)",q):
        from .importer import extract_date
        due=extract_date(question,tz)
        if not due and re.search(r"\b(today|tomorrow)\b",q):
            when=today+timedelta(days=int("tomorrow" in q))
            due=extract_date(when.isoformat()+" "+question,tz)
        return out("Review the reminder title and time.",action={"type":"task","title":re.sub(r"^(remind me to |remind me |schedule |add (?:a )?reminder |create (?:a )?task )","",question,flags=re.I)[:180],
                   "event":target["id"] if target else "","due":due})
    if re.search(r"\b(prepare|fill|autofill)\b",q) and "form" in q:
        return out("Select a template to prepare the answers.",action={"type":"form","event":target["id"] if target else ""})
    if "overlap" in q or "conflict" in q:
        return out("Schedule conflicts in your workspace.",[item(byid[s["event"]]["name"],s["text"],s["event"]) for s in insights(st) if "overlaps" in s["text"]])
    if "teammate" in q or "team member" in q:
        if not target:
            return out("Include the saved event name to see its team.",event_rows(events))
        return out("Team for "+target["name"]+".",[item(st["profile"].get("name") or "You","You",target["id"])]+
                   [item(p["name"],p.get("department",""),target["id"]) for p in st["people"] if p["id"] in target["roster"]])
    if "certificate" in q:
        missing=[e for e in events if ("Participation certificate" in e["admin"] or e["status"] in ("Completed","Winner","Runner-up"))
                 and not any(d["event"]==e["id"] and d["type"]=="Participation certificate" and d["version"] for d in st["documents"])]
        return out("Events waiting for a participation certificate file.",event_rows(missing))
    scope=[target] if target else events
    if "active" in q:
        opened=[e for e in scope if e["status"] not in TERMINAL and (not e["end"] or e["end"]>=today.isoformat())]
        return out(f"{len(opened)} open events with no past end date.",event_rows(opened))
    if "approval" in q and not any(k in q for k in ("faculty","bip","form","activity point")):
        return out("Pending college decisions.",[item(e["name"],k+" · "+v["status"],e["id"]) for e in scope
            for k,v in e["admin"].items() if k in ("Faculty permission","On-Duty application","Round approval","BIP logger","Activity Points","Reimbursement") and v["status"] in ("Requested","Pending")])
    if "form" in q and ("incomplete" in q or "pending" in q):
        rows=[item(e["name"],"College registration pending",e["id"]) for e in scope
            if e["admin"].get("Internal registration form",{}).get("status") in ("Pending","Requested") or e["status"]=="Internal Form Pending"]
        rows.extend(item(a["name"],a["status"],a["event"]) for a in st["attempts"]
                    if not a["practice"] and a["status"] not in ("Submitted","Verified") and (not target or target["id"]==a["event"]))
        return out("Open internal registrations and unfinished external forms.",rows)
    if "form" in q or "bip" in q or "activity point" in q or "approval" in q:
        which="Internal registration form" if "form" in q else ("BIP logger" if "bip" in q else ("Activity Points" if "point" in q else "Faculty permission"))
        return out("Pending "+which.lower()+" records.",[item(e["name"],e["admin"].get(which,{}).get("status","Pending"),e["id"]) for e in events
            if e["admin"].get(which,{}).get("status") in ("Pending","Requested") or (which=="Internal registration form" and e["status"]=="Internal Form Pending")])
    tasks=[t for t in st["tasks"] if not t["done"] and (not target or t["event"]==target["id"])]
    if "submission" in q and not any(w in q for w in ("today","week")):
        pending=[t for t in tasks if t["type"] in ("Submission","Prototype","Presentation")]
        pending.sort(key=lambda t:due_dt(t["due"],tz,True) if t["due"] else datetime.max.replace(tzinfo=timezone.utc))
        return out("Open submission tasks, including undated deliverables.",[item(t["title"],byid.get(t["event"],{}).get("name","")+" · "+(t["due"] or "No due date"),t["event"]) for t in pending])
    tasks=[t for t in tasks if t["due"]]
    if "approach" in q or "upcoming" in q:
        upcoming=sorted((t for t in tasks if now<=due_dt(t["due"],tz,True)<=now+timedelta(days=7)),key=lambda t:due_dt(t["due"],tz,True))
        return out("Open deadlines within seven days.",[item(t["title"],t["due"],t["event"]) for t in upcoming])
    if "closest" in q or "next deadline" in q or "nearest" in q:
        tasks=sorted((t for t in tasks if due_dt(t["due"],tz,True)>=now),key=lambda t:due_dt(t["due"],tz))
        return out("Your next deadline.",[item(t["title"],t["due"],t["event"]) for t in tasks[:1]])
    if "today" in q or "pending" in q or "priority" in q or "week" in q:
        window=today+timedelta(days=7) if "week" in q else today
        pick={t["id"]:t for t in tasks if due_dt(t["due"],tz).astimezone(ZoneInfo(tz)).date()<=window and ("submission" not in q or t["type"]=="Submission")}
        return out("Open tasks due by "+window.isoformat()+", including overdue work.",[item(pick[p["id"]]["title"],p["reason"],pick[p["id"]]["event"]) for p in priorities(st) if p["id"] in pick])
    if any(w in q for w in ("hackathon","registered","events","shortlisted","wins","completed")):
        found=events
        if "registered" in q:
            found=[e for e in events if any(h["status"] in STATUSES[3:11]+["Winner","Runner-up","Result pending"] for h in e["history"])]
        elif "shortlisted" in q or "completed" in q or "wins" in q:
            desired="Shortlisted" if "shortlisted" in q else ("Winner" if "wins" in q else "Completed")
            found=[e for e in events if any(h["status"]==desired for h in e["history"])]
        return out(f"{len(found)} matching event(s) in your workspace.",event_rows(found))
    return out("I can look up saved events, deadlines, teammates, approvals, certificates and conflicts. Try “Which event has the closest deadline?”")
