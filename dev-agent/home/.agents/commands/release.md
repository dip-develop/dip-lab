---
description: Prepare a release of main from develop - verify the state, draft notes, and print the exact release command for the operator
agent: coder
subagent: true
---
If you are the orchestrator, hand the whole job below to one `coder` subagent call instead of running it yourself.

Prepare a release. Version: $ARGUMENTS (if empty, ask me).

1. Fetch and check the state: `git fetch`, then `git rev-list --count origin/develop..origin/main`. A non-zero count with no open `backmerge/*` PR means a back-merge is owed. Report that first.
2. Find the last tag with `git describe --tags --abbrev=0`. With no tag, ask for the version. Check that the new version is higher than the last tag.
3. Check the release PR. `gh pr list --state merged --base main --limit 5` should show it merged. In a repo with `develop`, the merge must be a merge commit, not a squash: check with `git log --merges -5 origin/main`. If either check fails, stop and say why.
4. Draft the release notes from the PRs merged since the last tag, using `git log <last-tag>..origin/main --oneline` and the PR titles. Keep it short.
5. Print the command for me to run. Do not run it: tagging is an operator action.
   `gh release create <version> --target main --title "<version>" --generate-notes`
6. Run that command only if I say so in this conversation, and then run nothing else.
