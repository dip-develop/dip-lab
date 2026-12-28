# cloud

Seafile (file sync & share) with memcached.

| Container | Host ports | Internal port | Purpose |
|---|---|---|---|
| `cloud` | 8383, 8386 | 80, 8000 | Seafile web + fileserver |
| `memcached` | (none) | 11211 | Session/object cache for Seafile |

## Networks

- `internal` (for app traffic)
- `database` (for MySQL — Seafile stores `ccnet_db`, `seafile_db`,
  `seahub_db` in the shared MySQL)

## Configuration

- `.env` (template: `.env.example`) — `MYSQL_ROOT_PASSWORD`,
  `MYSQL_PASSWORD`, `REDIS_PASSWORD`, `SEAFILE_ADMIN_PASSWORD`
- These passwords must match the corresponding values in
  `../databases/.env` — Seafile re-uses the shared MySQL and Redis.
- The MySQL `cloud` user is created by `../databases/mysql-init.sql`.

## Data location

Production data lives on object storage at `/mnt/object-storage/data/cloud/`,
bind-mounted to `/shared` in `docker-compose.yml`. If the mount is missing,
compose refuses to start (`create_host_path: false`), so Seafile never writes
to the local disk by mistake.

Local fallback without object storage: replace the bind mount with
`./data/cloud:/shared` (commented out in `docker-compose.yml`).

The rclone FUSE mount must present its files as uid/gid 8000, because the
container runs as 8000 and `chown` on a FUSE mount does not reliably work.
Use `uid=8000,gid=8000` in the mount options. Before relying on it, check that
rename and fsync work on the mount, since Seafile depends on both. A test
library with an upload and a container restart is a good smoke test.

## First-start

- Seafile's setup (`setup-seafile-mysql.py`) runs **only** when the `seafile/`
  folder under the data root is empty. Later changes to `SEAFILE_USE_S3`,
  `REDIS_HOST`, etc. in `.env` are NOT applied — runtime config lives in
  `seafile/conf/` under the data root.
- Set `SEAFILE_ADMIN_PASSWORD` in `.env` (used during the first-run
  setup). After first start, change the password through the Seafile
  web UI.

## Migrating an existing local installation

Data created on local disk (`cloud/data/cloud/`) does not move by itself.
Copy it to object storage before the first start there:

1. `(cd cloud && docker compose down)`
2. `sudo rsync -a cloud/data/cloud/ /mnt/object-storage/data/cloud/`
3. `./manager.sh perm`
4. `./manager.sh start cloud`

Do not start against an empty `/mnt/object-storage/data/cloud/`: Seafile would
run its first-start setup while MySQL still holds the old library metadata.

## UID / data ownership

The `seafile-mc` image runs as **uid 8000** (NON_ROOT). The data root
(`cloud/data/cloud/` or `/mnt/object-storage/data/cloud/`) must be owned by
8000:8000. On object storage the mount options set this (see above).

```bash
sudo chown -R 8000:8000 cloud/data/cloud
```

`manager.sh perm` runs this on every invocation. If the data root is ever
owned by another UID, Seafile reports "Commit ... is missing" errors on every
library.

## Native S3 backend (not used)

`SEAFILE_USE_S3` is left empty. It is read only at first start, so turning it
on later means editing the runtime config under `seafile/conf/` by hand or
re-initializing.

## Resource caps

- Seafile: `cpus: '1'`, `memory: 1G`
- memcached: `cpus: '0.25'`, `memory: 128M`
