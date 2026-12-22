---
description: Record an architecture decision as a labelled issue with a list of options for the operator to choose from
agent: coder
subagent: true
---
If you are the orchestrator, hand the whole job below to one `coder` subagent call instead of running it yourself.

Record this decision: $ARGUMENTS

1. Check for an open decision on the same question: `gh issue list --state all --label type:decision --search "<keywords>"`. If one covers it, report it and stop.
2. Write the body from the `decision.yml` template, or with the same sections if the template is missing (say so). Include the context and the question, then 2 to 4 options. For each option give what it changes, its cost, its risk, and what it breaks.
3. Do not choose an option and do not mark one as chosen. The operator decides in the issue.
4. Labels: `type:decision`, `needs-decision`, and `area:<name>` when it applies.
5. Create the issue with `gh issue create` and print the URL. Discussions (Decisions) need the web UI, so mention them only as an alternative.
