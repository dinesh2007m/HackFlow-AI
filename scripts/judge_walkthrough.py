"""Record fictional key frames for the narrated walkthrough. All HTTP traffic is intercepted or loopback."""
import os,sys,time,tempfile,socket,threading,json
from pathlib import Path
import uvicorn
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"tests")]
from browser_smoke import test_browser

FIXTURE="https://docs.google.com/forms/d/e/FictionalFixture/viewform"
TITLE="Harbour Code Sprint"

def tour(p,base):
    browser,page=test_browser(p)
    page.set_viewport_size({"width":1344,"height":638})
    out=Path(os.environ.get("HACKFLOW_FRAMES","test-results/frames"))
    out.mkdir(parents=True,exist_ok=True)
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("response",lambda r: errors.append(str(r.status)) if r.status>=400 and not (r.status==401 and r.url.endswith("/api/state")) else None)
    page.on("requestfailed",lambda r:errors.append(r.method+" failed"))
    def route(req):
        url=req.request.url
        if url.startswith(base+"/"): req.continue_()
        elif url==FIXTURE: req.fulfill(content_type="text/html; charset=utf-8",body=(ROOT/"tests/fixture.html").read_text())
        else: req.abort()
    page.route("**/*",route)
    def capture(name):
        page.wait_for_timeout(420)
        page.mouse.move(5,5)
        page.screenshot(path=out/(name+".png"))
        print(name,flush=True)
    def goto(name):
        page.locator('.navlink[href="#'+name+'"]').click()
        page.wait_for_timeout(240)
    def button(name):
        page.get_by_role("button",name=name,exact=True).first.click()
    dialog=page.locator("dialog[open]")
    def field(name):
        return dialog.get_by_label(name,exact=True)
    def bottom():
        dialog.locator(".modalbody").evaluate("e => e.scrollTop=e.scrollHeight")
    def top():
        dialog.locator(".modalbody").evaluate("e => e.scrollTop=0")
    def app():
        page.goto(base+"/")
        page.get_by_role("heading",name="Workspace overview").wait_for()
    def mock():
        page.goto(FIXTURE)
        page.add_script_tag(content=(ROOT/"extension/page.js").read_text())
    def select():
        button("Prepare form")
        field("Hackathon").select_option(label=TITLE)
    try:
        page.goto(base+"/")
        page.get_by_role("button",name="Explore a demo workspace").wait_for()
        capture("01-start")
        button("Explore a demo workspace")
        page.get_by_role("heading",name="Workspace overview").wait_for()
        capture("02-dashboard")
        goto("teams")
        capture("03-team")
        goto("events")
        button("Import event")
        button("Use fictional announcement")
        assert TITLE in field("Announcement or email text").input_value()
        capture("04-announcement")
        button("Extract details")
        assert field("Event name").input_value()==TITLE
        assert dialog.locator(".deadline-fields").count()==3
        capture("05-extraction")
        field("Team").select_option(label="Team Meridian")
        field("Team").evaluate("el=>el.scrollIntoView({block:'center'})")
        capture("06-select")
        bottom()
        capture("07-deadlines")
        button("Save hackathon")
        page.get_by_role("heading",name=TITLE,exact=True).wait_for()
        capture("08-event")
        button("Project & tasks")
        capture("09-project")
        button("College")
        button("Edit requirements")
        for key,value in [("Internal registration form","Pending"),("BIP logger","Requested"),("On-Duty application","Pending"),("Faculty permission","Requested")]:
            field(key+" status").select_option(label=value)
        capture("10-approval")
        button("Save requirements")
        dialog.wait_for(state="hidden")
        capture("11-college")
        goto("forms")
        capture("12-forms")
        mock()
        section=page.evaluate("operateOnForm('inspect',{})")
        assert len(section["questions"])==6
        capture("13-blank")
        app()
        goto("forms")
        button("Add template")
        dialog.get_by_text("Paste a visible section from the companion",exact=True).click()
        field("Copied questions").fill(json.dumps(section))
        button("Add captured questions")
        top()
        capture("14-template")
        assert field("Template name").input_value()=="Campus registration"
        button("Save template")
        dialog.wait_for(state="hidden")
        page.get_by_text("Campus registration",exact=True).first.wait_for()
        select()
        field("College form").select_option(label="Campus registration")
        capture("15-link")
        button("Match answers")
        assert field("Full name").input_value()=="Mira Vale"
        assert field("Member 1 college email").input_value()=="ivo@example.test"
        capture("16-matches")
        bottom()
        assert not field("Project nickname").input_value()
        capture("17-missing")
        field("Project nickname").fill("Tidepool")
        button("Preview answers")
        page.get_by_role("heading",name="Review before approval").wait_for()
        capture("18-approve")
        with page.expect_response(lambda r:r.url.endswith("/packet")) as response:
            button("Approve Google Forms handoff")
        approved=response.value.json()["packet"]
        page.get_by_role("heading",name="Finish on Google Forms").wait_for()
        capture("19-wait")
        mock()
        filled=page.evaluate("packet=>operateOnForm('fill',packet)",approved)
        assert len(filled["filled"])==6 and not filled["manual"],filled
        assert "error" in page.evaluate("packet=>operateOnForm('receipt',packet)",approved)
        capture("20-filled")
        app()
        goto("forms")
        select()
        field("College form").select_option(label="College event registration")
        button("Match answers")
        field("Project nickname").fill("Tidepool")
        button("Preview answers")
        page.get_by_role("heading",name="Review before approval").wait_for()
        capture("21-practice")
        button("Approve practice submission")
        page.get_by_role("button",name="Verify practice receipt").wait_for()
        capture("22-receipt")
        button("Verify practice receipt")
        page.get_by_role("heading",name="Verified submission").wait_for()
        button("Close dialog")
        page.reload()
        page.get_by_text("Verified",exact=True).wait_for()
        page.get_by_text("Awaiting confirmation",exact=True).wait_for()
        capture("23-evidence")
        goto("tasks")
        capture("24-tasks")
        button("Notifications")
        capture("25-alerts")
        button("Close dialog")
        goto("college")
        button("Draft a message")
        field("Hackathon").select_option(label=TITLE)
        field("Request").select_option(label="On-Duty permission")
        button("Prepare draft")
        page.get_by_role("heading",name="Review message draft").wait_for()
        capture("26-letter")
        button("Close dialog")
        goto("docs")
        button("Add document")
        field("Hackathon").select_option(label=TITLE)
        field("Document title").fill("Harbour registration proof")
        dialog.locator("input[type=file]").set_input_files({"name":"receipt.txt","mimeType":"text/plain","buffer":b"Demo registration proof\nHarbour Code Sprint\nTeam Meridian\nFictional evidence for an offline demonstration."})
        capture("27-upload")
        button("Add to vault")
        page.get_by_text("Harbour registration proof",exact=True).first.click()
        dialog.wait_for()
        capture("28-preview")
        button("Close dialog")
        goto("assistant")
        button("Which submissions are pending?")
        page.get_by_text("Open submission tasks, including undated deliverables.",exact=True).wait_for()
        capture("29-todo")
        page.get_by_label("Ask a workspace question").fill("Which team members belong to Harbour Code Sprint?")
        button("Ask")
        page.get_by_text("Team for Harbour Code Sprint.",exact=True).wait_for()
        capture("30-grounded")
        goto("settings")
        capture("31-privacy")
        button("Download backup")
        capture("32-backup")
        button("Close dialog")
        goto("achievements")
        capture("33-portfolio")
        goto("dashboard")
        page.reload()
        page.get_by_role("heading",name="Workspace overview").wait_for()
        capture("34-final")
        assert not errors,errors
        print("PASS: all stages, no unhandled page errors or unexpected HTTP failures.")
    except Exception:
        page.screenshot(path=out/"debug.png")
        print("page errors",errors)
        raise
    finally:
        browser.close()

if __name__=="__main__":
    with tempfile.TemporaryDirectory() as folder,socket.socket() as sock:
        os.environ["HACKFLOW_DATA"]=folder
        from hackflow.app import create_app
        sock.bind(("127.0.0.1",0))
        server=uvicorn.Server(uvicorn.Config(create_app(folder),access_log=False,log_level="warning"))
        thread=threading.Thread(target=lambda:server.run(sockets=[sock]),daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:break
                time.sleep(.04)
            with sync_playwright() as pw:
                tour(pw,"http://127.0.0.1:"+str(sock.getsockname()[1]))
        finally:
            server.should_exit=True
            thread.join(5)

