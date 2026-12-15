"""Fictional local workspaces. No external forms, tokens or network calls."""
import os
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from fastapi import HTTPException

tmp=tempfile.TemporaryDirectory()
os.environ.setdefault("HACKFLOW_DATA",tmp.name)
from hackflow.app import create_app
from hackflow.db import Store,backup_cipher,pack
from hackflow.importer import event_import,fetch_public,file_kind
from hackflow.label_model import predict

class RoundTwo(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path=Path(folder.name)
        self.app=create_app(folder.name,["testserver"])
        self.c=TestClient(self.app,headers={"X-HackFlow":"1"})
        self.c.headers["X-CSRF"]=self.c.post("/api/auth/demo").json()["csrf"]
        self.state=self.c.get("/api/state").json()

    def ask(self,q):
        return self.c.post("/api/assistant",json={"question":q}).json()["rows"]

    def test_health_headers_expiry_and_secure_cookie(self):
        self.assertEqual(self.c.get("/healthz").json(),{"status":"ok"})
        self.assertEqual(self.c.get("/healthz",headers={"host":"wrong.test"}).status_code,400)
        with patch.dict(os.environ,{"HACKFLOW_SECURE_COOKIE":"1"}):
            c=TestClient(create_app(self.path,["testserver"]),base_url="https://testserver",headers={"X-HackFlow":"1"})
            r=c.post("/api/auth/demo")
            for flag in ("httponly","secure","samesite=strict"):
                self.assertIn(flag,r.headers["set-cookie"].lower())
            self.assertEqual(c.get("/api/state").status_code,200)
            with self.app.state.store.tx(True) as db:
                db.execute("UPDATE sessions SET expires=0")
            r=c.get("/api/state")
            self.assertEqual(r.status_code,401)
            self.assertEqual(r.headers["cache-control"],"no-store")
            self.assertIn("strict-transport-security",r.headers)

    def test_origin_csrf_invalid_session_and_size(self):
        for h in ({"Origin":"https://testserver"},{"Origin":"null"},{"X-CSRF":"stale"},{"Sec-Fetch-Site":"cross-site"}):
            self.assertEqual(self.c.post("/api/assistant",headers=h,json={"question":"hello"}).status_code,403)
        r=self.c.post("/api/import/event",json={"text":"x"*400001})
        self.assertEqual(r.status_code,413)
        self.c.cookies.clear()
        self.c.cookies.set("hackflow_session","fictional")
        self.assertEqual(self.c.get("/api/state").status_code,401)

    def test_scope_of_records_files_and_forms(self):
        other=TestClient(self.app,headers={"X-HackFlow":"1"})
        other.headers["X-CSRF"]=other.post("/api/auth/demo").json()["csrf"]
        doc=self.state["documents"][0]["id"]
        self.assertEqual(other.get(f"/api/documents/{doc}/file/1").status_code,404)
        self.assertEqual(other.post("/api/documents",data={"metadata":json.dumps({"id":doc,"name":"test"})}).status_code,404)
        self.assertEqual(other.post("/api/forms/prepare",json={"event":self.state["events"][0]["id"],"template":self.state["templates"][0]["id"]}).status_code,404)
        self.assertEqual(other.post("/api/forms/prepare",json={"event":[]}).status_code,404)
        self.assertEqual(other.post("/api/import/teams",json={"people":[None],"format":"hackflow-teams-1","consent":True}).status_code,400)

    def test_import_unstop_times_and_suggestions(self):
        result=event_import("Event: Harbour Code Sprint\nEligible participants: BTech\nParticipants per team: 2-4\n"
          "Files to submit: Slides; Demo\nRound 1 – Ideas\nStart Date: 06 Dec'26, 05:30 AM IST\nEnd Date: 10 Dec'26, 05:29 AM IST\n"
          "Round 2: 12 Dec 26, 05:30 AM IST to 17 Dec 26, 05:29 AM IST","Asia/Kolkata")
        self.assertEqual([d["due"] for d in result["deadlines"]],["2026-12-10T05:29+05:30","2026-12-17T05:29+05:30"])
        self.assertEqual(result["event"]["teamSize"],"2-4")
        self.assertEqual(result["event"]["eligibility"],"BTech")
        self.assertIn("similarity",result["evidence"]["requirements"]["method"])
        self.assertIn("Round 2",result["event"]["rounds"])

    def test_model_abstention_and_fallback(self):
        self.assertEqual(predict("form","Your academic discipline")[0],"profile.department")
        self.assertEqual(predict("form","Project nickname"),("",0))
        with patch.dict(os.environ,{"HACKFLOW_MATCHER":"rules"}):
            self.assertEqual(predict("form","Your academic discipline"),("",0))
            self.assertEqual(event_import("Event: Demo\nTeam size: 4","Asia/Kolkata")["event"]["teamSize"],"4")

    def test_grounding_and_practice_integrity(self):
        self.assertNotIn("Signal Systems Cup",[x["title"] for x in self.ask("Which hackathons are currently active?")])
        for q in ("Which submissions are pending?","Which internal forms are incomplete?","Which deadlines are approaching?",
                  "Which college approvals are pending?","Which certificates are missing?","Which team members belong to Orbit Buildathon?"):
            self.assertTrue(self.ask(q),q)
        payload={"event":self.state["events"][0]["id"],"template":self.state["templates"][0]["id"]}
        a=self.c.post("/api/forms/prepare",json=payload).json()
        self.assertGreater(a["answers"]["q6"]["similarity"],55)
        self.assertEqual(a["answers"]["q7"]["value"],"")
        self.assertEqual(self.c.post("/api/forms/"+a["id"]+"/verify",json={"rev":a["rev"]}).status_code,409)

    def test_redirect_scope_and_invalid_files(self):
        with self.assertRaises(HTTPException):
            fetch_public("https://example.test",forms_only=True)
        with patch("hackflow.importer.socket.getaddrinfo",return_value=[(None,None,None,None,("127.0.0.1",443))]):
            with self.assertRaises(HTTPException):
                fetch_public("https://example.test")
        for name,body in [("fake.pdf",b"%PDF-incomplete"),("large.txt",b"A"*(10*1024**2+1)),("renamed.png",b"not an image")]:
            with self.assertRaises(HTTPException):
                file_kind(name,body)

    def test_key_loss_and_v1_upgrade(self):
        with self.app.state.store.tx(True) as d:
            d.execute("DROP TABLE key_check")
            d.execute("PRAGMA user_version=1")
        upgraded=Store(self.path)
        with upgraded.tx() as d:
            self.assertEqual(d.execute("PRAGMA user_version").fetchone()[0],2)
        self.assertEqual(self.c.get("/api/state").json()["events"],self.state["events"])
        key=self.path/"vault.key"
        original=key.read_bytes()
        key.unlink()
        with self.assertRaisesRegex(RuntimeError,"missing"):
            Store(self.path)
        self.assertFalse(key.exists())
        with patch.dict(os.environ,{"HACKFLOW_KEY":Fernet.generate_key().decode()}):
            with self.assertRaisesRegex(RuntimeError,"mismatch"):
                Store(self.path)
        key.write_bytes(original)
        self.assertEqual(self.c.get("/api/state").status_code,200)

    def test_restore_invalid_key_rolls_back(self):
        c=TestClient(self.app,headers={"X-HackFlow":"1"})
        pw="sample-phrase-for-tests"
        c.headers["X-CSRF"]=c.post("/api/auth/signup",json={"name":"Fixture","email":"fixture@example.test","password":pw}).json()["csrf"]
        raw=self.c.post("/api/backup",json={"password":pw}).content
        cipher=backup_cipher(pw,raw[6:22])
        data=json.loads(cipher.decrypt(raw[22:]))
        data["records"]["events"][-1]["id"]="bad id"
        changed=raw[:22]+cipher.encrypt(pack(data))
        r=c.post("/api/restore",data={"password":pw},files={"file":("sample.hfb",changed)})
        self.assertEqual(r.status_code,400)
        self.assertEqual(c.get("/api/state").json()["people"],[])
        self.assertEqual(c.post("/api/restore",data={"password":pw},files={"file":("sample.hfb",raw)}).status_code,200)
        self.assertEqual(c.get("/api/state").json()["documents"][0]["version"],1)

    def test_rate_limiter(self):
        with self.app.state.store.tx() as db:
            for _ in range(40):
                result=self.c.post("/api/auth/signup",json={})
            self.assertEqual(result.status_code,429)
            self.assertEqual(result.headers["retry-after"],"300")

