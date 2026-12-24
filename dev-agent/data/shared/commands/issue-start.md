---
description: Mark an issue as In progress on the board and make sure it has a milestone before work starts
agent: coder
subagent: true
---
If you are the orchestrator, hand the whole job below to one `coder` subagent call instead of running it yourself.

Start work on issue: $ARGUMENTS (a number)

1. Read the issue: `gh issue view <n> --json number,title,state,milestone`. If it is closed, report that and stop.
2. Milestone: if the issue has one, keep it. If it has none, run `/home/develop/.agents/bin/gh-track.sh milestones`, return the open milestones as a numbered list, and ask the operator which one to use. Stop there. Set the milestone only after the operator names it: `/home/develop/.agents/bin/gh-track.sh set-milestone <n> "<title>"`.
3. Status: run `/home/develop/.agents/bin/gh-track.sh status <n> "In progress"`.
4. Suggest a branch name from the git-flow skill, based on the issue type and title. Do not create the branch here; that belongs to the coder step that does the work.
5. Report the issue, its milestone and its new Status.
