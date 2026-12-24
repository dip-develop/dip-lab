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
