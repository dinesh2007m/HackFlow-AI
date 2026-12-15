PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS accounts (
    id TEXT PRIMARY KEY, login TEXT NOT NULL UNIQUE, password TEXT NOT NULL,
    demo INTEGER NOT NULL DEFAULT 0, created TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
    digest TEXT PRIMARY KEY, owner TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    csrf TEXT NOT NULL, expires INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS session_expiry ON sessions(expires);
CREATE TABLE IF NOT EXISTS records (
    owner TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    kind TEXT NOT NULL, id TEXT NOT NULL, rev INTEGER NOT NULL, payload BLOB NOT NULL,
    PRIMARY KEY(owner, kind, id)
);
CREATE TABLE IF NOT EXISTS file_versions (
    owner TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
    document TEXT NOT NULL, version INTEGER NOT NULL, filename BLOB NOT NULL,
    media TEXT NOT NULL, bytes INTEGER NOT NULL, created TEXT NOT NULL, content BLOB NOT NULL,
    PRIMARY KEY(owner, document, version)
);
CREATE TABLE IF NOT EXISTS receipts (
    owner TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE, attempt TEXT NOT NULL,
    id TEXT NOT NULL, evidence BLOB NOT NULL, PRIMARY KEY(owner,attempt), UNIQUE(owner,id)
);
CREATE TABLE IF NOT EXISTS email_delivery (
    owner TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE, marker TEXT NOT NULL,
    delivered TEXT NOT NULL, PRIMARY KEY(owner,marker)
);
-- Version 2 key verification and version update run atomically in Store.
