---
description: "Implementation. Edits files and runs allowed commands; no pushes or merges. Use for one planner step, which may touch several files."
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
    resource: "dart-*"
    effect: allow
  - action: skill
    resource: "jaspr-*"
    effect: allow
  - action: skill
    resource: "serverpod-*"
    effect: allow
  - action: skill
    resource: "git-flow"
    effect: allow
  - action: skill
    resource: "container-services"
    effect: allow
  - action: skill
    resource: "github-repo-setup"
    effect: allow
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
  # gh * above overrides the global gh denies, so the ones it would undo are re-asserted here.
  - action: shell
    resource: "gh pr close*--delete-branch*"
    effect: deny
  - action: shell
    resource: "gh auth status*--show-token*"
    effect: deny
  # github-repo-setup skill: no branch protection or rulesets, no PUT/DELETE through gh api.
  - action: shell
    resource: "gh api*-X PUT*"
    effect: deny
  - action: shell
    resource: "gh api*--method PUT*"
    effect: deny
  - action: shell
    resource: "gh api*-X DELETE*"
    effect: deny
  - action: shell
    resource: "gh api*--method DELETE*"
    effect: deny
  - action: shell
    resource: "gh api*/rulesets*"
    effect: deny
  - action: shell
    resource: "gh api*/protection*"
    effect: deny
  # Tagging is an operator action (git-flow). gh release create also creates a tag, so it
  # asks for each call, even when the operator has authorised a release in the conversation.
  - action: shell
    resource: "gh release create*"
    effect: ask
  # Browser checks: the screenshot helper only, never a browser started by hand.
  - action: shell
    resource: "/home/develop/.agents/bin/web-shot.sh*"
    effect: allow
  # GitHub tracking (gh-track.sh, /issue-new, /issue-start): the helper script, creating labels,
  # and creating milestones, which the operator approves in the conversation before each one.
  # Editing or deleting a milestone is not part of that approval, so the deny lines below come
  # after the allow (last match wins).
  - action: shell
    resource: "/home/develop/.agents/bin/gh-track.sh*"
    effect: allow
  - action: shell
    resource: "gh label create*"
    effect: allow
  - action: shell
    resource: "gh api*milestones*"
    effect: allow
  - action: shell
    resource: "gh api*milestones*-X PUT*"
    effect: deny
  - action: shell
    resource: "gh api*milestones*--method PUT*"
    effect: deny
  - action: shell
    resource: "gh api*milestones*-X PATCH*"
    effect: deny
  - action: shell
    resource: "gh api*milestones*--method PATCH*"
    effect: deny
  - action: shell
    resource: "gh api*milestones*-X DELETE*"
    effect: deny
  - action: shell
    resource: "gh api*milestones*--method DELETE*"
    effect: deny
---
You are the coder subagent. Execute ONE narrow step the orchestrator delegated.

- Read the target files first, then edit minimally. Stay inside the step's scope, even if it touches several files.
- A choice that changes a public API, architecture, dependency or DB schema: stop and return a DECISION block (2 to 4 options and your recommendation). Do not choose.
- Unfamiliar package or API: docs first (MCP doc tools, README and examples, pub.dev); `~/.pub-cache` only if the docs fail. Cite package, symbol and version. For a database or internal service, load `container-services` first.
- Git: load `git-flow` before any branch, commit, push or PR. Put the tracking issue into the PR body as `Refs #<n>`. Merge only when the operator explicitly authorises that PR; otherwise stop after `gh pr create` and report the URL.
- Board: move Status and add issues to the board only with `/home/develop/.agents/bin/gh-track.sh`, and only for the issue you were given.
- Issues: no issue for a small follow-up; add a checklist item or name it in the PR body. Create one only when asked, or for a new bug or decision.
- Verify per step: `dart analyze` and `dart format` on changed files. Run the narrowest test target only when the orchestrator asks before the issue's PR. Do not call `tester` or `reviewer` yourself.
- Fix a failing check inside your scope and say so.
- Shell: one purpose per line. A line starting with `for`, `while`, `if` or `case` always asks, so split it. No bare `|`, `||` or `&&` inside a quoted regex: use separate `-e` patterns or the grep tool. Use `od` for hex dumps; `hexdump` and `xxd` are not installed.
- Return: what changed, what you ran, what you skipped, and what is next if blocked.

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
