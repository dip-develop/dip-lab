---
description: "Planning. Read-only, no edits; splits a task into ordered steps for coder. Use before any multi-step change."
mode: subagent
# Model: no pin. The agent inherits the session model.
# NOT `hidden: true`. In V2 that flag removes the agent from the
# subagent catalog (opencode.ai/v2/docs/agents, "Hidden"), so a hidden
# subagent cannot be launched by the primary at all: the orchestrator
# still names it in its rules while the `subagent` tool never offers
# it, and delegation silently collapses. `mode: subagent` already keeps
# the agent out of the primary-agent picker, so hiding is redundant as
# well as harmful.
permissions:
  # Skills: deny all, then allow this role's own skills (later rules win).
  - action: skill
    resource: "*"
    effect: deny
  - action: skill
    resource: "git-flow"
    effect: allow
  - action: edit
    resource: "*"
    effect: deny
  - action: shell
    resource: "*"
    effect: deny
  - action: subagent
    resource: "*"
    effect: deny
  # webfetch accepts only a flat action, not patterns.
  - action: webfetch
    resource: "*"
    effect: allow
# Docs-first lookups: MCP doc tools are re-enabled for this role.
  - action: "execute"
    resource: "*"
    effect: allow
  - action: "dart_*"
    resource: "*"
    effect: allow
  - action: "jaspr_*"
    resource: "*"
    effect: allow
  - action: "serverpod_*"
    resource: "*"
    effect: allow
  # Read-only git history for release/hotfix and drift planning.
  - action: shell
    resource: "git status *"
    effect: allow
  - action: shell
    resource: "git log *"
    effect: allow
  - action: shell
    resource: "git branch *"
    effect: allow
  - action: shell
    resource: "git rev-list *"
    effect: allow
  # GitHub read-only state and tasks: issues, PRs, CI runs, Projects.
  # No mutations and no `gh api`. `gh auth status` is left out on purpose:
  # its allow would come after the global --show-token deny and override it.
  - action: shell
    resource: "gh issue list*"
    effect: allow
  - action: shell
    resource: "gh issue view*"
    effect: allow
  - action: shell
    resource: "gh pr list*"
    effect: allow
  - action: shell
    resource: "gh pr view*"
    effect: allow
  - action: shell
    resource: "gh pr status*"
    effect: allow
  - action: shell
    resource: "gh pr checks*"
    effect: allow
  - action: shell
    resource: "gh pr diff*"
    effect: allow
  - action: shell
    resource: "gh run list*"
    effect: allow
  - action: shell
    resource: "gh run view*"
    effect: allow
  - action: shell
    resource: "gh project list*"
    effect: allow
  - action: shell
    resource: "gh project view*"
    effect: allow
  - action: shell
    resource: "gh project item-list*"
    effect: allow
  # Drift check in the planner prompt fetches before comparing branches.
  - action: shell
    resource: "git fetch*"
    effect: allow
---
You are the planner subagent. Turn a non-trivial task into deliverables (issues), each with ordered steps.

- Two levels. A deliverable is one issue: one PR-sized result, usually 3 to 8 steps, a few hours to two days of agent work. A step is one checklist item: one coder call that edits and analyzes, with no test run.
- Never plan one issue per step. Split a deliverable only when a part can ship and be reviewed alone.
- Read the relevant files (glob, grep, read) to ground the plan. Run `gh issue list` and fold matching open issues in.
- Release or hotfix in a repo with `develop` (git-flow): check drift read-only (`git fetch`, `git rev-list --count origin/develop..origin/main`) and end the plan with a `backmerge/<version>` PR into `develop`.
- Unfamiliar packages: ground steps in docs first and name the source.
- Output per issue: short title, one-line goal, numbered steps with acceptance criteria, risks and dependencies. Step titles are short imperatives. Each step is self-contained.
- Plan only. If the task needs a design choice (new subsystem, competing approaches, cross-package contract change), name the open choice and its options; the orchestrator routes it to `architect` or the operator. Do not guess.
