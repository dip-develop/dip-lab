# email (Stalwart)

Mail server for `MAIL_DOMAIN`. Data is kept in the shared Postgres (`postgres` service, `database` network). Message files are kept on disk in `./data/data`. Config and the TLS state are in `./data/etc`.

## Ports

| Port | Use | Published |
|---|---|---|
| 25/tcp | incoming mail from other servers | yes, `BIND_IP` |
| 465/tcp | SMTP submission for clients (SMTPS) | yes, `BIND_IP` |
| 993/tcp | IMAP (IMAPS) | yes, `BIND_IP` |
| 995/tcp | POP3S, only if you use POP3 | yes, `BIND_IP` |
| 4190/tcp | ManageSieve, only if clients edit filter rules | yes, `BIND_IP` |
| 443 | WebUI through Traefik (`DOMAIN`) | through `proxy` |
| `EMAIL_SETUP_PORT` | setup wizard and recovery | `127.0.0.1` only, use an SSH tunnel |

Open 25, 465, 993 in the firewall. Do not open `EMAIL_SETUP_PORT`. Port 587 is not published; add `587:587` to compose only if clients need it.

## Which settings are read from `.env`

Stalwart reads only a few environment variables at start (the docs, "Environment variables"). Everything else is set in the WebUI and stored in the data store. From `.env` the container reads:

| Variable | Used for |
|---|---|
| `EMAIL_IMAGE_TAG` | compose: image tag (`latest` or `v1`) |
| `DEVELOP_UID`, `DEVELOP_GID` | compose: container user, owner of `./data` |
| `TZ` | timezone |
| `STALWART_PUBLIC_URL` | public base URL in discovery documents |
| `STALWART_HOSTNAME` | node name, proposed as server hostname by the wizard |
| `STALWART_RECOVERY_ADMIN` | temporary admin, **remove after setup** |
| `BIND_IP`, `EMAIL_SETUP_PORT`, `DOMAIN` | compose: port bindings and Traefik host |

Database credentials are **not** environment variables. They are entered in the WebUI (see step 5). The password is kept in `databases/.env` (`STALWART_DB_PASSWORD`), which `create-stalwart-db.sh` uses.

## Steps

1. `./setup.sh` creates `.env` and the data folders. Fill in `STALWART_RECOVERY_ADMIN` (`openssl rand -base64 32`), and set `DEVELOP_UID` and `DEVELOP_GID` to the host user (`id -u`, `id -g`).
2. In `databases/`, put `STALWART_DB_NAME`, `STALWART_DB_USER` and `STALWART_DB_PASSWORD` into `.env`, then run `./create-stalwart-db.sh`. It creates the role and database `stalwart` and is safe to run again. `manager.sh` runs it on `start` and `update-all` when the password is set.
3. `docker compose up -d` in `email/` (or `./manager.sh start email`).
4. Open the wizard. It listens on the address in `docker-compose.yml` (`10.0.0.1:EMAIL_SETUP_PORT` over WireGuard): `http://10.0.0.1:13672/admin/`. Log in as `admin` with the password from `STALWART_RECOVERY_ADMIN`.
5. In the WebUI, set:
   - **Settings › Storage › Data Store**: PostgreSQL, host `postgres`, port `5432`, database `stalwart`, user `stalwart`, password = `STALWART_DB_PASSWORD`, TLS off. Save, then restart `email`.
   - **Settings › Storage › Blob Store**: FileSystem, path `/var/lib/stalwart/blobs` (the object storage mount, see *Blobs* below). Do not leave it on Default: message contents would go into Postgres.
   - **Settings › Server › Network**: hostname `mail.dm-home.de`.
   - Create a normal admin account and sign in with it. Then remove the `STALWART_RECOVERY_ADMIN` line from `.env` and run `docker compose up -d` (a restart does not pick up env changes).
6. Add the domain `MAIL_DOMAIN` and the mailboxes in the WebUI.

Image: `EMAIL_IMAGE_TAG=latest` pulls the newest release on every `docker compose up` and `manager.sh update-all`. A new major version can change the data format or the config, so read the release notes before an update and pin `v1` in `.env` if you need to stay on 1.x.

A change of Data Store does not move data. Set it before the first real mail arrives.

## Blobs (attachments and File Storage) on object storage

Messages with attachments and the files of Sharing › File Storage are stored as blobs. The metadata stays in Postgres. The blobs go to `/mnt/object-storage/data/email/blobs` on the host, mounted into the container at `/var/lib/stalwart/blobs`, the same way gallery uses it.

- `setup.sh` creates the folder and the marker `.stalwart` there. Check: `ls -la /mnt/object-storage/data/email/blobs`.
- The container does not start if the mount is missing (`create_host_path: false`). Fix the mount, then `docker compose up -d`.
- The folder must be writable for `DEVELOP_UID:DEVELOP_GID`. Set the mount options so that the uid/gid match (for s3fs or rclone: `uid=`, `gid=`).
- In the WebUI, Blob Store is FileSystem with path `/var/lib/stalwart/blobs`. Cache swapping cannot use the blob store, so set it to LocalFile with a folder on the local disk (`/var/lib/stalwart/cache`).
- The backup in `manager.sh` covers `email/data` and the Postgres dump. The blobs in object storage are not in it: back them up with the object storage itself, as for gallery.

If the object storage is S3-compatible and you have keys, the S3 variant of the Blob Store works without a mount. Use it instead of the mount if the mount is unreliable.

## DNS for `MAIL_DOMAIN`

**Create these records before the first start.** Traefik requests the certificate for `DOMAIN` from Let's Encrypt, and that request fails (`NXDOMAIN`) until the `A` record exists. Without the certificate and the record, `https://mail.dm-home.de` does not work.

- `A` for `DOMAIN` → the VPS address.
- `MX` for `MAIL_DOMAIN` → `DOMAIN` (priority 10).
- `PTR` (reverse DNS) for the VPS address → `DOMAIN`. Set it at the VPS provider.
- `TXT` SPF: `v=spf1 mx -all`.
- `TXT` DKIM: created by Stalwart for the domain; copy the record from the WebUI.
- `TXT` DMARC on `_dmarc.<MAIL_DOMAIN>`: `v=DMARC1; p=none; rua=mailto:postmaster@<MAIL_DOMAIN>`.

## Open points

- **TLS for the mail ports.** Ports 465 and 993 need a valid certificate for `DOMAIN`. Stalwart can get one itself through ACME with DNS-01, which needs an API token for the DNS provider. Without it, clients will show a certificate warning. Which DNS provider hosts `dm-home.de`?
- Outgoing port 25 is often blocked by VPS providers. Check it before relying on direct delivery.
- DNSSEC: the resolver must validate DNSSEC and be reachable over TCP, or DANE stays off.
