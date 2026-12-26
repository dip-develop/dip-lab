#!/bin/bash
# Creates email/data and email/.env, and the blob folder on the object storage mount.
# A folder owned by another user is reported, not fatal: manager.sh fix_permissions sets the
# owner (DEVELOP_UID:DEVELOP_GID from .env).
set -e
BASE="$(cd "$(dirname "$0")" && pwd)"

for d in "$BASE/data/etc" "$BASE/data/data"; do
  if ! mkdir -p "$d" 2>/dev/null; then
    echo "WARN: cannot create $d (owned by another user). Run: sudo chown -R <DEVELOP_UID>:<DEVELOP_GID> $BASE/data" >&2
  fi
done

# Blobs go to the object storage mount (see docker-compose.yml). Same pattern as gallery:
# a marker file shows that the mount is really there.
OBJ=/mnt/object-storage/data
if [ -d "$OBJ" ]; then
  if timeout 3 mkdir -p "$OBJ/email/blobs" 2>/dev/null && timeout 3 touch "$OBJ/email/blobs/.stalwart" 2>/dev/null; then
    echo "blobs: $OBJ/email/blobs ready"
  else
    echo "WARN: cannot write $OBJ/email/blobs. Check the object storage mount and its uid/gid options." >&2
  fi
else
  echo "WARN: object storage not mounted at $OBJ. email will not start until it is (create_host_path: false)." >&2
fi

if [ ! -f "$BASE/.env" ]; then
  cp "$BASE/.env.example" "$BASE/.env"
  echo "Created email/.env from .env.example. Fill STALWART_RECOVERY_ADMIN before starting; set DEVELOP_UID/DEVELOP_GID if your user differs (id -u, id -g)."
fi
