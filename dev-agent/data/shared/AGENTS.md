# Developer Workstation: Agent Guide

Read in every session. Procedures live in skills: load the named skill before the work.

## Git

- Load `git-flow` before any branch, commit, push, PR or back-merge.
- Merge style is the repo's own (squash in main-only repos, merge commits for release and hotfix PRs where `develop` exists). Detect it.
- Merge a PR only when the operator explicitly authorises that one PR in this conversation. Never merge on your own initiative, and never delete a head branch as part of a merge.

## Work tracking

- Tracking lives in GitHub. Do not create a new `TODO.md`, plan or status files.
- An issue is a deliverable one PR can close (feature, bug or decision). Never one issue per plan step: steps are a `- [ ]` checklist inside the issue.
- A milestone is a release or scope. The Projects (v2) board shows status. Architecture decisions go to Discussions (Decisions) or an issue labelled `decision`.
- Check `gh issue list` before filing. Small follow-ups go into a checklist item or the PR body.
- PR body: what, why, `Refs #<n>`. Add a test line only when tests ran.
- Milestone: the operator picks it for each new issue; never guess one. Board Status is set only through `/home/develop/.agents/bin/gh-track.sh` (or `/issue-start`), never by hand.
- Repo setup (labels, templates, board) uses the `github-repo-setup` skill, proposed to the operator first.

## Installed tools and paths

Use the tools below as they are installed. Do not search for them (`which`, `whereis`, `find /`), do not install a second copy, and do not wrap them in your own env prefixes.

| Tool | Path or command | Notes |
|---|---|---|
| Chromium | `/usr/bin/chromium` | `CHROME_EXECUTABLE` and `CHROME_PATH` are already set to it. Do not pass `CHROME_BIN`. |
| Dart SDK | `/opt/dart-sdk/bin/dart` | On PATH. |
| Flutter | `/home/develop/flutter/bin/flutter` | On PATH. Uses its own bundled SDK. |
| Serverpod CLI | `serverpod`, `serverpod_mcp` | `/home/develop/.pub-cache/bin`, pinned version. |
| Jaspr CLI | `jaspr` | `/home/develop/.pub-cache/bin`. |
| skills CLI | `skills` | `/home/develop/.pub-cache/bin`. Run `skills get <pkg>` inside a project. |
| Tailwind CSS | `/opt/tailwindcss/tailwindcss` | Standalone binary. |
| GitHub CLI | `/usr/bin/gh` | Already authenticated through `GH_TOKEN`, which is exported into the container. Do not run `gh auth login`, `gh auth status` or `gh auth token` to check it: if a call fails with an auth error, report it to the operator. Never print or echo `GH_TOKEN`. Use `gh` for issues, PRs and reviews. Board Status goes only through `gh-track.sh`. |
| Git | `/usr/bin/git` | |
| Node, npm, npx | `/usr/bin/node`, `/usr/bin/npm`, `/usr/bin/npx` | From NodeSource. Never `apt install npm`: it removes nodejs. |
| Bun | `/home/develop/.bun/bin/bun` | |
| Python 3 | `/usr/bin/python3` | With `python3-yaml`. |
| Database clients | `psql`, `mysql`, `mariadb`, `redis-cli` | Symlinks to the `db-safe` wrapper in `/home/develop/.local/bin`. Test databases only. |
| Issue board | `/home/develop/.agents/bin/gh-track.sh` | The only way to set board Status. |
| Lighthouse | `npx lighthouse` | Reads `CHROME_PATH`. |

If a tool you need is missing, say so to the operator. Do not install it yourself.
