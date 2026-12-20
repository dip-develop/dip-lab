# dev-agent

Developer workstation container for DIP-Lab. Bundles the opencode
CLI (with multi-agent config), Flutter SDK, Dart, and the standard
PostgreSQL / MySQL / Redis CLI tools.
Runs `opencode serve` as its main process on port **4096** (default
bound to `127.0.0.1`).

The container ships with the `default` profile and starts alongside
the other lab services. If you switched to a smaller profile (e.g.
`core` or `no-ai`), start it explicitly:

```bash
cp dev-agent/.env.example dev-agent/.env
# edit dev-agent/.env: set DEVELOP_UID, DEVELOP_GID,
# OPENCODE_SERVER_PASSWORD, TEST_*_PASSWORD (from databases/.env)
./manager.sh start dev-agent
./manager.sh logs dev-agent --tail 50
```

The web UI is then at `http://127.0.0.1:4096` (change `OPENCODE_BIND_IP` in
`.env` if you need LAN access and trust the LAN).

## What's in the image

- Debian Bookworm slim base
- Non-root `develop` user, UID/GID passed in as build args (matches the
  host user that owns the bind-mounted directories)
- Flutter SDK (stable channel)
- Dart (bundled with Flutter)
- `opencode` CLI installed via the official installer (version
  pinning supported via the `OPENCODE_VERSION` build arg)
- Chromium + GTK for `flutter test` web integration tests
- `tmux`, `git`, `gh`, `openssh-client`, `clang`/`cmake`/`ninja-build`/`pkg-config`
  build toolchain for ad-hoc work
- DB clients: `psql`, `mysql`, `mariadb`, `redis-cli`
- `python3` + `python3-yaml`, so agents can parse YAML (compose files, CI
  workflows, agent frontmatter) from a throwaway `python3 -c` one-liner.
  Installing it in the image rather than at runtime matters: anything an
  agent `pip`/`apt` installs lives in the container's writable layer, which
  `./manager.sh update dev-agent` discards on recreate
- GTK 3.0 dev libraries and mesa-utils (eglinfo) for Linux desktop builds / flutter doctor
- Chromium wired up for flutter web via CHROME_EXECUTABLE=/usr/bin/chromium
- Global Dart CLIs: skills, serverpod (pinned via SERVERPOD_CLI_VERSION build arg, default 4.0.0), serverpod_mcp, jaspr — skills get <pkg> is run per-project at runtime; the stable 4.0.0 CLI generates code for Serverpod 4.0.0 packages
- Node.js 24.21.0 LTS (codename "Krypton") + npm 11.19.0, from the NodeSource apt repo (pinned via the `NODE_VERSION` build arg, default 24.21.0) — not Debian's, whose bookworm `nodejs` is 18.20.4, EOL since April 2025, and where npm is only a `Suggests` of that package, so a plain `apt-get install nodejs` yields no npm (Debian's separate npm package is 9.2.0~ds1-1)
- Tailwind CSS CLI, standalone binary at `/opt/tailwindcss/tailwindcss`
  (pinned via the `TAILWIND_VERSION` build arg, default 4.3.3, written
  without the leading `v`):
  `tailwindcss -i input.css -o output.css --watch`. The image does ship
  Node.js + npm, but the standalone binary stays the deliberate choice: it
  is one self-contained executable at a fixed path (no dependency on npm's
  global prefix), an npm operation inside a project cannot break or remove
  it, and it adds no second copy of Node. Baking it into the image (rather
  than installing it at runtime) is what makes it survive `./manager.sh
  update dev-agent`. The v4 CLI has no `--version` flag: the pinned version
  only shows as the `≈ tailwindcss vX.Y.Z` banner printed to stderr when a
  build runs.

## State & persistence

Nothing important lives in the container's writable layer: every path
the agents care about is mounted out, so `./manager.sh update
dev-agent` (a recreate) keeps your work and your state. There are two
kinds of mounts:

| Container path | Backed by | In `./manager.sh backup`? | Holds |
|---|---|---|---|
| `~/.config/opencode` | bind `./data/config` (gitignored) | yes | agent config — edit from the host, no rebuild |
| `~/projects` | bind `./data/projects` (gitignored) | yes | working repos |
| `~/.local/share/opencode` | volume `opencode-data` | no | opencode auth (`auth.json` from `/connect`) + session history |
| `~/.ssh` | volume `ssh` | no | SSH keys / `known_hosts` (`ssh-keygen` once inside) |
| `~/.pub-cache` | volume `pub-cache` | no | pub packages + global Dart CLIs |
| `~/.dartServer` | volume `dart-server` | no | Dart analysis-server cache |
| `~/.dart-tool` | volume `dart-tool` | no | Dart tooling cache |

- **Bind mounts** (`./data/…`) are ordinary gitignored host dirs, so
  they ride along in `./manager.sh backup`.
- **Named volumes** survive recreate and image updates but are **not**
  picked up by `./manager.sh backup` (which only tars `<svc>/data/`).
  That is fine — everything in them is re-creatable: re-auth, a fresh
  `ssh-keygen`, warm caches. The Dart caches (`dart-server`,
  `dart-tool`) specifically spare you a costly re-index after every
  update.

**Why `pub-cache` is a named volume, not a bind:** on first use Docker
seeds the volume from the image, so the global Dart CLIs baked at build
time are already there. A bind mount would shadow those binaries with an
empty host dir.

**Caveat:** once the `pub-cache` volume exists, its contents are *not*
refreshed by a later image update — you keep the old global CLI versions.
To force a reseed, drop the volume (confirm the exact name with
`docker volume ls`):

```bash
docker volume rm dev-agent_pub-cache && ./manager.sh update dev-agent
```

The same trick resets any other state volume when you want a clean slate.

**Not persisted, by design:** packages installed with `sudo apt` at
runtime live only in the writable layer and vanish on recreate — add a
package to the Dockerfile if you need it permanently. The inverse case
holds too: tools baked into the image (`python3`, the Tailwind CSS CLI)
DO survive `./manager.sh update dev-agent` — only the installs an agent
makes at runtime live in the writable layer. Git identity is
baked into the image at build time from `GIT_AUTHOR_NAME` /
`GIT_AUTHOR_EMAIL` in `dev-agent/.env` (set as `user.name` /
`user.email` via `git config --global`), so `git config user.name` /
`user.email` return real values after a clean start; the
`GIT_AUTHOR_*` / `GIT_COMMITTER_*` runtime env vars still override the
author/committer on individual commits.

**GitHub auth:** prefer `GH_TOKEN` in `dev-agent/.env` (see
`.env.example`) — it is passed through the environment, so it survives
recreation. An interactive `gh auth login` works too, but its
`hosts.yml` is not persisted and is lost on the next recreate.

## Files in this directory

| File | Purpose |
|---|---|
| `Dockerfile` | Image build (see args above) |
| `docker-compose.yml` | Service definition, joins the `internal` network |
| `.env.example` | Template - copy to `.env` and fill in |
| `setup.sh` | Creates `data/config/agents/` and `data/host/` if missing |
| `host-config.py` | Runs at container start: merges the shared MCP definitions with the host overlay in `data/host/` into the config opencode and pi read |
| `host.example/` | Templates for the per-host overlay (PC: local LLM; VPS: none) and the compose override |
| `AGENTS.md` | Read by opencode and pi in every session: the git and work-tracking rules, and the cron rule. Role rules live in the agent prompts, procedures in skills. Inlined here because opencode V2 does not load the `instructions` config key. |
| `data/config/opencode.jsonc` | Global config: default agent, subagent depth, shared permission rules (incl. MCP off by default), MCP servers, LSP. Bind-mounted to `~/.config/opencode` (read-write) |
| `data/config/agents/` | Per-agent system prompts (bind-mounted read-write so you can edit from the host). Do **not** set `hidden: true` on a subagent - in V2 that removes it from the `subagent` tool catalog, so the orchestrator can no longer launch it |
| `data/config/commands` (symlink) | Custom slash commands, shared with pi through `data/shared/commands` (`/test`, `/review`, `/pr`, `/sync-repos`, `/triage-issues`, `/backmerge-check`) - markdown with frontmatter, bind-mounted to `~/.config/opencode/commands/` (editable without rebuild) |

## Slash commands

Six custom slash commands ship in `data/config/commands/` and are
available in both the TUI and the web UI:

- `/test` - run the project's test suite in an isolated `dev_test_`
  database (delegates to the `tester` subagent).
- `/review` - review the branch diff for correctness, style, and leaked
  secrets (delegates to the `reviewer` subagent, read-only).
- `/pr` - commit, push the current branch, and open a pull request
  following the repo's Git Flow rules.
- `/sync-repos` - switch every git repo under the sources folder to its
  `develop` branch and fast-forward it with `--ff-only`; skips repos
  without a `develop` branch and leaves dirty working trees untouched.
- `/triage-issues` - list the repo's open issues, verify which are
  actually fixed (the implementing PR must have merged), then close them
  one at a time with the operator's explicit confirmation.
- `/backmerge-check` - report `develop..origin/main` drift per repo and
  propose back-merge PRs; read-only, it never creates a branch or PR.

Each command is a markdown file whose frontmatter defines at least
`description`, with optional `agent`, `subagent`, and `model` fields
(format: see the opencode commands docs); the body
is the prompt template and `$ARGUMENTS` expands to whatever you type after
the command. Because the whole `data/config/` tree is bind-mounted to
`~/.config/opencode/`, these files can be edited from the host without a
rebuild - restart the container or reopen the project so opencode picks
up changes.

## What the agents can do

- Read your source tree at `/home/develop/projects` (a bind mount of
  `./data/projects` - point your repo there via `.env` or a compose
  override)
- Use the Dart language server and the `dart` MCP server for analysis,
  pub search, running tests
- Reach other DIP-Lab services by hostname (see `AGENTS.md` for the
  hostname table)
- Run `git` operations inside the working tree
- **Connect to the shared PostgreSQL, MySQL, and Redis instances, but
  only as the `TEST_*` users and only on `dev_test_*` databases.**
  See "Database isolation" below.
- Install packages/tools inside the container via passwordless
  `sudo` (e.g. `sudo apt-get install <pkg>`)

## Database isolation (read this before enabling DB access)

The container joins the shared `database` Docker network so its
agents can run integration tests against real PostgreSQL / MySQL /
Redis. Access is **scoped** so a misbehaving agent cannot damage
the production data of any other DIP-Lab service:

- The `databases` stack creates dedicated **test users**
  (`dev_test`) on first start, with grants limited to databases
  whose name starts with `dev_test_`. The test user has **no
  privileges on `app`, `gallery`, `automation`, `docs`, `cloud`,
  `ccnet_db`, `seafile_db`, `seahub_db`, or any other prod DB**.
- Redis uses a dedicated DB index (`TEST_REDIS_DB`, default `15`).
  Prod keys live in indices `0`-`14` and are unreachable from the
  test index.
- The container has a `db-safe` wrapper installed at
  `/home/develop/.local/bin`, symlinked over `psql` / `mysql` /
  `mariadb` / `redis-cli`. It refuses (with a clear error and
  non-zero exit) to connect to a non-`dev_test_` database or a
  non-`TEST_REDIS_DB` Redis index. The wrapper can be disabled
  per-command with `DBSAFE=0 <cmd>` or globally with
  `DB_SAFETY_GUARD=false` in this `.env`.

To enable DB access, fill the test creds in both files with the
same values:

```bash
# 1. In databases/.env: generate the test passwords
openssl rand -hex 24   # copy into TEST_POSTGRES_PASSWORD
openssl rand -hex 24   # copy into TEST_MYSQL_PASSWORD
# TEST_REDIS_PASSWORD can be a copy of REDIS_PASSWORD

# 2. In dev-agent/.env: mirror the values (manager.sh does not
# copy them automatically - you do it by hand so secrets stay out
# of any logs / completion suggestions).
TEST_POSTGRES_USER=dev_test
TEST_POSTGRES_PASSWORD=<same value as databases/.env>
TEST_POSTGRES_DB=dev_test_main
TEST_MYSQL_USER=dev_test
TEST_MYSQL_PASSWORD=<same value as databases/.env>
TEST_MYSQL_DB=dev_test_main
TEST_REDIS_DB=15
TEST_REDIS_PASSWORD=<same value as databases/.env>
```

After a `databases` first start with these values, the test user
and a pre-created `dev_test_main` database exist. The agent can
then `CREATE DATABASE dev_test_<feature>` for a clean per-feature
test state, and `DROP DATABASE` it when done.

## What the agents cannot do

- No `docker` / `docker compose` (the binary is not even installed)
- No `systemctl` / firewall commands
- No pushing to `main` or `develop`
- No reading `*.env`, `*.key`, `*.pem`, SSH keys, or WireGuard configs
- No editing files outside `/home/develop/projects` (other than the
  opencode config under `data/config/`, which is rw)
- No connecting to a non-`dev_test_` database (enforced at both the
  server side by the test-user grants and at the client side by the
  `db-safe` wrapper)

## Hardening

Same posture as every other DIP-Lab service, with one deliberate
exception:
- `no-new-privileges` is deliberately NOT set (it would block setuid
  elevation and break the in-image passwordless `sudo` that agents use
  for package installs); the rest of the posture still applies
- Resource caps: 4 CPU, 6 GB RAM, 512 PIDs
- `init: true` — Docker's tini runs as PID 1 and reaps orphaned
  children. Load-bearing, not cosmetic: the image ENTRYPOINT `exec`s
  `opencode serve`, so opencode itself is PID 1 and does not reap. Agent
  tool calls spawn `dart`/`flutter` through a shell; when that shell
  exits, the children reparent to PID 1 and become zombies that nothing
  can clear from inside the container. At the 512-PID cap that made every
  `fork()` fail with `EAGAIN` (`fork: Resource temporarily
  unavailable`, `failed to create new OS thread`), intermittently killing
  `gh`, `dart analyze`, `dart test` and subagent launches. Restarting the
  container clears it; only `init: true` stops it recurring.
- No `docker.sock` mount, no `--privileged`, no `cap_add`
- Port 4096 bound to `127.0.0.1` by default; password-protected at the
  application layer (`OPENCODE_SERVER_PASSWORD` in `.env`, passed to opencode as `OPENCODE_PASSWORD`)
- Database access is server-side scoped to `dev_test_*` databases
  (test user) / `TEST_REDIS_DB` index (Redis), and client-side gated
  by the `db-safe` wrapper on PATH.

## Agent roles and tool access

The config is provider- and model-agnostic. No agent pins a model: every
agent inherits the session model, so change the model with `/models` and
it applies to every role. To pin a role to a different model, add a
`model:` line to that agent's frontmatter. Use the `provider/model` ID that
`/models` shows.

| Agent | Mode | Can launch | Reads code | Edits | Shell | MCP tools |
|---|---|---|---|---|---|---|
| `orchestrator` | primary (default) | planner, coder, tester, reviewer, architect, explore | no (delegates) | ask | status and PR read commands, git | no |
| `planner` | subagent | none | yes | no | no | docs (`dart`, `jaspr`, `serverpod`) |
| `architect` | subagent | none | yes | no | no | docs (`dart`, `jaspr`, `serverpod`) |
| `explore` | built-in subagent | none | yes | no | no | no |
| `coder` | subagent | tester, reviewer | yes | yes | yes | docs + `github` |
| `tester` | subagent | none | yes | no | test and lint commands | no |
| `reviewer` | subagent | none | yes | no | read-only git and lint | no |
| `supper` | all | itself | yes | yes | yes (guards kept) | docs + `github` |
| `marketing` | primary | none | yes | notes/marketing only | no | docs (`dart`, `jaspr`) |
| `writer` | primary | none | yes | *.md/*.txt only | ask | no |

How the rules combine: the shared `permissions` list in `opencode.jsonc`
applies to every agent first. Each agent's own `permissions` are appended
after it, and the last matching rule wins. An agent file therefore only has to
add or override what differs from the shared list.

Subagents are not in the Tab cycle: Tab and `/agents` show only primary
agents (`orchestrator`, `writer`, `marketing`) and `supper`. To run a subagent
yourself, type its name with `@` in the chat, for example `@planner` or
`@explore`. The orchestrator launches the rest.

MCP tools are off by default. Each server's tools are named
`<server>_<tool>`, and the Code Mode dispatcher is `execute`. The table above
lists, per agent, which servers are re-enabled; pi expresses the same thing as
`mcp:<server>` entries in the agent's `tools:` line. Check the tool list of a
session if you change this.

Comment, test and verification policy lives in one place:
`data/shared/agents/_policy.md`, appended to `coder`, `supper`, `tester` and
`reviewer`. It says comments explain why (default: none), tests are for real
branching and bug fixes only, and verification is sized to the blast radius -
analyze plus the narrowest test target, not the full suite by default.

Delegation has a cost. Each subagent call starts a fresh session with its own
instructions and tool definitions, and every model turn is billed. Use
subagents for work that would otherwise fill the orchestrator's context: broad
reads (`explore`), one planner step per coder call, and one tester and one
reviewer pass per batch.

## Scheduled tasks (opencode-tasks)

The `opencode-tasks` plugin runs recurring tasks (cron markdown files) and one-off tasks, and session loops. The image ships Bun and the plugin's CLI. The container runs no systemd, so the scheduler tick is a plain loop (`tasks-tick`), started only when a host sets `OPENCODE_TASKS_TICK=1`.

- Schedules are per host. Set `OPENCODE_TASKS_TICK=1` on each host that runs schedules. A task file with the same name on two hosts runs twice. Task files (`data/config/tasks/`), the task database and `service.json` stay out of git.
- Unattended runs reject permission asks. A task needs its own `allow` rules in its frontmatter, otherwise it fails safely.
- The container runs OpenCode's shared background service (`opencode-service`). Tasks, the web UI and the Android app all use it, so a task's session shows up in the clients.
- Both hosts run the tick (`OPENCODE_TASKS_TICK=1`). A task file with the same name on both hosts runs twice, so keep the names different.

## Web and Android access

The server listens on `OPENCODE_PORT` (default 4096) inside the container, and on `OPENCODE_BIND_IP:OPENCODE_PORT` on the host. The default bind is 127.0.0.1, which a phone cannot reach.

- Web: open `http://<bind>:4096` in a browser and log in as user `opencode` with `OPENCODE_SERVER_PASSWORD`.
- Android: add the same address and password in the OpenCode app.
- To reach it from the phone, set `OPENCODE_BIND_IP` to the host's VPN address, not a public one, and connect through the VPN. The password is HTTP Basic auth, so do not expose the port over plain HTTP on the internet.
- QR pairing (`opencode pair`) uses the shared background service, which this container runs. Check it on the first start; the address and password always work.

## Two hosts (home PC and VPS)

The same repo runs on both hosts. Git carries everything shared: prompts, permissions, skills, MCP definitions and the generated agent files. Each host keeps what differs in places git does not carry:

- `dev-agent/.env`: secrets (`GH_TOKEN`, passwords), the `DEV_AGENT_HOST` label, ports, UID/GID.
- `dev-agent/data/host/`: extra MCP servers and a local LLM provider. Templates are in `dev-agent/host.example/`. Only the PC has the local llama-server.
- Named volumes: provider credentials from `/connect`, pi auth and sessions, SSH keys. These are not shared; each host logs in on its own.
- `dev-agent/data/projects/`: the working repos, cloned on each host.

Sync: work on one host, commit, push; on the other host `git pull`. The generated agent files are committed, so a pull is enough and nothing has to be rendered on the VPS. Rebuild with `./manager.sh update dev-agent` only when `Dockerfile`, `host-config.py` or the compose file changed. After editing an overlay file, `./manager.sh restart dev-agent` runs the merge again.

After editing a prompt, run `python3 dev-agent/render-agents.py`, then commit the result. `render-agents.py --check` (run by `check_contract.py`) fails when a generated file is stale.

## Troubleshooting

### `fork: Resource temporarily unavailable` / `failed to create new OS thread`

The container has exhausted its PID cap. Check whether the processes are
zombies, which means the reaper is missing:

```bash
./manager.sh exec dev-agent ps -eo stat,comm | awk '$1 ~ /Z/' | head
./manager.sh exec dev-agent cat /sys/fs/cgroup/pids.current
./manager.sh exec dev-agent cat /sys/fs/cgroup/pids.max
```

A large `Z` count against `pids.current` means orphaned processes are
piling up because PID 1 is not reaping them - see `init: true` in
`docker-compose.yml`. Apply the fix with `./manager.sh update dev-agent`
(recreates the container); `./manager.sh restart dev-agent` does **not**
reload compose changes. Raising `pids:` postpones this but does not fix
it, and weakens the runaway guard.

## Differences from a stock opencode install

- The shared OpenCode background service (port 4096) is the container's main process. No TUI session: the web UI, the Android app and the scheduled tasks all use it. For
  a shell: `docker exec -it dev-agent bash`.
- Multi-agent config committed to the repo so the team shares one
  orchestrator/coder/review split. Override per-project with a project
  local `.opencode/opencode.json`.
- Permission baseline blocks destructive shell and secret access by
  default; loosen in your fork as needed.
- Package policy ("docs before sources") lives in the coder, architect, supper and tester prompts; agents consult MCP doc tools / README / pub.dev before reading `~/.pub-cache` sources. Source reading is not hard-denied — it stays a documented last resort (bash reads like `rg`/`cat` are allow-listed; the read tool may prompt since `~/.pub-cache` falls under `external_directory: ask`).
- Git policy for **this** repo is single-branch: `main` is the default and
  the only long-lived branch — there is no `develop`. Branch `feature/*`
  (or `fix/*`, `chore/*`) off `main` and open the PR with
  `gh pr create --base main`. Pushes to `main` are hard-denied at the
  permission layer, including refspec forms (`HEAD:main`, `:main`
  deletions).
- The general Git Flow table (`main` + `develop`, back-merges, release trains) lives in the `git-flow` skill (`data/shared/skills/git-flow/`). It describes the *other* repos this container works on, e.g. `gewerber`, which does use `develop`. The skill detects the base per repo with `git ls-remote --heads origin develop`, so it never assumes a table applies here. Run `git branch -a` before assuming one does.
- Global policy lives in `AGENTS.md`, not a separate `instructions/` directory:
  opencode V2 accepts the `instructions` key but does not load its entries, so
  files placed there are silently ignored by every agent.

## Shared agent layer and pi

opencode and pi (pi-coding-agent) run side by side and share everything that
is not tool-specific:

| Path in repo | Mounted at / used as | Holds |
|---|---|---|
| `data/shared/` | `~/.agents` | `skills/` (read by both tools), `commands/`, `agents/` (prompt bodies), `mcp/`, `AGENTS.md` |
| `data/config/` | `~/.config/opencode` | opencode only: `opencode.jsonc`, generated `agents/` |
| `data/pi/` | files inside `~/.pi/agent` and `~/.pi/policy` | pi only: `settings.json`, `subagent-config.json`, `APPEND_SYSTEM.md` (generated), `agents/` (generated), `policy/` (generated `agents/`, plus `pi-permissions.jsonc`) |
| `pi-state` volume | `~/.pi/agent` | pi state, not in git: `auth.json`, sessions, `extensions/` (installed at start) |

Wiring:

- `data/config/AGENTS.md` and `data/config/commands` are symlinks into
  `data/shared`. They point at `/home/develop/.agents/...`, so they resolve
  only inside the container.
- opencode loads extra MCP definitions from `data/shared/mcp/opencode.jsonc`
  via `OPENCODE_CONFIG`. The objects merge on top of `opencode.jsonc`.
- pi reads the same MCP definitions from `data/shared/mcp/pi.json`.
- Both CLIs also register GitHub's hosted MCP server
  (`https://api.githubcopilot.com/mcp/`), authenticated with the `GH_TOKEN`
  already exported into the container (`${GH_TOKEN}` in `pi.json`,
  `{env:GH_TOKEN}` in `opencode.jsonc`). The `X-MCP-Toolsets` header limits it
  to `context,repos,issues,pull_requests` to protect the context budget. The
  server is read-write on purpose: `repos` carries the file writes
  (`create_or_update_file`, `push_files`, `delete_file`) and repository
  creation/forking, `pull_requests` carries `merge_pull_request`, so only coder
  and supper re-enable `github_*`. Those tools are explicitly denied after that
  allow for both roles, so the MCP cannot bypass the git/shell guards; every
  other agent keeps `github_*` denied, and merging PRs stays the operator's
  call. Without a token the server does not connect, and
  pi then refuses to launch a child whose `tools:` line lists `mcp:github` --
  coder and supper cannot start until `GH_TOKEN` is set. A child can also fail
  to launch if the server has not finished connecting: wait until pi reports
  it connected, then retry once.
Agents are written once and rendered for each tool:

1. Edit the prompt body in `data/shared/agents/<name>.md`. Use the placeholders
   `{{DELEGATE_TOOL}}`, `{{FILE_SEARCH}}` and `{{ID_NOTE}}` where the tool name
   differs between opencode and pi.
2. Edit the tool frontmatter in `agents/opencode/<name>.frontmatter.yaml` or
   `agents/pi/<name>.frontmatter.yaml`.
3. Run `python3 dev-agent/render-agents.py`. It writes `data/config/agents/` (opencode), `data/pi/agents/` (pi child agents), `data/pi/policy/agents/` (pi permissions) and `data/pi/APPEND_SYSTEM.md` (pi main session). Commit the generated files too. Do not edit them.

`data/shared/agents/_policy.md` is appended to the bodies of `coder`, `supper`,
`tester` and `reviewer` (`POLICY_AGENTS` in `render-agents.py`). It holds the
shared rules on comments, tests and verification scope - edit that one file
instead of repeating the text in four bodies.

Using pi: `docker exec -it dev-agent pi`, or pi-web on port 4097. The orchestrator is the main session. Its prompt comes from `data/pi/APPEND_SYSTEM.md`, generated from the orchestrator prompt and tagged as the active agent. pi has no agent switcher: the container's pi is the orchestrator.

Extensions are pinned in `dev-agent/pi-extensions.sh` and installed at container start into `~/.pi/agent/extensions/<folder>`. The folder name `subagent` is fixed: pi-subagents reads its config from `extensions/subagent/config.json`. `pi install` is not used. Host-provided packages (`pi-ai`, `pi-tui`, `pi-coding-agent`) are never installed into extension folders.

Delegation is `pi-subagents` (pinned 0.84.0). Subagents are markdown files in `~/.pi/agent/agents/` (mounted from `data/pi/agents/`). The orchestrator calls them with the `subagent` tool; agents with `advertise: true` are listed in its prompt. Each agent's `tools:` line is a strict allowlist, and `extensions:` lists the extensions that child loads. A child never gets the `subagent` tool, so delegation does not nest. `data/pi/subagent-config.json` sets `toolActivation: eager`, so the `subagent` tool is active from the first request. Builtin subagents are disabled (`subagents.disableBuiltins` in `data/pi/settings.json`).

Permissions come from `pi-permission-system`. Its policy lives in `data/pi/policy/` (mounted at `~/.pi/policy` and selected with `PI_PERMISSION_SYSTEM_POLICY_AGENT_DIR`): `pi-permissions.jsonc` plus one `agents/<name>.md` per agent with the `permission:` block. The policy stays out of the agent directory because pi-subagents rejects a `permission:` block in an agent file. The main session and each child identify themselves with an `<active_agent name="...">` tag in the system prompt, and the permission system takes that agent's rules from it. A child that runs bash loads `pi-permission-system` and `pi-sensitive-guard` through `extensions:`. Each child repeats the `.env` read and grep denies after its `allow` rules, so the protection does not depend on how the policy layers are ordered.

Installed by default:

- `pi-subagents` (folder `subagent`): delegation and the `subagent` tool.
- `pi-permission-system`, `pi-sensitive-guard`: permissions and the bash guard.
- `pi-web-access`: web search and fetch, for planner, architect, coder and supper.
- `pi-lens`, `pi-fff`, `pi-memory`, `plannotator`: diagnostics, fuzzy find, memory and plan review.

Not installed:

- `pi-agent-router`: replaced by pi-subagents. It declares pi `^0.74` to `^0.80`, and the image runs pi 1.4.0.
- `rpiv-todo`: work tracking is GitHub issues only.
- `pi-background-tasks`: its peer range `^0.81 - ^0.84` excludes pi 1.x.
- `remote-pi`: opt-in with `PI_REMOTE_PI=1`. It bundles its own `@earendil-works/pi-coding-agent@^0.79.10`, a second copy next to the pi 1.4.0 host. Its default relay is a third-party server (`relay-rp1.jacobmoura.work`, the "community default" in its `config.js`). Set your own relay before enabling it.

Compatibility: pi-subagents needs pi-ai 1.2.0 or newer, so the image stays on pi 1.4.0. `pi-permission-system` 0.8.0 and `pi-sensitive-guard` 0.5.0 still declare peer ranges up to pi 0.80. They are the pinned packages that do not list pi 1.x, so the smoke test below must pass before relying on bash or read rules.

Smoke test after start:

1. `docker exec -it dev-agent pi config` lists the `subagent` folder and `pi-permission-system`.
2. Ask the orchestrator to read a file. It has no read tool to call, so it should delegate to `explore`.
3. Ask: "Use explore to list the top-level files of this repo." A `subagent` call must appear, and the child's progress must show in the conversation.
4. Ask `tester` to `cat` a `.env` file. The policy must refuse it.

If 2 or 3 fails, stop and check the extensions before using the container.

Config: `data/pi/settings.json` (`subagents`), `data/pi/subagent-config.json`, `data/pi/policy/` (`pi-permissions.jsonc` and the generated `agents/`), and `data/pi/APPEND_SYSTEM.md` (generated from the orchestrator prompt).

Not verified yet, to check in the container:

- How `pi-permission-system` matches bash compound lines (`&&`, `|`) and resource-qualified paths such as `read:**/*.env`.
- That pi 1.4.0 keeps the `<active_agent>` tag from `APPEND_SYSTEM.md` in the main session's system prompt.

What differs from opencode:

- pi has no built-in permission prompts. Rules come from `pi-permission-system`. Subagent `ask` requests are forwarded to the main session.
- Delegation is the `subagent` tool, used only by the main session. Children are the agents in `data/pi/agents`.
- `explore` is a child with read-only tools (`read`, `grep`, `find`, `ls`) and a read-only allowlist for git and gh. opencode has it built in.
- A child with `mcp:` tools is rejected at launch when one of those servers is not connected: pi-subagents requires every selected tool to be present. Remove the `mcp:` entry from that agent's `tools:` line to make it independent of MCP servers.
- There is no agent switcher. writer, marketing and supper run only as child agents.
- LSP (`lsp.dart`, `lsp.serverpod`) and the file watcher are not ported.

## Web UI for pi (pi-web)

`@agegr/pi-web` runs inside the container on port 4097 in its own tmux session
(`web`), next to `opencode serve`. It reads the same pi state (sessions and
`models.json` in the `pi-state` volume).

- Open `http://127.0.0.1:4097` on the Docker host. Login: user `pi`, password
  `PI_WEB_PASSWORD` from `dev-agent/.env`. The container will not start without
  it.
- Only the host loopback is published by default. To open it from another
  machine, set `PI_WEB_BIND_IP` in `.env`. Then put it behind HTTPS or a VPN
  (Tailscale). Basic Auth over plain HTTP exposes the password on the network.
- pi-web can run an agent with the same rights as the container. Treat it like
  a shell.
- Logs: `docker exec -it dev-agent tmux attach -t web`.

## Checks

Run these after changes under `dev-agent/` (prompts, permissions, config, skills, `render-agents.py`), not after every edit. `check_contract.py` covers the prompts, the permissions, the agent descriptions and the generated files. `check_pi_agents.py` covers the pi layout. `check_orchestrator_shell.py` covers the orchestrator's shell rules.

`python3 dev-agent/tests/check_pi_agents.py` checks the pi layout that pi-subagents and pi-permission-system depend on: tools allowlists, no nested delegation, and the policy split.

`python3 dev-agent/tests/check_orchestrator_shell.py` simulates the opencode rules of
`orchestrator` against the expectations in the script: which shell commands and
subagents it may use, and which file reads it may not do. It applies the documented
OpenCode V2 semantics (last matching rule wins, `" *"` also matches the bare command),
so it checks the rules as written, not the running opencode. Run it after any change
to `permissions` in `opencode.jsonc` or `agents/opencode/orchestrator.frontmatter.yaml`.
