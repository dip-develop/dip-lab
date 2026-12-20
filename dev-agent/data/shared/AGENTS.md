# Developer Workstation: Agent Guide

Read by opencode and pi in every session. Role rules live in the agent prompts. Procedures live in skills: load the named skill before doing that work.

## Git

- Load the `git-flow` skill before any branch, commit, push, PR or back-merge. It tells you the base branch for each repo.
- The operator merges PRs, tags releases and deletes branches. Merge a PR only when the operator explicitly authorises that one PR in this conversation ("merge PR #N"); otherwise leave it and ask. Never merge on your own initiative, and never delete the head branch as part of a merge.
- Merge style is the repo's own (squash in main-only repos, merge commits for release and hotfix PRs where `develop` exists) - detect it, never assume it.

## Work tracking

- Tracking lives in GitHub, never in repo files. Do not create, read or update `TODO.md`, plan files or status files.
- An issue is one deliverable that one PR can close: a feature, a bug or a decision. Never one issue per plan step. The steps of a plan are a `- [ ]` checklist inside the issue. Size: a few hours to about two days of agent work.
- A milestone groups the issues of one release or scope. The Projects (v2) board shows their status: Todo, In progress, Done.
- An architecture decision is recorded in the Discussions category Decisions, or as an issue with the label `decision`: the options, the chosen one and why.
- Before filing an issue, run `gh issue list` and check for a near-duplicate. Small follow-ups go into a checklist item of an open issue or into the PR body, not into a new issue.
- Close an issue only after its implementing PR has merged: `gh issue close <n> --comment "Done in PR #<m>"`.
- PR body: three lines - what changed, why, and `Refs #<n>`. Add a test line only when tests ran. Use `Closes #<n>` only when the PR targets the repo's default branch.
- Releases: `gh release create --generate-notes` after the release PR has merged.
- Labels, templates, milestones and the board are set up once per repo with the `github-repo-setup` skill. Propose each change to the operator before running it.

## Operations

- Never create a cron job or other recurring job. Propose it; the operator creates it.
