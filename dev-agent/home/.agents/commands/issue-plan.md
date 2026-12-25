---
description: Read open GitHub issues and the Projects board, then propose which deliverables to take next (read-only)
agent: planner
subagent: true
---
If you are the orchestrator, hand the whole job below to one `planner` subagent call instead of running it yourself.

Plan from the tracker, read-only:

1. Run `gh issue list --state open --json number,title,labels,milestone`. If the repo has a Projects board, find it with `gh project list` and read it with `gh project item-list`.
2. Group the open issues by milestone, and list the issues labelled `needs-decision` separately.
3. Propose the next deliverables. Each one should be a single PR. Put blocking decisions first, as a list of options for me to choose from. Do not choose for me.
4. Do not create, edit or close any issue. Report the proposal and wait for my answer.
