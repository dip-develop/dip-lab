---
description: File one deliverable issue (feature, bug or decision) from the repo's templates, with a milestone the operator picks and a board entry
agent: coder
subagent: true
---
If you are the orchestrator, hand the whole job below to one `coder` subagent call instead of running it yourself.

File one issue for: $ARGUMENTS

1. Check for an existing issue on the same topic, open or closed: `gh issue list --state all --search "<keywords>"`. If one exists, report it and stop.
2. Pick the template: feature, bug or decision. Use the files in `.github/ISSUE_TEMPLATE/` if they exist. If they do not, write the same sections by hand and say so.
3. The issue must be one deliverable that a single PR can close. Put the steps in a `- [ ]` checklist inside the body. Do not file one issue per step.
4. Milestone: the operator chooses it every time. Run `/home/develop/.agents/bin/gh-track.sh milestones`. If `$ARGUMENTS` does not name a milestone, do not file the issue: return the open milestones as a numbered list and ask the operator which one to use, then stop. If the operator named one in this conversation, use that title.
5. Create the issue with `gh issue create --milestone "<title>"` and the `type:*`, `area:*` labels that match the template. A decision with open options also gets `needs-decision`.
6. Add it to the board: `/home/develop/.agents/bin/gh-track.sh board-add <n>`. The board's Status is set by its built-in workflows; do not change it here.
7. Print the issue URL and the milestone it was filed under.
