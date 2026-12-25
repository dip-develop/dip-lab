#!/bin/bash
# Create (or update) the Postgres role and database used by Stalwart (email).
# Idempotent: safe to run again. Reads databases/.env; does not touch other databases.
#
# Uses \gexec instead of a DO block, because CREATE DATABASE cannot run inside a
# function or a multi-command string.
set -euo pipefail

BASE="$(cd "$(dirname "$0")" && pwd)"
set -a; . "$BASE/.env"; set +a

: "${STALWART_DB_NAME:?set STALWART_DB_NAME in databases/.env}"
: "${STALWART_DB_USER:?set STALWART_DB_USER in databases/.env}"
: "${STALWART_DB_PASSWORD:?set STALWART_DB_PASSWORD in databases/.env}"

# Passwords are passed to psql as variables, never written into a file.
docker exec -i postgres psql -U "$POSTGRES_USER" -d postgres -v ON_ERROR_STOP=1 \
  -v u="$STALWART_DB_USER" -v p="$STALWART_DB_PASSWORD" -v d="$STALWART_DB_NAME" <<'SQL'
SELECT format('CREATE ROLE %I LOGIN', :'u')
  WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'u') \gexec
SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L', :'u', :'p') \gexec
SELECT format('CREATE DATABASE %I OWNER %I', :'d', :'u')
  WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'d') \gexec
-- Nobody else may connect to the Stalwart database.
SELECT format('REVOKE CONNECT ON DATABASE %I FROM PUBLIC', :'d') \gexec
SQL

echo "role '$STALWART_DB_USER' and database '$STALWART_DB_NAME' are ready"
