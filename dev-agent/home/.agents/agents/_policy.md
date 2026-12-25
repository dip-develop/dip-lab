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
