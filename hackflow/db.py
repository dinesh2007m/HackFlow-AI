import base64
import hashlib
import hmac
import json
import os
import secrets
import re
from cryptography.fernet import InvalidToken
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from cryptography.fernet import Fernet
from fastapi import HTTPException

KINDS = ("profile", "settings", "people", "teams", "events", "tasks", "documents", "templates", "attempts", "messages", "activity")
DEFAULT_SETTINGS = {"timezone": "Asia/Kolkata", "offsets": [10080, 4320, 1440, 360, 60],
                    "theme": "light", "emailReminders": False, "filePattern": "{event}-{type}-v{version}",
                    "adminFields": [], "mappings": {}}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def identifier():
    return secrets.token_hex(12)


def fail(message, status=400):
    raise HTTPException(status, message)


def pack(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


def hash_password(raw, salt=None):
    salt = salt or secrets.token_bytes(16)
    derived = hashlib.scrypt(raw.encode(), salt=salt, n=32768, r=8, p=1, maxmem=64*1024**2)
    return salt.hex() + "." + derived.hex()


def password_ok(raw, stored):
    if not stored or "." not in stored:
        return False
    return hmac.compare_digest(hash_password(raw, bytes.fromhex(stored.split(".")[0])), stored)


class Store:
    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        self.folder.mkdir(parents=True, exist_ok=True, mode=0o700)
        env_key = os.getenv("HACKFLOW_KEY")
        key_path = self.folder / "vault.key"
        self.path = self.folder / "workspace.sqlite3"
        if not env_key and not key_path.exists():
            if self.path.exists() and self.path.stat().st_size:
                raise RuntimeError("Vault key missing. Restore the matching key before starting.")
            # Publish a fully written key atomically before other processes can read it.
            temp = self.folder / ("key-" + identifier())
            fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as handle:
                handle.write(Fernet.generate_key())
                handle.flush()
                os.fsync(handle.fileno())
            try:
                os.link(temp, key_path)
            except FileExistsError:
                pass
            finally:
                temp.unlink()
        self.cipher = Fernet(env_key.encode() if env_key else key_path.read_bytes())
        schema = Path(__file__).with_name("schema.sql").read_text()
        with self.tx() as db:
            db.execute("PRAGMA journal_mode=WAL")
            if db.execute("PRAGMA user_version").fetchone()[0] > 2:
                raise RuntimeError("Newer data format detected. Use a compatible release.")
            db.executescript(schema)
        with self.tx(True) as db:
            # v1 -> v2 only adds a key check. Existing ciphertext is untouched.
            db.execute("CREATE TABLE IF NOT EXISTS key_check (id INTEGER PRIMARY KEY CHECK(id=1), token BLOB NOT NULL)")
            check = db.execute("SELECT token FROM key_check WHERE id=1").fetchone()
            try:
                if check:
                    if self.cipher.decrypt(check[0]) != b"hackflow-v2":
                        raise InvalidToken
                else:
                    sample = db.execute("SELECT payload FROM records LIMIT 1").fetchone()
                    if sample:
                        self.cipher.decrypt(sample[0])
                    db.execute("INSERT INTO key_check VALUES(1,?)",(self.cipher.encrypt(b"hackflow-v2"),))
                db.execute("PRAGMA user_version=2")
            except InvalidToken:
                raise RuntimeError("Vault key mismatch. Restore the matching key before starting.") from None

    @contextmanager
    def tx(self, write=False):
        db = sqlite3.connect(self.path, timeout=12, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            if write:
                db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def encode(self, value):
        return self.cipher.encrypt(pack(value))

    def decode(self, value):
        return json.loads(self.cipher.decrypt(value))

    def find(self, db, user, kind, key, required=True):
        if not isinstance(key,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}",key):
            fail("This item is unavailable in your workspace.",404)
        row = db.execute("SELECT rev,payload FROM records WHERE owner=? AND kind=? AND id=?",
                         (user, kind, key)).fetchone()
        if row:
            return {**self.decode(row["payload"]), "id": key, "rev": row["rev"]}
        if required:
            fail("This item is unavailable in your workspace.", 404)

    def all(self, db, user, kind):
        rows = db.execute("SELECT id,rev,payload FROM records WHERE owner=? AND kind=? ORDER BY rowid", (user, kind))
        return [{**self.decode(row["payload"]), "id": row["id"], "rev": row["rev"]} for row in rows]

    def put(self, db, user, kind, data, key=None, expected=None):
        key = key or identifier()
        if not isinstance(key,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}",key):
            fail("Invalid record ID.")
        data = {k: v for k, v in data.items() if k not in ("id", "rev")}
        row = db.execute("SELECT rev FROM records WHERE owner=? AND kind=? AND id=?", (user, kind, key)).fetchone()
        rev = row[0] if row else 0
        if expected is not None and expected != rev:
            fail("This item changed in another tab. Refresh and review the latest version.", 409)
        db.execute("INSERT INTO records VALUES (?,?,?,?,?) ON CONFLICT(owner,kind,id) DO UPDATE SET rev=excluded.rev,payload=excluded.payload",
                   (user, kind, key, rev+1, self.encode(data)))
        return {**data, "id": key, "rev": rev+1}

    def remove(self, db, user, kind, key):
        db.execute("DELETE FROM records WHERE owner=? AND kind=? AND id=?", (user, kind, key))

    def state(self, db, user):
        result = {kind: self.all(db, user, kind) for kind in KINDS}
        result["profile"] = next(iter(result["profile"]), {})
        result["settings"] = {**DEFAULT_SETTINGS, **next(iter(result["settings"]), {})}
        return result

    def log(self, db, user, title, detail="", event=""):
        self.put(db, user, "activity", {"title": title, "detail": detail, "event": event, "at": now()})
        db.execute("""DELETE FROM records WHERE owner=? AND kind='activity' AND rowid NOT IN
            (SELECT rowid FROM records WHERE owner=? AND kind='activity' ORDER BY rowid DESC LIMIT 150)""", (user, user))


def backup_cipher(password, salt):
    key = hashlib.scrypt(password.encode(), salt=salt, n=32768, r=8, p=1, dklen=32, maxmem=64*1024**2)
    return Fernet(base64.urlsafe_b64encode(key))
