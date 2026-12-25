#!/bin/bash
set -e
BASE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$BASE/data/etc" "$BASE/data/data"
if [ ! -f "$BASE/.env" ]; then
  cp "$BASE/.env.example" "$BASE/.env"
  echo "Created email/.env from .env.example. Fill STALWART_RECOVERY_ADMIN and STALWART_DB_PASSWORD before starting."
fi
