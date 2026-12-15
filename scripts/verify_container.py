"""Verify only the ephemeral, loopback Docker container created by the CI workflow."""
import json
import secrets
import subprocess
import time
import httpx

def ready(client):
    for _ in range(60):
        try:
            r=client.get("/healthz",timeout=2)
            if r.status_code==200 and r.json()=={"status":"ok"}:
                return
        except (httpx.HTTPError,ValueError):
            pass
        time.sleep(.5)
    raise RuntimeError("Container did not reach HTTP readiness within the retry window.")

def main():
    with httpx.Client(base_url="http://127.0.0.1:8111",trust_env=False,headers={"X-HackFlow":"1"}) as c:
        ready(c)
        assert "HackFlow" in c.get("/").raise_for_status().text
        assert c.get("/static/app.js").raise_for_status().content
        credentials={"email":secrets.token_hex(10)+"@example.test","password":secrets.token_urlsafe(23)}
        r=c.post("/api/auth/signup",json={**credentials,"name":"Fictional judge"}).raise_for_status()
        c.headers["X-CSRF"]=r.json()["csrf"]
        event=c.post("/api/records/events",json={"name":"Volume fixture"}).raise_for_status().json()
        contents=b"Fictional persistent document"
        doc=c.post("/api/documents",data={"metadata":json.dumps({"name":"Sample","event":event["id"]})},
                   files={"file":("proof.txt",contents)}).raise_for_status().json()
        print("PASS health, assets, registration, event and file writes",flush=True)
        # No configurable command or target. The runner owns this transient container.
        subprocess.run(["docker","restart","workspace"],check=True,timeout=60)
        ready(c)
        state=c.get("/api/state").raise_for_status().json()
        assert state["events"][0]["name"]=="Volume fixture"
        assert c.get("/api/documents/"+doc["id"]+"/file/1").raise_for_status().content==contents
        c.post("/api/auth/logout").raise_for_status()
        assert c.get("/api/state").status_code==401
        c.post("/api/auth/login",json=credentials).raise_for_status()
        assert c.get("/api/state").raise_for_status().json()["documents"][0]["id"]==doc["id"]
        print("PASS restart, cookie, decryption, byte equality, logout and fresh login")

if __name__=="__main__":
    main()
