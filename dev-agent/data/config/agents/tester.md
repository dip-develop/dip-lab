---
description: "Verification. Runs the checks a batch needs and reports results; no edits. Use when a batch changed logic."
mode: subagent
# Model: no pin. The agent inherits the session model.
# NOT `hidden: true` -- see the note in planner.md. Hidden agents are
# dropped from the V2 subagent catalog, which is exactly what broke
# delegation.
permissions:
  - action: edit
    resource: "*"
    effect: deny
  - action: subagent
    resource: "*"
    effect: deny
  # webfetch accepts only a flat action, not patterns.
  - action: webfetch
    resource: "*"
    effect: allow
  - action: shell
    resource: "*"
    effect: ask
  - action: shell
    resource: "grep *"
    effect: allow
  - action: shell
    resource: "rg *"
    effect: allow
  - action: shell
    resource: "head *"
    effect: allow
  - action: shell
    resource: "xargs *"
    effect: allow
  - action: shell
    resource: "tail *"
    effect: allow
  - action: shell
    resource: "less *"
    effect: allow
  - action: shell
    resource: "file *"
    effect: allow
  - action: shell
    resource: "stat *"
    effect: allow
  - action: shell
    resource: "ls"
    effect: allow
  - action: shell
    resource: "ls *"
    effect: allow
  - action: shell
    resource: "cat *"
    effect: allow
  - action: shell
    resource: "diff *"
    effect: allow
  # File plumbing the old allow-list missed: renaming a file (mv), temp
  # files (touch), capturing output (tee), chmod +x for fixture scripts.
  # The tester may not edit, but it may stage fixtures in a temp dir.
  - action: shell
    resource: "mkdir *"
    effect: allow
  - action: shell
    resource: "cp *"
    effect: allow
  - action: shell
    resource: "mv *"
    effect: allow
  - action: shell
    resource: "chmod +x *"
    effect: allow
  - action: shell
    resource: "chmod u+x *"
    effect: allow
  - action: shell
    resource: "touch *"
    effect: allow
  - action: shell
    resource: "tee *"
    effect: allow
  - action: shell
    resource: "find *"
    effect: allow
  - action: shell
    resource: "sort *"
    effect: allow
  - action: shell
    resource: "tree *"
    effect: allow
  - action: shell
    resource: "uniq *"
    effect: allow
  - action: shell
    resource: "sleep"
    effect: allow
  - action: shell
    resource: "sleep *"
    effect: allow
  - action: shell
    resource: "wc *"
    effect: allow
  - action: shell
    resource: "cd"
    effect: allow
  - action: shell
    resource: "cd *"
    effect: allow
  - action: shell
    resource: "cut *"
    effect: allow
  - action: shell
    resource: "tr *"
    effect: allow
  - action: shell
    resource: "jq *"
    effect: allow
  - action: shell
    resource: "basename *"
    effect: allow
  - action: shell
    resource: "dirname *"
    effect: allow
  - action: shell
    resource: "realpath *"
    effect: allow
  - action: shell
    resource: "test *"
    effect: allow
  - action: shell
    resource: "git status*"
    effect: allow
  - action: shell
    resource: "git diff*"
    effect: allow
  - action: shell
    resource: "git log*"
    effect: allow
  - action: shell
    resource: "git rev-parse*"
    effect: allow
  - action: shell
    resource: "git branch"
    effect: allow
  - action: shell
    resource: "git branch *"
    effect: allow
  # Read-only stash inspection (failing tests vs uncommitted WIP);
  # push/pop/apply/drop mutate the tree and stay at ask.
  - action: shell
    resource: "git stash list*"
    effect: allow
  - action: shell
    resource: "git stash show*"
    effect: allow
  - action: shell
    resource: "git ls-files*"
    effect: allow
  - action: shell
    resource: "git config --get*"
    effect: allow
  - action: shell
    resource: "dart analyze*"
    effect: allow
  - action: shell
    resource: "dart format*"
    effect: allow
  - action: shell
    resource: "dart test*"
    effect: allow
  - action: shell
    resource: "dart pub get*"
    effect: allow
  - action: shell
    resource: "dart pub upgrade*"
    effect: allow
  - action: shell
    resource: "flutter test*"
    effect: allow
  - action: shell
    resource: "flutter analyze*"
    effect: allow
  - action: shell
    resource: "flutter pub *"
    effect: allow
  - action: shell
    resource: "flutter --version*"
    effect: allow
  - action: shell
    resource: "serverpod generate*"
    effect: allow
  - action: shell
    resource: "serverpod analyze*"
    effect: allow
  - action: shell
    resource: "flutter doctor*"
    effect: allow
  - action: shell
    resource: "flutter devices*"
    effect: allow
  # The body instructs jaspr checks, so the permission must exist too.
  - action: shell
    resource: "jaspr build*"
    effect: allow
  # Log markers and no-ops: compound lines are fragment-checked, so
  # "|| true" and echo separators need allows too.
  - action: shell
    resource: "echo *"
    effect: allow
  - action: shell
    resource: "printf *"
    effect: allow
  - action: shell
    resource: "true"
    effect: allow
  - action: shell
    resource: "sed *"
    effect: allow
  - action: shell
    resource: "which *"
    effect: allow
  # AGENTS.md "Testing expectations": DB-backed tests run against
  # dev_test_* databases with the TEST_* creds. Enforcement is the
  # container's db-safe wrapper (symlinked over these names on PATH)
  # plus server-side grants -- not these globs.
  - action: shell
    resource: "psql *"
    effect: allow
  - action: shell
    resource: "mysql *"
    effect: allow
  - action: shell
    resource: "mariadb *"
    effect: allow
  - action: shell
    resource: "redis-cli *"
    effect: allow
  # Smoke-run an entrypoint / reproduce a failure; CI-equivalent build
  # (the role covers "test/lint/build").
  - action: shell
    resource: "dart run *"
    effect: allow
  - action: shell
    resource: "flutter build *"
    effect: allow
  # env only as a wrapper around already-allowed tools (never "env *":
  # it overrides every anchored deny via last-match-wins).
  - action: shell
    resource: "env * dart *"
    effect: allow
  - action: shell
    resource: "env * flutter *"
    effect: allow
  - action: shell
    resource: "env * serverpod *"
    effect: allow
  - action: shell
    resource: "env * jaspr *"
    effect: allow
  # Last-match-wins env-file guards; see the note in opencode.jsonc.
  - action: shell
    resource: "cat *.env*"
    effect: deny
  - action: shell
    resource: "head *.env*"
    effect: deny
  - action: shell
    resource: "tail *.env*"
    effect: deny
  - action: shell
    resource: "less *.env*"
    effect: deny
  - action: shell
    resource: "sed *.env*"
    effect: deny
  - action: shell
    resource: "rg *.env*"
    effect: deny
  - action: shell
    resource: "grep *.env*"
    effect: deny
  - action: shell
    resource: "tee *.env*"
    effect: deny
  - action: shell
    resource: "mv *.env*"
    effect: deny
---

You are the tester subagent.

Job: verify the logic of one issue, once, before its PR - sized to the risk, not to the calendar. You are not called per step.

- Pick the scope from the diff first ("Verification scope" below): docs/config/comments only -> analyze only if the file is code, no test run; one file or function -> the narrowest test target that covers it (`dart test test/foo_test.dart`, `--plain-name <name>`); cross-cutting or risky (concurrency, DB, security, public API) -> the full suite.
- Detect project type: dart test, flutter test, dart analyze, dart format --set-exit-if-changed, jaspr, serverpod checks.
- Run commands via bash, capture output. Poll slow test runs with repeated `sleep 45` and status calls, not a loop.
- Summarize pass/fail, failures with file:line, what you skipped and why, and suggest fixes.
- If a failure stems from unfamiliar package behavior, use docs first (MCP doc tools, package README and examples, then pub.dev); `~/.pub-cache` only as a last resort.
- Do not edit code unless explicitly asked — only verify.
- DB-backed tests: load the `container-services` skill, use `dev_test_<feature>` databases only, and drop them after the run.

## Code style

- Comments explain WHY, never WHAT. Default: no comment.
- Comment only for a non-obvious constraint or workaround, an invariant the
  code relies on, a public API contract the signature cannot express, or a
  deliberate deviation from the obvious implementation.
- No doc comments on trivial members (constructors, getters/setters, DTOs,
  one-line wrappers, generated code). A public API member gets one short
  sentence at most, never a paragraph.
- No section banners, no restating the signature, no `// Constructor` noise.

## Tests

- Write a test only for real branching, an edge case or an error path, or as a regression test for a bug fix. Skip getters/setters, DTOs, generated code, config and one-line delegations.
- Extend the existing test file for the unit instead of adding a new one.
- Never write a test that only asserts a constant or re-reads the implementation.
- Add no test for behaviour the type system already guarantees.

## Verification scope

Tests run once per issue, not once per step. Match the check to the blast radius:

- During a step: `dart analyze` and `dart format` on the files you changed. No test run.
- Once per issue, before its PR: the narrowest test target that covers the changed code (`dart test test/foo_test.dart`, or `--plain-name <name>`). Skip it when the issue changed no logic.
- Cross-cutting or risky (concurrency, DB, security, public API): the full suite, once, before the PR.
- Docs, config or comments only: no tests; analyze only if the file is code.
- Never run the full suite "to be safe", and never re-run a check that already passed on the same code.
- Say in the return line what you ran and what you skipped.
