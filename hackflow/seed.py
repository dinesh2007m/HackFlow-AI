from datetime import datetime,timedelta
from zoneinfo import ZoneInfo

from .db import DEFAULT_SETTINGS, now
from .domain import save_record


def initialize(s,d,u,name,demo=False):
    s.put(d,u,"settings",DEFAULT_SETTINGS,"main")
    s.put(d,u,"profile",{"name":name,"custom":{}},"main")
    if not demo:
        return
    today=datetime.now(ZoneInfo("Asia/Kolkata")).replace(second=0,microsecond=0)
    def day(offset):
        return (today+timedelta(days=offset)).date().isoformat()
    def due(offset,hour):
        return (today+timedelta(days=offset)).replace(hour=hour,minute=0).isoformat()
    p=s.find(d,u,"profile","main")
    save_record(s,d,u,"profile",{**p,"name":"Mira Vale","register":"DEMO-104","collegeEmail":"mira@example.test",
               "college":"Northlight Institute","department":"Computer Science","year":"3","semester":"5","skills":"Python, Design"},"main")
    people=[]
    for name,reg,email in [("Ivo Lane","DEMO-126","ivo@example.test"),("Tara Reed","DEMO-138","tara@example.test"),("Arun Moss","DEMO-150","arun@example.test")]:
        people.append(save_record(s,d,u,"people",{"name":name,"register":reg,"collegeEmail":email,"consent":True}))
    team=save_record(s,d,u,"teams",{"name":"Team Meridian","members":[p["id"] for p in people[:2]],"type":"Permanent"})
    duo=save_record(s,d,u,"teams",{"name":"Field Notes","members":[people[2]["id"]],"type":"Temporary"})
    events=[]
    for name,organizer,category,status,teamid,days,mode in [
        ("Orbit Buildathon","Orbit Collective","Applied AI","Round In Progress",team["id"],4,"Hybrid"),
        ("GreenGrid Challenge","Earthworks Lab","Sustainability","Shortlisted",duo["id"],9,"Offline"),
        ("Open Data Sprint","Open Atlas","Open innovation","Registered",team["id"],9,"Online"),
        ("Campus Design Jam","Northlight Institute","Design","Interested","",14,"Offline"),
        ("Signal Systems Cup","Signal Studio","Engineering","Winner",team["id"],-7,"Online")]:
        admin={"Internal registration form":{"status":"Pending","reference":""},"BIP logger":{"status":"Requested","reference":""}} if not events else {}
        if status=="Winner":
            admin={"Participation certificate":{"status":"Done","reference":"Fictional sample record"},"Activity Points":{"status":"Pending","reference":""}}
        e=save_record(s,d,u,"events",{"name":name,"organizer":organizer,"category":category,"status":status,"team":teamid,
                      "start":day(days),"end":day(days+1),"mode":mode,"teamSize":"1–4 members","admin":admin})
        events.append(e)
    for title,idx,off,h,kind,importance in [
        ("Submit the concept deck",0,1,18,"Submission","High"),("Complete the internal college form",0,2,12,"Internal form","High"),
        ("Upload the shortlist proof",1,3,17,"Submission","Normal"),("Review the prototype",2,5,10,"Prototype","Normal"),
        ("Claim Activity Points",4,6,16,"Activity Points","Low")]:
        save_record(s,d,u,"tasks",{"title":title,"event":events[idx]["id"],"type":kind,"due":due(off,h),"importance":importance})
    save_record(s,d,u,"templates",{"name":"College event registration","practice":True,"purpose":"Practice internal registration",
        "questions":[{"label":"Full name","type":"text","required":True},{"label":"Roll number","type":"text","required":True},
                     {"label":"Hackathon name","type":"text","required":True},{"label":"Team name","type":"text","required":False},
                     {"label":"Member 1 college email","type":"text","required":False},
                     {"label":"Your academic discipline","type":"text","required":False},
                     {"label":"Project nickname","type":"text","required":False}]})
    from .vault import save_document
    save_document(s,d,u,{"name":"Signal Systems Cup · sample award","event":events[-1]["id"],"type":"Achievement certificate",
                  "tags":"fictional, sample"},"sample-award.txt",b"Fictional demo certificate\nSignal Systems Cup\nTeam Meridian - Winner\nFor product demonstration only.")
    s.log(d,u,"Demo workspace created","Fictional events and teammates are ready to explore.")
