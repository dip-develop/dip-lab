---
name: github-repo-setup
description: Set up or review a GitHub repo's tracking and hygiene - labels, issue and PR templates, milestones, a Projects board, Discussions, Releases, Pages and branch rules. Use when a repo is new or when the operator asks to configure GitHub for a repo.
---

# GitHub repo setup

Goal: work is tracked in GitHub (AGENTS.md, Work tracking), not in repo files.

## Rules

- Propose first. Show the full list of changes, and run each one only after the operator approves it. Read-only checks run freely.
- Idempotent. List before you create, skip what exists, and never overwrite a template or a label without asking.
- Check the flags first: run `gh <command> --help` before you use a command. The gh in the image comes from apt and can lag behind current versions.
- Do not run admin settings. Branch protection and rulesets (`gh api -X PUT`) are denied for coding agents. Print the exact command for the operator to run.
- Scope: GitHub Projects need the `project` scope on `GH_TOKEN`. If a command fails for a missing scope, name the scope and stop.

## Steps

1. Detect. Run `gh repo view --json nameWithOwner,defaultBranchRef` (add `--help` to see the other fields), then `git ls-remote --heads origin develop` (git-flow, section 1). Check the existing `.github/` files and whether a `docs/` folder is already in use.
2. Files, proposed as one PR on a `chore/github-setup` branch from the base git-flow detects:
   - `.github/ISSUE_TEMPLATE/feature.yml`, `bug.yml`, `decision.yml`, and `config.yml` that turns off blank issues.
   - `.github/pull_request_template.md`: what, why, `Refs #`, and an optional test line.
   - `CONTRIBUTING.md` only if it is missing. Keep it short.
3. Repo settings, after approval: issues on; Discussions on, with the categories Decisions, Ideas and Q&A; the wiki only if the project needs one; delete the head branch on merge; merge options as git-flow describes (squash in main-only repos, merge commits where `develop` exists).
4. Labels: `type:feature`, `type:bug`, `type:decision`, `area:<name>`, `priority:high`, `priority:low`, `needs-decision`. Create missing ones with `gh label create`; update existing ones with `gh label edit`.
5. Milestones: one per release or scope, created through the REST API (`gh api repos/{owner}/{repo}/milestones -f title=...`), after approval.
6. Projects (v2): one board with a Status field (Todo, In progress, Done), linked to the repo. Use the subcommands `gh project --help` lists.
7. Pages: only when the operator wants a public site. Settings for Pages are admin-level, so print the command instead of running it. A GitHub wiki is a separate git repo (`<repo>.wiki.git`) that starts with the first page written in the web UI; prefer a `docs/` folder in the repo unless the operator asks for a wiki.
8. Releases: nothing to set up. After a release PR merges, `gh release create --generate-notes`.
9. Report: a checklist of what now exists, and what the operator still has to run.
