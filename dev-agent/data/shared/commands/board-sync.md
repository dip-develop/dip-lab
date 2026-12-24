---
description: Compare open issues and PRs with the Projects board and propose Status fixes; applies them only after the operator approves
agent: coder
subagent: true
---
If you are the orchestrator, hand the whole job below to one `coder` subagent call instead of running it yourself.

Check the board against the repo. $ARGUMENTS may narrow it to one milestone.

1. Read the state, with no changes: `gh issue list --state all --limit 300 --json number,title,state,milestone`, `gh pr list --state all --limit 100 --json number,title,state,body,baseRefName`, and `/home/develop/.agents/bin/gh-track.sh board`.
2. For each issue, work out the expected Status:
   - closed issue: Done
   - open issue with an open PR whose body says `Refs #<n>`: In progress
   - open issue with no open PR and no board entry: Todo
   - anything else: leave it as it is and say why.
3. Build an evidence table: issue number, title, current Status, expected Status, and the PR that supports it. Mark the open issues that are not on the board.
4. Show the table and the list of planned changes. Do not change anything yet.
5. After the operator approves, apply only the approved changes: `board-add <n>` for issues missing from the board, `status <n> "<option>"` for the Status changes. Run them one at a time and report each result.
6. Never close an issue here. Closing is the job of `triage-issues`, with the operator's confirmation.
