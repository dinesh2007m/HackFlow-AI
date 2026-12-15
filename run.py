import os
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path
from dotenv import load_dotenv
import uvicorn

if __name__ == "__main__":
    load_dotenv(Path(__file__).with_name(".env"))
    host=os.getenv("HACKFLOW_HOST","0.0.0.0" if os.getenv("PORT") else "127.0.0.1")
    port=int(os.getenv("PORT") or os.getenv("HACKFLOW_PORT","8000"))
    if "--open" in sys.argv:
        def open_when_ready():
            url=f"http://127.0.0.1:{port}/"
            for _ in range(80):
                try:
                    with urllib.request.urlopen(url,timeout=.5) as response:
                        if response.status==200 and b"HackFlow AI" in response.read(2048):
                            webbrowser.open(url)
                            return
                except OSError:
                    pass
                time.sleep(.15)
        threading.Thread(target=open_when_ready,daemon=True).start()
    uvicorn.run("hackflow.app:app", host=host,port=port,access_log=False)
