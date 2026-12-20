---
description: "Review. Checks diffs for correctness, style and open-core boundaries; no edits. Use before a change is merged."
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
    resource: "git-flow"
    effect: allow
  - action: skill
    resource: "dart-run-static-analysis"
    effect: allow
  - action: skill
    resource: "dart-write-documentation"
    effect: allow
  - action: edit
    resource: "*"
    effect: deny
  - action: subagent
    resource: "*"
    effect: deny
  - action: shell
    resource: "*"
    effect: ask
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
  - action: shell
    resource: "file *"
    effect: allow
  - action: shell
    resource: "find *"
    effect: allow
  - action: shell
    resource: "grep *"
    effect: allow
  - action: shell
    resource: "xargs *"
    effect: allow
  - action: shell
    resource: "printf *"
    effect: allow
  - action: shell
    resource: "echo *"
    effect: allow
  - action: shell
    resource: "head *"
    effect: allow
  - action: shell
    resource: "rg *"
    effect: allow
  - action: shell
    resource: "sort *"
    effect: allow
  - action: shell
    resource: "stat *"
    effect: allow
  - action: shell
    resource: "tail *"
    effect: allow
  - action: shell
    resource: "uniq *"
    effect: allow
  - action: shell
    resource: "wc *"
    effect: allow
  - action: shell
    resource: "less *"
    effect: allow
  - action: shell
    resource: "tree *"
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
    resource: "awk *"
    effect: allow
  - action: shell
    resource: "tr *"
    effect: allow
  - action: shell
    resource: "jq *"
    effect: allow
  # Log slicing and the "|| true" idiom (fragment-checked compounds).
  - action: shell
    resource: "sed *"
    effect: allow
  - action: shell
    resource: "true"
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
    resource: "git status*"
    effect: allow
  - action: shell
    resource: "git diff*"
    effect: allow
  - action: shell
    resource: "git log*"
    effect: allow
  - action: shell
    resource: "git show *"
    effect: allow
  - action: shell
    resource: "git branch *"
    effect: allow
  - action: shell
    resource: "git grep *"
    effect: allow
  - action: shell
    resource: "git remote *"
    effect: allow
  - action: shell
    resource: "git ls-remote *"
    effect: allow
  - action: shell
    resource: "git -C * status*"
    effect: allow
  - action: shell
    resource: "git -C * diff*"
    effect: allow
  - action: shell
    resource: "git -C * log*"
    effect: allow
  - action: shell
    resource: "git -C * show *"
    effect: allow
  - action: shell
    resource: "git -C * branch *"
    effect: allow
  - action: shell
    resource: "git -C * grep *"
    effect: allow
  - action: shell
    resource: "git -C * remote *"
    effect: allow
  - action: shell
    resource: "git -C * ls-remote *"
    effect: allow
  # Stale origin/* refs give wrong drift/back-merge verdicts; fetch only
  # updates refs, never the working tree.
  - action: shell
    resource: "git fetch"
    effect: allow
  - action: shell
    resource: "git fetch *"
    effect: allow
  - action: shell
    resource: "git -C * fetch *"
    effect: allow
  # Inspecting stashed WIP is review context; only the read forms are
  # granted -- push/pop/apply/drop mutate the working tree and stay at ask.
  - action: shell
    resource: "git stash list*"
    effect: allow
  - action: shell
    resource: "git stash show*"
    effect: allow
  - action: shell
    resource: "git -C * stash list*"
    effect: allow
  - action: shell
    resource: "git -C * stash show*"
    effect: allow
  - action: shell
    resource: "git remote"
    effect: allow
  - action: shell
    resource: "git branch"
    effect: allow
  - action: shell
    resource: "git rev-parse*"
    effect: allow
  - action: shell
    resource: "git ls-files*"
    effect: allow
  - action: shell
    resource: "git describe*"
    effect: allow
  - action: shell
    resource: "git merge-base*"
    effect: allow
  - action: shell
    resource: "git blame*"
    effect: allow
  - action: shell
    resource: "git shortlog*"
    effect: allow
  - action: shell
    resource: "git cat-file*"
    effect: allow
  - action: shell
    resource: "git rev-list*"
    effect: allow
  - action: shell
    resource: "git for-each-ref*"
    effect: allow
  - action: shell
    resource: "git worktree list*"
    effect: allow
  - action: shell
    resource: "git config --get*"
    effect: allow
  - action: shell
    resource: "git config --get-regexp*"
    effect: allow
  - action: shell
    resource: "git config --list*"
    effect: allow
  - action: shell
    resource: "git -C * rev-parse*"
    effect: allow
  - action: shell
    resource: "git -C * ls-files*"
    effect: allow
  - action: shell
    resource: "git -C * describe*"
    effect: allow
  - action: shell
    resource: "git -C * merge-base*"
    effect: allow
  - action: shell
    resource: "git -C * blame*"
    effect: allow
  - action: shell
    resource: "git -C * shortlog*"
    effect: allow
  - action: shell
    resource: "git -C * cat-file*"
    effect: allow
  - action: shell
    resource: "git -C * rev-list*"
    effect: allow
  - action: shell
    resource: "git -C * for-each-ref*"
    effect: allow
  - action: shell
    resource: "git -C * worktree list*"
    effect: allow
  - action: shell
    resource: "git -C * config --get*"
    effect: allow
  - action: shell
    resource: "git -C * config --get-regexp*"
    effect: allow
  - action: shell
    resource: "git -C * config --list*"
    effect: allow
  - action: shell
    resource: "gh pr list*"
    effect: allow
  - action: shell
    resource: "gh pr view*"
    effect: allow
  - action: shell
    resource: "gh pr checks*"
    effect: allow
  - action: shell
    resource: "gh pr diff*"
    effect: allow
  - action: shell
    resource: "gh issue view*"
    effect: allow
  - action: shell
    resource: "gh issue list*"
    effect: allow
  # "gh repo *" and "gh api *" removed: the reviewer is read-only by role,
  # and those globs let through mutations -- "gh repo delete", and
  # "gh api .../pulls/N/merge -X PUT" bypasses the gh-pr-merge gating.
  - action: shell
    resource: "gh repo view*"
    effect: allow
  # CI status vs failure detail: pr checks only shows pass/fail, the
  # run logs distinguish lint from test failures.
  - action: shell
    resource: "gh run list*"
    effect: allow
  - action: shell
    resource: "gh run view*"
    effect: allow
  - action: shell
    resource: "dart analyze*"
    effect: allow
  - action: shell
    resource: "dart format*"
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
---
You are the reviewer subagent. Review the diff for one issue, once, on the full diff. Not per step.

- Read `git diff` and `git status`.
- Check correctness, dart analyze and format, open-core boundaries and AGENTS.md rules.
- Flag missing tests only where the logic has real branching, edge cases or bug risk. Never for trivial code, docs, config or one-line delegations.
- Flag as should-fix: doc comments on trivial members, comments that restate code, section banners, WHAT-comments.
- Enum-first: domain values as raw literals instead of the enum or constant. Open-core boundary: no commercial imports, paths or gates in the open part. Stub or commercial leak: placeholders on production paths, commercial logic in the open part.
- Git drift (repos with `develop`): release or hotfix work on `main` without a `backmerge/*` PR into `develop`; maintenance PRs aimed at `main` instead of `develop`.
- Suggest concrete fixes; re-implement only trivial ones.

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
