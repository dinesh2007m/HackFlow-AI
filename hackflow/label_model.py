"""Small supervised nearest-neighbour classifier. Only labels enter the index."""
import math
import os
import re
from collections import Counter
from functools import lru_cache

# Fictional examples authored for this project. No user values or external model weights.
TRAINING = {
    "event": {
        "eligibility": ("eligible participants", "who is eligible", "entry criteria", "open to", "eligible applicants"),
        "teamSize": ("participants per team", "group strength", "number of team members", "allowed team strength", "members per group"),
        "organizer": ("organising institution", "hosting organisation", "organizing institute", "event host"),
        "requirements": ("items to upload", "files to submit", "materials required for submission", "required uploads", "submission checklist"),
        "venue": ("event location", "where to report", "host campus"),
        "judging": ("scoring parameters", "evaluation rubric", "how entries are scored"),
        "prizes": ("rewards and recognition", "winning rewards", "cash awards"),
    },
    "form": {
        "profile.department": ("field of study", "academic discipline", "stream of engineering", "course specialization", "degree specialisation"),
        "profile.collegeEmail": ("institute mail address", "campus email address", "university email address", "official academic email"),
        "profile.college": ("university attended", "educational institution", "institute you attend"),
        "profile.register": ("student enrolment code", "enrollment number", "university roll code"),
        "profile.name": ("participant full legal name", "full legal name", "applicant full name"),
        "team.size": ("headcount of your group", "total participants in your team", "how many people are in your group"),
        "team.name": ("what is your team called", "group title", "squad title"),
        "event.name": ("title of the competition", "which competition are you attending", "event title"),
        "event.organizer": ("hosting institution", "organising body", "hosting organisation"),
    }
}


def features(label):
    label = " ".join(re.findall(r"[a-z0-9]+", label.lower()))
    tokens = Counter("w:" + x for x in label.split() if len(x) > 2)
    padded = " " + label + " "
    for n in (3, 4):
        tokens.update(padded[i:i+n] for i in range(len(padded)-n+1))
    return tokens


class LabelIndex:
    def __init__(self, examples):
        docs = [(key, features(label)) for key, labels in examples.items() for label in labels]
        df = Counter(k for _, doc in docs for k in doc)
        self.idf = {k: 1 + math.log((1+len(docs))/(1+count)) for k,count in df.items()}
        self.samples = [(key, self.vector(doc)) for key, doc in docs]

    def vector(self, doc):
        v = {k:(1+math.log(v))*self.idf.get(k, 3.5) for k,v in doc.items()}
        norm = math.sqrt(sum(n*n for n in v.values())) or 1
        return {k:v/norm for k,v in v.items()}

    def predict(self, label):
        query = self.vector(features(label))
        scores = {}
        for key, sample in self.samples:
            similarity = sum(weight*query.get(k,0) for k,weight in sample.items())
            scores[key] = max(scores.get(key,0), similarity)
        (key, best), (_, second) = sorted(scores.items(), key=lambda pair:-pair[1])[:2]
        if best < .56 or best-second < .13:
            return "", 0
        return key, round(100*best)


@lru_cache(maxsize=2)
def index(group):
    return LabelIndex(TRAINING[group])


def predict(group, label):
    if os.getenv("HACKFLOW_MATCHER","tfidf") != "tfidf" or not 4 <= len(label) <= 100:
        return "", 0
    return index(group).predict(label)

