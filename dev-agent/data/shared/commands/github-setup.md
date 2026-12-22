---
description: Set up or review this repo's GitHub tracking (labels, templates, milestones, Projects, Discussions, Releases) with the github-repo-setup skill
agent: coder
subagent: true
---
If you are the orchestrator, hand the whole job below to one `coder` subagent call instead of running it yourself.

Set up or review GitHub for this repo:

1. Load the `github-repo-setup` skill and follow its steps in order.
2. Run the read-only detection step first and report what already exists. Then propose the full list of changes and wait for my approval before creating or editing anything.
3. After approval, run each approved change. List before you create, and skip what exists.
4. Finish with the report step: a checklist of what now exists, and the exact commands I must run myself (branch protection, rulesets, Pages).
