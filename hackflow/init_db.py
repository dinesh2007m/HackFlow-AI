"""Initialize the local schema and encryption key without starting the web service."""
import os
from dotenv import load_dotenv
from .db import Store

if __name__ == "__main__":
    load_dotenv()
    store = Store(os.getenv("HACKFLOW_DATA", "instance"))
    print("Initialized HackFlow database at", store.path)
