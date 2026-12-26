#!/bin/bash
# Creates email/data and email/.env. A folder owned by another user is reported, not fatal:
# manager.sh fix_permissions sets the owner (DEVELOP_UID:DEVELOP_GID from .env).
set -e
BASE="$(cd "$(dirname "$0")" && pwd)"

for d in "$BASE/data/etc" "$BASE/data/data"; do
  if ! mkdir -p "$d" 2>/dev/null; then
    echo "WARN: cannot create $d (owned by another user). Run: sudo chown -R <DEVELOP_UID>:<DEVELOP_GID> $BASE/data" >&2
  fi
done

if [ ! -f "$BASE/.env" ]; then
  cp "$BASE/.env.example" "$BASE/.env"
  echo "Created email/.env from .env.example. Fill STALWART_RECOVERY_ADMIN before starting; set DEVELOP_UID/DEVELOP_GID if your user differs (id -u, id -g)."
fi
