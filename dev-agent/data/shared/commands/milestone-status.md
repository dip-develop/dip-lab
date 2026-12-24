---
description: Read-only progress report for one milestone or all open milestones: open and closed issues, due date, and the issues still missing from the board
agent: coder
subagent: true
---
If you are the orchestrator, hand the whole job below to one `coder` subagent call instead of running it yourself.

Report progress for: $ARGUMENTS (a milestone title; empty means every open milestone). Read-only: change nothing.

1. List the open milestones with `/home/develop/.agents/bin/gh-track.sh milestones`. If `$ARGUMENTS` names one, keep only that one.
2. For each milestone, count its issues: `gh issue list --milestone "<title>" --state open --json number` and `gh issue list --milestone "<title>" --state closed --json number`, and note the due date.
3. Check the board: `/home/develop/.agents/bin/gh-track.sh board`. List the milestone's open issues that are not on the board.
4. Report one short block per milestone: title, due date, open and closed counts, the open issues not on the board, and the open issues with Status Done that are still open.
5. Suggest the next step only if one is obvious, for example `/board-sync` when issues are missing from the board.
