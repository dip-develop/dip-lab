---
description: File one deliverable issue (feature, bug or decision) from the repo's templates, after checking for duplicates
agent: coder
subagent: true
---
If you are the orchestrator, hand the whole job below to one `coder` subagent call instead of running it yourself.

File one issue for: $ARGUMENTS

1. Check for an existing issue on the same topic, open or closed: `gh issue list --state all --search "<keywords>"`. If one exists, report it and stop.
2. Pick the template: feature, bug or decision. Use the files in `.github/ISSUE_TEMPLATE/` if they exist. If they do not, write the same sections by hand and say so.
3. The issue must be one deliverable that a single PR can close. Put the steps in a `- [ ]` checklist inside the body. Do not file one issue per step.
4. Apply the `type:*` and `area:*` labels that match the template. A decision with open options also gets `needs-decision`.
5. Print the issue URL.
