"""Run separately for email delivery while the browser is closed."""
import hashlib
import os
import smtplib
import ssl
import time
from email.message import EmailMessage
from pathlib import Path

from dotenv import load_dotenv

from .db import Store, now
from .domain import alerts


def run_once(store,send):
    with store.tx() as db:
        users=[r[0] for r in db.execute("SELECT id FROM accounts WHERE demo=0")]
    for user in users:
        with store.tx(write=True) as db:
            state=store.state(db,user)
            if not state["settings"].get("emailReminders"):
                continue
            # Use the account's selected login address. The service is a trusted local installation.
            recipient=db.execute("SELECT login FROM accounts WHERE id=?",(user,)).fetchone()[0]
            for a in alerts(state):
                marker=hashlib.sha256((a["task"]+a["at"]).encode()).hexdigest()
                if db.execute("SELECT 1 FROM email_delivery WHERE owner=? AND marker=?",(user,marker)).fetchone():
                    continue
                msg=EmailMessage()
                msg["From"]=os.getenv("HACKFLOW_SMTP_FROM","hackflow@localhost")
                msg["To"]=recipient
                msg["Subject"]="HackFlow reminder: "+a["title"].replace("\r"," ").replace("\n"," ")[:110]
                msg["Message-ID"]="<"+marker+"@hackflow.local>"
                msg.set_content(a["title"]+"\nDue: "+a["due"]+"\nOpen your HackFlow workspace to dismiss or reschedule.")
                send(msg)
                db.execute("INSERT INTO email_delivery VALUES (?,?,?)",(user,marker,now()))


def main():
    load_dotenv()
    host=os.getenv("HACKFLOW_SMTP_HOST")
    if not host:
        raise SystemExit("Set HACKFLOW_SMTP_HOST and HACKFLOW_SMTP_FROM in .env first.")
    s=Store(os.getenv("HACKFLOW_DATA","instance"))
    def send(msg):
        with smtplib.SMTP_SSL(host,int(os.getenv("HACKFLOW_SMTP_PORT","465")),timeout=10,context=ssl.create_default_context()) as client:
            if os.getenv("HACKFLOW_SMTP_USER"):
                client.login(os.environ["HACKFLOW_SMTP_USER"],os.environ["HACKFLOW_SMTP_PASSWORD"])
            client.send_message(msg)
    while True:
        try:
            run_once(s,send)
        except (OSError,smtplib.SMTPException):
            print("Email service unavailable. Pending reminders will be retried.",flush=True)
        time.sleep(60)


if __name__=="__main__":
    main()
