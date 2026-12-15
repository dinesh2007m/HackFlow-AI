"""Optional Chromium end-to-end suite. Installs no extension and contacts no external service."""
import os
import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def test_browser(p):
    # Optional single-view Chromium endpoint for local headless test environments.
    endpoint=os.getenv("HACKFLOW_TEST_CDP","")
    if endpoint:
        if not endpoint.startswith("ws://127.0.0.1:"):
            raise ValueError("Use an isolated loopback browser only.")
        browser=p.chromium.connect_over_cdp(endpoint,no_defaults=True,timeout=10000)
        page=browser.contexts[0].pages[0]
        page.set_viewport_size({"width":1440,"height":945})
    else:
        browser=p.chromium.launch(executable_path=os.getenv("HACKFLOW_TEST_CHROMIUM") or None)
        page=browser.new_page(viewport={"width":1440,"height":945})
    page.set_default_timeout(10000)
    return browser,page


def main():
    from playwright.sync_api import sync_playwright
    import uvicorn
    with tempfile.TemporaryDirectory() as data:
        os.environ["HACKFLOW_DATA"]=data
        from hackflow.app import create_app
        server=uvicorn.Server(uvicorn.Config(create_app(data),log_level="warning",access_log=False))
        sock=socket.socket()
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
        thread=threading.Thread(target=lambda:server.run(sockets=[sock]),daemon=True)
        thread.start()
        for _ in range(100):
            if server.started:
                break
            time.sleep(.03)
        try:
            with sync_playwright() as p:
                chromium,page=test_browser(p)
                errors=[]
                page.on("pageerror",lambda error:errors.append(str(error)))
                page.on("requestfailed",lambda request:errors.append("Request failed: "+request.method+" "+request.url.split("?")[0]))
                page.on("response",lambda r:errors.append("HTTP "+str(r.status)) if r.status>=400 and not (r.status==401 and r.url.endswith("/api/state")) else None)
                page.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" and "401" not in msg.text else None)
                page.route("**/*",lambda route:route.continue_() if route.request.url.startswith(f"http://127.0.0.1:{port}/") else route.abort())
                page.goto(f"http://127.0.0.1:{port}/")
                button=lambda name:page.get_by_role("button",name=name,exact=True)
                dialog=page.locator("dialog[open]")
                button("Explore a demo workspace").click()
                page.get_by_role("heading",name="Workspace overview").wait_for()
                for view,heading in [("calendar","Calendar"),("tasks","Tasks & reminders"),("teams","Teams"),("docs","Document vault"),
                                     ("college","College approvals"),("achievements","Achievements"),("assistant","AI assistant"),("settings","Settings")]:
                    page.locator(f'.navlink[href="#{view}"]').click()
                    page.get_by_role("heading",name=heading,exact=True).first.wait_for()
                page.locator('.navlink[href="#events"]').click()
                button("Import event").click()
                dialog.get_by_label("Announcement or email text").fill("Event: Sample Blue Sprint\nOrganizer: Fictional Lab\nRegistration deadline: 15 December 2027 at 6 PM IST")
                button("Extract details").click()
                dialog.get_by_label("Event name",exact=True).wait_for()
                assert dialog.get_by_label("Event name",exact=True).input_value()=="Sample Blue Sprint"
                dialog.get_by_label("Team",exact=True).select_option(label="Team Meridian")
                button("Save hackathon").click()
                page.get_by_role("heading",name="Sample Blue Sprint",exact=True).wait_for()
                page.locator('.navlink[href="#forms"]').click()
                button("Prepare form").click()
                dialog.get_by_label("Hackathon",exact=True).select_option(label="Sample Blue Sprint")
                button("Match answers").click()
                dialog.get_by_label("Roll number",exact=True).wait_for()
                assert dialog.get_by_label("Roll number",exact=True).input_value()=="DEMO-104"
                button("Preview answers").click()
                button("Approve practice submission").click()
                button("Verify practice receipt").click()
                page.get_by_role("heading",name="Verified submission").wait_for()
                button("Close dialog").click()
                page.reload()
                page.get_by_text("Verified",exact=True).wait_for()
                page.locator('.navlink[href="#assistant"]').click()
                page.get_by_role("button",name="Which hackathons overlap?").click()
                page.get_by_text("Schedule conflicts in your workspace.",exact=True).wait_for()
                page.set_viewport_size({"width":390,"height":844})
                button("Open navigation").click()
                page.locator('.navlink[href="#dashboard"]').click()
                page.get_by_role("heading",name="Workspace overview").wait_for()
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                check_companion(chromium,page if os.getenv("HACKFLOW_TEST_CDP") else None)
                assert not errors,errors
                chromium.close()
                print("Passed desktop navigation, import, form review, practice receipt, reload, assistant, mobile layout and companion fixture.")
        finally:
            server.should_exit=True
            thread.join(5)
            sock.close()


def check_companion(browser,existing=None):
    # This context intercepts every URL. The Google-shaped fixture URL never leaves the test process.
    page=existing or browser.new_page()
    page.unroute_all()
    url="https://docs.google.com/forms/d/e/FictionalFixture/viewform"
    form='<div role="heading" aria-level="1">Practice</div><div role="listitem"><span role="heading">Roll number *</span><input required></div>'
    case={"html":form}
    page.route("**/*",lambda route:route.fulfill(content_type="text/html",body=case["html"]))
    page.goto(url)
    script=(ROOT/"extension"/"page.js").read_text()
    page.add_script_tag(content=script)
    assert page.evaluate("operateOnForm('inspect',{}).questions[0].required")
    packet={"form":url,"nonce":"fictional-test","answers":[{"label":"Roll number","type":"text","value":"SAMPLE-01"}]}
    result=page.evaluate("p=>operateOnForm('fill',p)",packet)
    assert result["filled"]==["Roll number"]
    assert page.locator("input").input_value()=="SAMPLE-01"
    assert "error" in page.evaluate("p=>operateOnForm('receipt',p)",packet)
    case["html"]="<p>Your response has been recorded.</p>"
    page.goto(url.replace("viewform","formResponse"))
    page.add_script_tag(content=script)
    assert page.evaluate("p=>operateOnForm('receipt',p).nonce",packet)=="fictional-test"
    if not existing:
        page.close()


if __name__=="__main__":
    main()
