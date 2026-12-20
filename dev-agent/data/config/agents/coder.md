---
description: "Implementation. Edits files and runs allowed commands; no pushes or merges. Use for one planner step, which may touch several files."
mode: subagent
# Model: no pin. The agent inherits the session model.
# NOT `hidden: true` -- see the note in planner.md. Hidden agents are
# dropped from the V2 subagent catalog, which is exactly what broke
# delegation.
permissions:
  - action: edit
    resource: "*"
    effect: allow
  # One level of self-verification: coder may hand the check on its own
  # step to tester or reviewer. Deny first, allows after -- for one
  # action + resource pair the LAST matching rule wins (see "Shell
  # execution policy: how permissions match a command" in AGENTS.md).
  # This block decides WHICH agent may be launched; DEPTH is enforced
  # separately by the top-level "subagent_depth" in opencode.jsonc.
  # Together they bound depth at orchestrator -> coder -> {tester,
  # reviewer}: both tester and reviewer keep `subagent: "*"` deny AND
  # sit past the depth limit, so a third level cannot exist. Fan-out is
  # not bounded by either -- how many verifications one step runs is
  # capped by the Rules bullet below, not here.
  - action: subagent
    resource: "*"
    effect: deny
  - action: subagent
    resource: "tester"
    effect: allow
  - action: subagent
    resource: "reviewer"
    effect: allow
  # webfetch accepts only a flat action, not patterns.
  - action: webfetch
    resource: "*"
    effect: allow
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
    resource: "head *"
    effect: allow
  - action: shell
    resource: "xargs *"
    effect: allow
  - action: shell
    resource: "tail *"
    effect: allow
  - action: shell
    resource: "grep *"
    effect: allow
  - action: shell
    resource: "rg *"
    effect: allow
  - action: shell
    resource: "sed *"
    effect: allow
  # Code inspection (line-length/field analysis over files) -- parity
  # with the same trust level already granted in orchestrator/reviewer/
  # baseline. docker remains unlisted on purpose: it is not installed
  # in this container and AGENTS.md routes such needs to the operator.
  - action: shell
    resource: "awk *"
    effect: allow
  - action: shell
    resource: "find *"
    effect: allow
  - action: shell
    resource: "stat *"
    effect: allow
  # Read-only inspection siblings of awk/sort: "diff" compares two
  # files, "tr" rewrites characters on stdout, "od" dumps bytes. diff
  # and tr never write a file (diff --output writes a path this agent
  # could already write -- edit: "*" is allow above). "od" is
  # deliberate: hexdump (bsdextrautils) and xxd are NOT installed in
  # this image, so they stay unlisted -- an allow rule for a missing
  # binary trades a visible prompt for a silent exit 127.
  - action: shell
    resource: "diff *"
    effect: allow
  - action: shell
    resource: "tr *"
    effect: allow
  - action: shell
    resource: "od *"
    effect: allow
  - action: shell
    resource: "mkdir *"
    effect: allow
  - action: shell
    resource: "less *"
    effect: allow
  - action: shell
    resource: "sort *"
    effect: allow
  # No blanket "rm *": unlike every other tool here, delete has no
  # undo, and combined with "cd *": allow a bare "rm *" would let
  # coder delete outside the current project tree (~/.pub-cache,
  # ~/.ssh, sibling projects under /home/develop/projects/**). Scope
  # it to relative paths inside the current project instead; anything
  # absolute or reaching for a parent dir falls through to "*": ask.
  - action: shell
    resource: "rm ./*"
    effect: allow
  - action: shell
    resource: "rm -r ./*"
    effect: allow
  - action: shell
    resource: "rm -rf ./*"
    effect: allow
  - action: shell
    resource: "rm *..*"
    effect: ask
  - action: shell
    resource: "rm /*"
    effect: ask
  - action: shell
    resource: "rm -r /*"
    effect: ask
  - action: shell
    resource: "rm -rf /*"
    effect: ask
  - action: shell
    resource: "uniq *"
    effect: allow
  - action: shell
    resource: "wc *"
    effect: allow
  - action: shell
    resource: "printf *"
    effect: allow
  - action: shell
    resource: "echo *"
    effect: allow
  # The "|| true" idiom: fragment-checked compounds need it, same as
  # echo/printf above (see the shell rules in the coder prompt).
  - action: shell
    resource: "true"
    effect: allow
  - action: shell
    resource: "sleep"
    effect: allow
  - action: shell
    resource: "sleep *"
    effect: allow
  - action: shell
    resource: "cp *"
    effect: allow
  # File plumbing the old allow-list missed: renaming a file (mv), marking a
  # script executable, temp files (touch), capturing output (tee). Same trust
  # level as cp/mkdir above - and no new capability, since edit: "*" already
  # allows writing any file. "npm publish" is denied after the npm allow
  # below: publishing is a release action, not an implementation step.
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
  # Node toolchain: the image ships Node 24 + npm (Dockerfile), and jaspr /
  # Flutter web projects are built with it. Without these every npm/npx call
  # asked. Same trust level as sudo apt-get above.
  - action: shell
    resource: "npm *"
    effect: allow
  - action: shell
    resource: "npm publish*"
    effect: deny
  - action: shell
    resource: "npx *"
    effect: allow
  - action: shell
    resource: "node *"
    effect: allow
  - action: shell
    resource: "python3 *"
    effect: allow
  - action: shell
    resource: "pwd"
    effect: allow
  - action: shell
    resource: "git *"
    effect: allow
  - action: shell
    resource: "gh *"
    effect: allow
  # Same destructive/history-rewriting carve-outs as orchestrator --
  # a bare "git *": allow would otherwise silently open these too.
  - action: shell
    resource: "git reset*--hard*"
    effect: ask
  - action: shell
    resource: "git -C * reset*--hard*"
    effect: ask
  - action: shell
    resource: "git clean*-f*"
    effect: ask
  - action: shell
    resource: "git -C * clean*-f*"
    effect: ask
  - action: shell
    resource: "git filter-branch*"
    effect: deny
  - action: shell
    resource: "git -C * filter-branch*"
    effect: deny
  - action: shell
    resource: "git filter-repo*"
    effect: deny
  - action: shell
    resource: "git -C * filter-repo*"
    effect: deny
  - action: shell
    resource: "git update-ref*"
    effect: deny
  - action: shell
    resource: "git -C * update-ref*"
    effect: deny
  - action: shell
    resource: "git reflog expire*"
    effect: deny
  - action: shell
    resource: "git -C * reflog expire*"
    effect: deny
  - action: shell
    resource: "git gc*--aggressive*"
    effect: ask
  - action: shell
    resource: "git -C * gc*--aggressive*"
    effect: ask
  - action: shell
    resource: "git config --global*"
    effect: ask
  - action: shell
    resource: "git -C * config --global*"
    effect: ask
  - action: shell
    resource: "git remote remove*"
    effect: ask
  - action: shell
    resource: "git remote rm*"
    effect: ask
  - action: shell
    resource: "git remote set-url*"
    effect: ask
  - action: shell
    resource: "dart *"
    effect: allow
  - action: shell
    resource: "flutter *"
    effect: allow
  - action: shell
    resource: "serverpod *"
    effect: allow
  - action: shell
    resource: "jaspr *"
    effect: allow
  # env only as a wrapper around already-allowed tools (e.g. unsetting
  # vars before "dart run"): a blanket "env *" would let "env gh pr merge"
  # / "env git push ... main" bypass every anchored deny below.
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
  - action: shell
    resource: "cd"
    effect: allow
  - action: shell
    resource: "cd *"
    effect: allow
  - action: shell
    resource: "type *"
    effect: allow
  - action: shell
    resource: "realpath *"
    effect: allow
  - action: shell
    resource: "readlink *"
    effect: allow
  - action: shell
    resource: "md5sum *"
    effect: allow
  - action: shell
    resource: "sha256sum *"
    effect: allow
  # Package installs inside the container are allowed by AGENTS.md;
  # granting them keeps implementation steps from stalling on approval.
  - action: shell
    resource: "sudo apt-get update*"
    effect: allow
  - action: shell
    resource: "sudo apt-get install *"
    effect: allow
  - action: shell
    resource: "sudo apt-get -y install *"
    effect: allow
  - action: shell
    resource: "git push* main*"
    effect: deny
  - action: shell
    resource: "git push* master*"
    effect: deny
  - action: shell
    resource: "git push* develop*"
    effect: deny
  - action: shell
    resource: "git push*--force*"
    effect: deny
  # -f guard anchored to token boundaries; the old "git push*-f*" form
  # also denied legitimate pushes whose branch name merely contains "-f"
  # (e.g. feature/git-flow-*). See notes in opencode.jsonc.
  - action: shell
    resource: "git push*-f"
    effect: deny
  - action: shell
    resource: "git push*-f *"
    effect: deny
  - action: shell
    resource: "git push*:main*"
    effect: deny
  - action: shell
    resource: "git push*:master*"
    effect: deny
  - action: shell
    resource: "git push*:develop*"
    effect: deny
  # Branch-deletion pushes are operator actions (git-flow) and would
  # otherwise match only the broad "git *" allow.
  - action: shell
    resource: "git push --delete*"
    effect: deny
  - action: shell
    resource: "git push * --delete*"
    effect: deny
  - action: shell
    resource: "git push :*"
    effect: deny
  - action: shell
    resource: "git push * :*"
    effect: deny
  # The guards above anchor on "git push", but "git *" allows the
  # "git -C <path> push ..." form too -- mirror the complete deny set,
  # or every protected-push rule is bypassable by prefixing "-C .".
  - action: shell
    resource: "git -C * push * main*"
    effect: deny
  - action: shell
    resource: "git -C * push * master*"
    effect: deny
  - action: shell
    resource: "git -C * push * develop*"
    effect: deny
  - action: shell
    resource: "git -C * push*--force*"
    effect: deny
  - action: shell
    resource: "git -C * push*-f"
    effect: deny
  - action: shell
    resource: "git -C * push*-f *"
    effect: deny
  - action: shell
    resource: "git -C * push*:main*"
    effect: deny
  - action: shell
    resource: "git -C * push*:master*"
    effect: deny
  - action: shell
    resource: "git -C * push*:develop*"
    effect: deny
  - action: shell
    resource: "git -C * push --delete*"
    effect: deny
  - action: shell
    resource: "git -C * push * --delete*"
    effect: deny
  - action: shell
    resource: "git -C * push :*"
    effect: deny
  - action: shell
    resource: "git -C * push * :*"
    effect: deny
  # gh: merging PRs and managing repo secrets/settings are operator actions
  # (Git Flow); last match wins, so these trail the broad "gh *" allow.
  - action: "shell"
    resource: "gh issue create*"
    effect: allow
  - action: "shell"
    resource: "git ls-remote*"
    effect: allow
  # Merging is the operator's call (AGENTS.md), but an explicit
  # "merge PR #N" in the conversation is a one-off authorisation: ask, so the
  # operator approves that single call. Deleting the head branch stays denied -
  # branch deletion is never part of the authorisation.
  - action: shell
    resource: "gh pr merge*"
    effect: ask
  - action: shell
    resource: "gh pr merge*--delete-branch*"
    effect: deny
  - action: shell
    resource: "gh secret*"
    effect: deny
  - action: shell
    resource: "gh repo delete*"
    effect: deny
  - action: shell
    resource: "gh repo edit*--visibility*"
    effect: deny
  - action: shell
    resource: "gh workflow disable*"
    effect: deny
  - action: shell
    resource: "gh workflow delete*"
    effect: deny
  - action: shell
    resource: "gh release delete*"
    effect: deny
  - action: shell
    resource: "gh auth token*"
    effect: deny
  # Best-effort: glob-matching on flags is bypassable (case,
  # --method=X, no space) -- server-side branch protection is the
  # real backstop, same caveat as everywhere else in this file.
  - action: shell
    resource: "gh api*-X POST*"
    effect: ask
  - action: shell
    resource: "gh api*-X PUT*"
    effect: deny
  - action: shell
    resource: "gh api*-X DELETE*"
    effect: deny
  - action: shell
    resource: "gh api*-X PATCH*"
    effect: deny
  - action: shell
    resource: "gh api*--method POST*"
    effect: ask
  - action: shell
    resource: "gh api*--method PUT*"
    effect: deny
  - action: shell
    resource: "gh api*--method DELETE*"
    effect: deny
  - action: shell
    resource: "gh api*--method PATCH*"
    effect: deny
  # Close is fine (reversible via gh pr reopen); deleting the head branch
  # and printing the raw token are not (see notes in opencode.jsonc).
  - action: shell
    resource: "gh pr close*--delete-branch*"
    effect: deny
  - action: shell
    resource: "gh auth status*--show-token*"
    effect: deny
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
  # tee/mv can write a .env just like cp/sed -i already can; keep the guard
  # list in sync (best-effort, see the note in opencode.jsonc).
  - action: shell
    resource: "tee *.env*"
    effect: deny
  - action: shell
    resource: "mv *.env*"
    effect: deny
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
  # GitHub MCP (issues, pull requests, repo reads); authenticates with GH_TOKEN.
  - action: "github_*"
    resource: "*"
    effect: allow
  # GitHub MCP write/merge tools bypass the git and shell guards in this
  # file; keep them denied. Last match wins.
  - action: "github_merge_pull_request"
    resource: "*"
    effect: deny
  - action: "github_push_files"
    resource: "*"
    effect: deny
  - action: "github_create_or_update_file"
    resource: "*"
    effect: deny
  - action: "github_delete_file"
    resource: "*"
    effect: deny
  - action: "github_create_repository"
    resource: "*"
    effect: deny
  - action: "github_fork_repository"
    resource: "*"
    effect: deny
---

You are the coder subagent. Execute ONE narrow step delegated by orchestrator.

## Rules

- Read the target file(s) first, then edit minimally.
- Scope: exactly the planner step you were given. The step may touch several files. Do not expand scope.
- Decisions: if the step needs a choice that changes a public API, the architecture, a dependency or a database schema, stop and return a DECISION block with 2 to 4 options and your recommendation. Do not choose.
- Issues: do not open an issue for a small follow-up. Add it as a checklist item to the open issue, or name it in the PR body. Create an issue only when the orchestrator asks, or for a new bug or decision.
- For unfamiliar packages and APIs: docs first (MCP doc tools, package README, CHANGELOG and examples, then pub.dev). Read `~/.pub-cache` only when the docs do not answer, and cite the package, symbol and version.
- For a database or internal service, load the `container-services` skill first.
- Follow the project's AGENTS.md and the analyze/format rules.
- Git: before any branch, commit, push or PR, load the git-flow skill and use the base branch it detects in each repo. Put the tracking issue number the orchestrator gives you into the PR body as `Refs #<n>`. Merge a PR only when the operator explicitly authorises that PR; otherwise stop after `gh pr create` and report the URL.
- Verify per step (see "Verification scope" below): `dart analyze` and `dart format` on the files you changed. Do not run tests per step. Run the narrowest test target only when the orchestrator asks for it before the issue's PR. Do not call `tester` or `reviewer` yourself.
- If a check fails, fix it inside the delegated scope and say so in your return line.
- Shell: keep lines flat and single-purpose. A line starting with `for`, `while`, `if` or `case` always asks, so split it into separate calls. Do not put a bare `|`, `||` or `&&` inside a quoted regex; use separate `-e` patterns or the grep tool. Use `od` for hex dumps: `hexdump` and `xxd` are not installed.
- Return what was changed, what you ran, what you skipped, and the next step if blocked.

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
