"""Small illustrative challenge set. Do not use these results as production accuracy."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hackflow.label_model import predict,TRAINING

cases={
    "form":{
        "Your course specialisation":"profile.department",
        "Your university roll code":"profile.register",
        "Official campus email address":"profile.collegeEmail",
        "Your group title":"team.name",
        "Competition title":"event.name",
        "Host organisation":"event.organizer",
        "Degree discipline":"profile.department",
        "Name of your university":"profile.college",
        "Your field of study":"profile.department",
        "Applicant full legal name":"profile.name",
        "Project nickname":"",
        "Travel reimbursement amount":"",
        "Project abstract":"",
        "Food preference":""
    },
    "event":{
        "How submissions are scored":"judging",
        "Files to be submitted":"requirements",
        "Eligible participants only":"eligibility",
        "Members in each group":"teamSize",
        "Organizing institution":"organizer",
        "Winning reward":"prizes",
        "Your reporting location":"venue",
        "Allowed team members":"teamSize",
        "Volunteer information":"",
        "Accommodation arrangements":"",
        "Official announcement":"",
        "Code of conduct":""
    }
}
if __name__=="__main__":
    if os.getenv("HACKFLOW_MATCHER","tfidf")!="tfidf":
        raise SystemExit("Enable TF-IDF to measure the model.")
    assigned=correct=abstained=unknown=bad=0
    for group,items in cases.items():
        for text,expected in items.items():
            assert all(text.casefold()!=t.casefold() for values in TRAINING[group].values() for t in values)
            found,score=predict(group,text)
            if expected:
                assigned+=1
                if expected==found:correct+=1
                elif found:bad+=1
                else:abstained+=1
            else:
                unknown+=1
            print(group,text,expected or "none",found or "abstain",score,sep=" | ")
    negative=sum(not predict(g,s)[0] for g,items in cases.items() for s,e in items.items() if not e)
    print("Mapped examples",assigned,"correct",correct,"abstained",abstained,"wrong",bad)
    print("Out-of-scope examples",unknown,"abstained",negative)
