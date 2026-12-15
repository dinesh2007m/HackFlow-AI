import re
import secrets
from datetime import date, datetime, time, timedelta, timezone
from urllib.parse import urlencode, urlsplit

import httpx

from .db import fail, identifier, now
from .domain import norm, obj, txt
from .importer import google_url
from .label_model import predict

ALIASES={
 "name":["full name","student name","your name","name"], "register":["reg no","register no","registration number","register number","roll number","roll no","student id","reg number","regno"],
 "collegeEmail":["college email id","college mail id","college email","institutional email","student email"],"personalEmail":["personal email","personal mail"],
 "phone":["mobile number","contact number","phone number","phone","mobile"],"college":["college name","institution name","college"],
 "department":["department","branch","programme","program"],"year":["year of study","academic year","study year","year"],
 "semester":["semester","sem"],"lab":["special lab","lab name"],"skills":["technical skills","skills"],"github":["github profile","github"],
 "linkedin":["linkedin profile","linkedin"]}
EVENT_ALIASES={"name":["event name","hackathon name","name of the hackathon","name of event","name of the event","competition name"],
 "organizer":["organizer","organiser","organized by"],"website":["event link","event website","hackathon url","registration link"],
 "venue":["venue","event location"],"mode":["event mode","mode of participation","mode"],"start":["event date","start date","date of event"],
 "end":["end date"],"category":["event category"],"prizes":["prize details"],"github":["project repository","project github"],"demo":["demo video"]}
TEAM_ALIASES={"name":["team name","name of team"],"size":["team size","number of members"],"leader":["team leader","leader name","captain name"]}
READY={"Submitted","Verified"}


def fields(state,event):
    profile=state["profile"]
    team=next((t for t in state["teams"] if t["id"]==event["team"]),{})
    people={p["id"]:p for p in state["people"]}
    values={"profile."+k:v for k,v in profile.items() if isinstance(v,str) and k not in ("id","resume")}
    values.update({"custom."+k:v for k,v in profile.get("custom",{}).items()})
    values.update({"event."+k:event.get(k,"") for k in EVENT_ALIASES})
    values.update({"team.name":team.get("name",""),"team.size":str(1+len(event["roster"])),
                   "team.leader":(people.get(team.get("leader"),{}) or profile).get("name","")})
    for i,pid in enumerate(event["roster"],1):
        person=people.get(pid,{})
        for key in ALIASES:
            values[f"member{i}.{key}"]=person.get(key,"")
    return values


def best_alias(s,aliases):
    scores=[]
    for key,labels in aliases.items():
        lengths=[len(a) for a in labels if re.search(r"\b"+re.escape(a)+r"\b",s)]
        if lengths:
            scores.append((max(lengths),key))
    if scores:
        scores.sort(reverse=True)
        if len(scores)==1 or scores[0][0]>scores[1][0]:
            return scores[0][1]
    return ""


def match(q,values,remembered,state,event):
    label=norm(q["label"])
    mapping=remembered.get(label,"")
    confidence="Learned" if mapping in values else ""
    score=None
    blocked=re.search(r"\b(password|passcode|otp|pin|token|secret|captcha|signature|consent|bank|aadhaar|passport|guardian|parent|emergency|mentor|faculty)\b",label)
    if blocked or q["type"]=="manual":
        return {"value":"","source":"","confidence":"Manual","manual":True,"suggestedDoc":""}
    if not confidence:
        mapping=""
        member=re.search(r"\b(?:team\s*mate|member)\s*(?:no |number )?(\d+)\b",label)
        if member:
            key=best_alias(label,ALIASES)
            if not key:
                found,score=predict("form",label[member.end():].strip())
                if found.startswith("profile."):
                    key=found.partition(".")[2]
            if key:
                mapping="member"+member[1]+"."+key
        elif not re.search(r"\b(?:participant|student)\s*\d+\b|\b(?:event|team) registration (?:no|number|id)\b|\bregistration (?:no|number|id) (?:of|for) (?:the )?(?:event|team)",label):
            for prefix,aliases in (("event",EVENT_ALIASES),("team",TEAM_ALIASES),("profile",ALIASES)):
                key=best_alias(label,aliases)
                if key:
                    mapping=prefix+"."+key
                    break
            if not mapping and not re.search(r"\b(member|teammate|leader|captain|other|another)\b",label):
                mapping,score=predict("form",label)
        confidence=("Similarity" if score else "High") if mapping else "Review"
    value=values.get(mapping,"")
    if q["type"]=="file":
        hints={"Registration proof":["registr","payment"],"Shortlisting proof":["shortlist","selection"],"Presentation":["ppt","presentation"],
               "Abstract":["abstract"],"Resume":["resume","cv"],"Participation certificate":["participation","certificate"],
               "Achievement certificate":["achievement","award"],"Permission letter":["permission","on duty"]}
        preferred=[k for k,words in hints.items() if any(w in label for w in words)]
        docs=[d for d in state["documents"] if d.get("version") and (d["event"]==event["id"] or d["id"]==state["profile"].get("resume"))
              and (not preferred or d["type"] in preferred)]
        return {"value":"","source":"","confidence":"Manual","manual":True,"suggestedDoc":next((d["id"] for d in reversed(docs)),"")}
    if q["type"] in ("choice","dropdown","checkbox") and value:
        parts=[v.strip() for v in value.split(",")] if q["type"]=="checkbox" else [value]
        options={norm(x):x for x in q["options"]}
        found=[options[norm(x)] for x in parts if norm(x) in options]
        value=(found if q["type"]=="checkbox" else (found[0] if found else "")) if len(found)==len(parts) else ""
    return {"value":value,"source":mapping,"similarity":score if value else None,"confidence":confidence if value else "Review","manual":q["type"]=="manual","suggestedDoc":""}


def validate(questions,answers,practice):
    normalized={}
    issues=[]
    for q in questions:
        a=obj(answers.get(q["id"],{}))
        val=a.get("value","")
        manual=q["type"] in ("file","manual") or a.get("manual") is True
        if q["type"]=="checkbox":
            if not isinstance(val,list):
                val=[] if not val else [txt(val)]
            val=list(dict.fromkeys(txt(x,2000) for x in val))
        else:
            val=txt(val,12000)
        if manual and practice and q["required"]:
            issues.append(q["label"]+" requires an answer in the practice form.")
        elif not manual:
            if q["required"] and not val:
                issues.append(q["label"]+" is required.")
            if val and q["type"] in ("choice","dropdown","checkbox"):
                vals=val if isinstance(val,list) else [val]
                if any(x not in q["options"] for x in vals):
                    issues.append("Check the options for "+q["label"]+".")
            if val and q["type"] in ("date","time"):
                try:
                    (date if q["type"]=="date" else time).fromisoformat(val)
                except ValueError:
                    issues.append("Check the "+q["type"]+" for "+q["label"]+".")
        normalized[q["id"]]={**a,"value":val,"source":txt(a.get("source",""),230),"manual":manual}
    return normalized,issues


def prepare(store,db,user,data):
    state=store.state(db,user)
    event=store.find(db,user,"events",data.get("event",""))
    template=store.find(db,user,"templates",data.get("template",""))
    identity="practice:"+template["id"] if template["practice"] else template["url"]
    for a in state["attempts"]:
        if a["identity"]==identity and a["event"]==event["id"]:
            return a
    vals=fields(state,event)
    answers={q["id"]:match(q,vals,state["settings"]["mappings"],state,event) for q in template["questions"]}
    status="Autofilled" if any(x["value"] for x in answers.values()) else "Draft"
    return store.put(db,user,"attempts",{"template":template["id"],"event":event["id"],"identity":identity,"name":template["name"],
            "questions":template["questions"],"apiFormId":template.get("apiFormId",""),"practice":template["practice"],
            "adminTarget":template.get("adminTarget","Internal registration form"),
            "answers":answers,"status":status,"created":now(),"approvedAt":"","nonce":"","evidence":"","document":"","error":""})


def ready_attempt(store,db,user,a,data,stage):
    if a["status"] not in ("Draft","Autofilled","Awaiting Approval","Submission Failed"):
        fail("This submission already has an approved handoff or receipt.",409)
    state=store.state(db,user)
    event=store.find(db,user,"events",a["event"])
    vals=fields(state,event)
    answers,issues=validate(a["questions"],obj(data.get("answers",a["answers"])),a["practice"])
    if stage=="review" and issues:
        fail(" ".join(issues[:6]))
    settings=state["settings"]
    learned=False
    for q in a["questions"]:
        x=answers[q["id"]]
        if x.get("remember") and x["source"] in vals:
            settings["mappings"][norm(q["label"])]=x["source"]
            learned=True
        x["remember"]=False
    if learned:
        store.put(db,user,"settings",settings,"main",settings["rev"])
    a.update(answers=answers,status="Awaiting Approval" if stage=="review" else "Draft",error="")
    return a


def handoff(store,db,user,a):
    if a["status"]!="Awaiting Approval":
        fail("Review the answers before approving this handoff.",409)
    a.update(approvedAt=now(),nonce=secrets.token_urlsafe(24),status="Awaiting confirmation")
    if a["practice"]:
        rid="HF-"+identifier()[:12].upper()
        evidence={"id":rid,"provider":"Local practice form","at":now(),"answers":a["answers"],"event":a["event"]}
        db.execute("INSERT INTO receipts VALUES (?,?,?,?)",(user,a["id"],rid,store.encode(evidence)))
        a.update(status="Submitted",evidence="Local practice receipt "+rid)
    return a


def packet(a):
    if a["status"]!="Awaiting confirmation" or a["practice"]:
        fail("Approve the external handoff first.",409)
    params=[("usp","pp_url")]
    answers=[]
    for q in a["questions"]:
        ans=a["answers"][q["id"]]
        if ans["manual"] or not ans["value"]:
            continue
        answers.append({"label":q["label"],"type":q["type"],"value":ans["value"]})
        if q["entry"] and "/viewform" in a["identity"]:
            for v in ans["value"] if isinstance(ans["value"],list) else [ans["value"]]:
                params.append((q["entry"],v))
    uri=a["identity"]
    if len(params)>1:
        candidate=uri+"?"+urlencode(params)
        if len(candidate)<=7500:
            uri=candidate
    return {"url":uri,"packet":{"hackflow":1,"form":a["identity"],"nonce":a["nonce"],"answers":answers}}


def capture(store,db,user,a,data):
    if a["status"]!="Awaiting confirmation" or a["practice"]:
        fail("There is no open Google Forms handoff.",409)
    rec=obj(data.get("receipt",{}))
    if rec:
        observed=txt(rec.get("url"),1800)
        if google_url(observed,False)!=a["identity"] or not urlsplit(observed).path.endswith("/formResponse"):
            fail("This confirmation belongs to a different form.")
        if not secrets.compare_digest(str(rec.get("nonce","")),a["nonce"]) or rec.get("message") not in (
            "Your response has been recorded.","Your response has been submitted."):
            fail("The confirmation does not match the approved handoff.")
        try:
            when=datetime.fromisoformat(rec["at"].replace("Z","+00:00"))
            if when<datetime.fromisoformat(a["approvedAt"])-timedelta(seconds=2) or when>datetime.now(timezone.utc)+timedelta(minutes=5):
                raise ValueError
        except (TypeError,ValueError,KeyError):
            fail("Invalid confirmation time.")
        a["evidence"]="Browser-observed Google Forms confirmation · "+rec["message"]
    else:
        doc=store.find(db,user,"documents",data.get("document",""))
        if doc["event"]!=a["event"] or not doc.get("version") or data.get("attest") is not True:
            fail("Attach a receipt file for this event and confirm that the form accepted your response.")
        a["document"]=doc["id"]
        a["evidence"]="User-attested confirmation · "+doc["name"]
    a["status"]="Submitted"
    a["recordedAt"]=now()
    return a


def verify_google(a, profile, token, response_id):
    form_id=a["apiFormId"]
    if not form_id or not re.fullmatch(r"[\w-]+",response_id):
        fail("Configure the editor/API form ID in the template and supply the Google response ID.")
    headers={"Authorization":"Bearer "+required_token(token)}
    base="https://forms.googleapis.com/v1/forms/"+form_id
    try:
        with httpx.Client(timeout=10,trust_env=False) as client:
            form=client.get(base,headers=headers)
            response=client.get(base+"/responses/"+response_id,headers=headers)
            if form.status_code!=200 or response.status_code!=200:
                fail("Google could not confirm the form and response with this access.")
            form, response=form.json(),response.json()
    except (httpx.HTTPError,ValueError):
        fail("Google verification was unavailable. The saved submission is unchanged.")
    if google_url(form.get("responderUri",""),False)!=a["identity"] or response.get("responseId")!=response_id:
        fail("Google returned a different form or response.")
    email=response.get("respondentEmail","").lower()
    if not email or email not in [profile.get(k,"").lower() for k in ("collegeEmail","personalEmail")]:
        fail("The receipt needs a collected email matching your saved profile.")
    try:
        if datetime.fromisoformat(response["lastSubmittedTime"].replace("Z","+00:00"))<datetime.fromisoformat(a["approvedAt"]):
            fail("This response predates the approved handoff.")
    except (KeyError,ValueError,TypeError):
        fail("Google did not return a usable confirmation time.")
    title_map={norm(i.get("title","")):i.get("questionItem",{}).get("question",{}).get("questionId") for i in form.get("items",[])}
    identity_match=False
    for q in a["questions"]:
        ans=a["answers"][q["id"]]
        if ans["source"]!="event.name" or not ans["value"] or ans["manual"]:
            continue
        returned=response.get("answers",{}).get(title_map.get(norm(q["label"])),{}).get("textAnswers",{}).get("answers",[])
        identity_match |= any(norm(v.get("value",""))==norm(ans["value"]) for v in returned)
    if not identity_match:
        fail("Independent verification needs a matching event-name answer in Google's response.")
    return {"provider":"Google Forms REST","id":response_id,"at":response["lastSubmittedTime"]}


def required_token(value):
    if not value or len(value)>4096 or re.search(r"\s",value):
        fail("Enter a valid owner-authorized OAuth access token.")
    return value
