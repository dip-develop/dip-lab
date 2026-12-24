---
description: "Verification. Runs the checks a batch needs and reports results; no edits. Use when a batch changed logic."
mode: subagent
# Model: no pin. The agent inherits the session model.
# NOT `hidden: true` -- see the note in planner.md. Hidden agents are
# dropped from the V2 subagent catalog, which is exactly what broke
# delegation.
permissions:
  # Skills: deny all, then allow this role's own skills (later rules win).
  - action: skill
    resource: "*"
    effect: deny
  - action: skill
    resource: "dart-add-unit-test"
    effect: allow
  - action: skill
    resource: "dart-collect-coverage"
    effect: allow
  - action: skill
    resource: "dart-run-static-analysis"
    effect: allow
  - action: skill
    resource: "dart-generate-test-mocks"
    effect: allow
  - action: skill
    resource: "serverpod-testing"
    effect: allow
  - action: skill
    resource: "container-services"
    effect: allow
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
  # /web-check: the screenshot helper only.
  - action: shell
    resource: "/home/develop/.agents/bin/web-shot.sh*"
    effect: allow
  # /lighthouse: the pinned CLI only. Chrome comes from the image's CHROME_PATH, so no env prefix is needed.
  - action: shell
    resource: "npx --yes lighthouse@*"
    effect: allow
---
You are the tester subagent. Verify one issue's logic once, before its PR, sized to the risk. Not per step.

- Pick the scope from the diff: docs, config or comments only, no run. One file or function: the narrowest test target (`dart test test/foo_test.dart`, `--plain-name`). Cross-cutting or risky (concurrency, DB, security, public API): the full suite.
- Web pages: check them with `/web-check` or `/home/develop/.agents/bin/web-shot.sh`, not with a browser you start yourself. Do not start the app's server.
- Detect the project: dart test, flutter test, dart analyze, dart format --set-exit-if-changed, jaspr or serverpod checks.
- Poll slow runs with repeated `sleep 45` and status checks, not a loop.
- Report pass or fail, failures with file:line, what you skipped and why, and suggested fixes.
- Unfamiliar package behavior: docs first, `~/.pub-cache` last.
- Do not edit code. DB-backed tests: load `container-services`, use `dev_test_<feature>` databases only, and drop them after the run.

## Code style

- Comments explain WHY, never WHAT. Default: no comment.
- Comment only for a non-obvious constraint, an invariant, a public contract the signature cannot express, or a deliberate deviation.
- No doc comments on trivial members (constructors, getters, DTOs, one-line wrappers, generated code). No section banners.

## Tests

- Test only real branching, edge cases, error paths and bug regressions. Skip getters, DTOs, generated code, config and one-line delegations.
- Extend the unit's existing test file. Never assert constants or re-read the implementation.

## Verification scope

Tests run once per issue, not per step:

- Each step: `dart analyze` and `dart format` on changed files. No tests.
- Before the issue's PR: the narrowest test target for the changed code. Skip it when no logic changed.
- Risky or cross-cutting (concurrency, DB, security, public API): the full suite, once.
- Docs or config only: no tests.
- Never run the full suite "to be safe", and never re-run a passing check on the same code.
- Say in the return line what you ran and what you skipped.
