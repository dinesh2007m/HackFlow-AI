#!/bin/sh
set -eu
umask 077
# The platform mounts the volume after build. Only the mount directory needs initial ownership.
test "$HACKFLOW_DATA" = /data
mkdir -p /data
chown hackflow:hackflow /data
chmod 700 /data
for file in /data/workspace.sqlite3* /data/vault.key; do
  if [ -f "$file" ] && [ ! -L "$file" ]; then
    chown hackflow:hackflow "$file"
    chmod 600 "$file"
  fi
done
exec gosu hackflow python -m uvicorn hackflow.app:app --host 0.0.0.0 --port "${PORT:-8000}" --workers 1 --no-access-log --no-proxy-headers
