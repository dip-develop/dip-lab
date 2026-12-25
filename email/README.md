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

## Steps

1. `./setup.sh` creates `.env` and the data folders. Fill the empty values in `.env`:
   - `STALWART_RECOVERY_ADMIN=admin:<password>` (`openssl rand -base64 32`)
   - `STALWART_DB_PASSWORD` (the same value as in `databases/.env`)
2. In `databases/`, run `./create-stalwart-db.sh`. It creates the role `stalwart` and the database `stalwart`. It is safe to run again.
3. `docker compose up -d` in `email/`.
4. Open the wizard through an SSH tunnel:
   `ssh -L 13672:127.0.0.1:13672 user@<vps>`, then `http://localhost:13672/admin/`. Log in as `admin` with the password from `STALWART_RECOVERY_ADMIN`.
5. In the WebUI:
   - **Settings › Storage › Data Store**: type PostgreSQL, host `postgres`, port `5432`, database `stalwart`, user `stalwart`, password `STALWART_DB_PASSWORD`. Save and restart `email`.
   - **Settings › Storage › Blob Store**: set to File, path inside the container `/var/lib/stalwart`. Do not leave it on Default: then message contents go into Postgres too.
   - **Settings › Server › Network**: hostname `DOMAIN`.
   - Create the admin account for daily use and change the password. Do not keep the recovery admin for daily use.
6. Add the domain `MAIL_DOMAIN` and its mailboxes in the WebUI.

A change of Data Store does not move data. Set it before the first real mail arrives.

## DNS for `MAIL_DOMAIN`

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
