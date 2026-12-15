"""Local-only synthetic measurement. Never accepts an external target."""
import json, math, os, platform, socket, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from importlib.metadata import version
import httpx, uvicorn
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/"tests")]
from browser_smoke import test_browser
from hackflow import forms

notice="""Event: Harbour Code Sprint
Eligible participants: Undergraduates
Files to submit: Deck; Source
Round 1: 16 Dec 2027 at 6 PM IST"""
samples={}

def measure(name, fn, n=25, workers=1):
    fn()
    def call(_):
        start=time.perf_counter_ns()
        fn()
        return round((time.perf_counter_ns()-start)/1e6,3)
    if workers==1:
        values=[call(i) for i in range(n)]
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            values=list(pool.map(call,range(n)))
    ordered=sorted(values)
    samples[name]=dict(n=n,workers=workers,p50=ordered[math.ceil(n*.5)-1],
                       p95=ordered[math.ceil(n*.95)-1],raw_ms=values)
    print(name,n,workers,samples[name]['p50'],samples[name]['p95'],flush=True)

def main():
    with tempfile.TemporaryDirectory() as tmp, socket.socket() as sock:
        os.environ["HACKFLOW_DATA"]=tmp
        from hackflow.app import create_app
        app=create_app(tmp,["127.0.0.1"])
        store=app.state.store
        sock.bind(("127.0.0.1",0))
        base="http://127.0.0.1:"+str(sock.getsockname()[1])
        server=uvicorn.Server(uvicorn.Config(app,access_log=False,log_level="warning"))
        thread=threading.Thread(target=lambda: server.run(sockets=[sock]),daemon=True)
        thread.start()
        for _ in range(100):
            if server.started: break
            time.sleep(.03)
        try:
            with httpx.Client(base_url=base,headers={"X-HackFlow":"1"},trust_env=False) as c:
                c.headers["X-CSRF"]=c.post("/api/auth/demo").raise_for_status().json()["csrf"]
                def state():
                    return c.get("/api/state").raise_for_status().json()
                st=state()
                with store.tx() as db:
                    uid=db.execute("SELECT id FROM accounts").fetchone()[0]
                def read():
                    with store.tx() as db:
                        return store.find(db,uid,"events",st["events"][0]["id"])
                def write():
                    with store.tx(True) as db:
                        row=store.find(db,uid,"profile","main")
                        store.put(db,uid,"profile",row,"main",row["rev"])
                def match():
                    e=st["events"][0]
                    vals=forms.fields(st,e)
                    return [forms.match(q,vals,{},st,e) for q in st["templates"][0]["questions"]]
                def upload():
                    return c.post("/api/documents",data={"metadata":json.dumps({"name":"Demo","event":st["events"][0]["id"]})},
                        files={"file":("fiction.txt",b"a"*65536)}).raise_for_status().json()
                measure("Workspace API",state)
                measure("Workspace API concurrent",state,40,4)
                measure("Announcement API",lambda:c.post("/api/import/event",json={"text":notice}).raise_for_status())
                measure("Seven field matches",match,100)
                measure("SQLite event read",read,50)
                measure("SQLite profile commit",write,50)
                doc=upload()
                measure("Upload 64 KiB",upload,15)
                def download():
                    data=c.get("/api/documents/"+doc["id"]+"/file/1").raise_for_status().content
                    assert len(data)==65536
                measure("Download 64 KiB",download,15)
            with sync_playwright() as p:
                b,page=test_browser(p)
                ua=page.evaluate("navigator.userAgent")
                page.goto(base)
                page.get_by_role("button",name="Explore a demo workspace").click()
                title=page.get_by_role("heading",name="Workspace overview")
                title.wait_for()
                def dashboard():
                    page.reload(wait_until="domcontentloaded")
                    title.wait_for()
                    page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done(true))))")
                measure("Dashboard reload",dashboard,12)
                b.close()
        finally:
            server.should_exit=True
            thread.join(5)
    report={"environment":{"os":platform.system()+" "+platform.machine(),"python":platform.python_version(),
        "logical_cpu_visible":os.cpu_count(),"browser":ua,"packages":{p:version(p) for p in ("fastapi","cryptography","playwright","uvicorn","httpx")}},
        "demo_counts":{k:len(st[k]) for k in ("events","people","tasks","templates","documents")},"errors":0,"measurements":samples}
    Path(sys.argv[-1] if sys.argv[-1].endswith(".json") else "benchmark-local.json").write_text(json.dumps(report,indent=2)+"\n")

if __name__=="__main__":
    main()

