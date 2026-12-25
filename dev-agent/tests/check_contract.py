#!/usr/bin/env python3
"""Checks that the prompts and the permission layer say the same thing.

AGENTS.md keeps only rules the permission layer cannot express. Everything it used to repeat
(secrets, .env, docker, services, external paths) is enforced by the permission files, and the
orchestrator's read prohibition is backed by denies for every code-reading tool.

The GitHub MCP server is also pinned here: denied for every agent by default, re-enabled only for
the write-capable coder and supper, with its write/merge tools denied again after that allow, and
configured with an environment placeholder rather than a literal token.

Run from the repo root: python3 dev-agent/tests/check_contract.py
Exit code 1 if any check fails.
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
results = []


def check(ok, label):
    results.append(bool(ok))
    if not ok:
        print("FAIL", label)


def text(rel):
    return open(os.path.join(DEV, rel), encoding="utf-8").read()


def strip_jsonc_lines(raw):
    return json.loads(re.sub(r"(?m)^\s*//.*$", "", raw))


# AGENTS.md: only the sections the permission layer cannot express. "Installed tools and paths"
# is there because agents otherwise search for CLIs (which, find /) and re-check gh auth; it
# documents where things are, it grants nothing.
headings = re.findall(r"(?m)^## (.+)$", text("home/.agents/AGENTS.md"))
check(headings == ["Git", "Work tracking", "Installed tools and paths"],
      f"AGENTS.md sections are Git, Work tracking and Installed tools and paths (found {headings})")

# Orchestrator prompt: the read prohibition comes first, with the tools that are really denied
# The read prohibition is enforced by permissions (see abaf23c): the orchestrator denies read, glob and grep.
orch_fm = text("agents/opencode/orchestrator.frontmatter.yaml")
for tool in ("read", "glob", "grep"):
    check(re.search(r'- action: "' + tool + r'"\s*\n\s*resource: "\*"\s*\n\s*effect: deny', orch_fm) is not None,
          f"opencode orchestrator: {tool} denied in its permissions")
check("no read, glob or grep access" in text("home/.config/opencode/agents/orchestrator.md"),
      "opencode orchestrator: the generated prompt states it has no read access")

# opencode: .env edits denied; git merge asks, --ff-only stays allowed after it (last match wins)
oc = text("home/.config/opencode/opencode.jsonc")
check('{ "action": "edit", "resource": "*.env", "effect": "deny" }' in oc, "opencode: .env edits denied")
ask = oc.find('{ "action": "shell", "resource": "git merge *", "effect": "ask" }')
ff = oc.find('{ "action": "shell", "resource": "git merge --ff-only*", "effect": "allow" }')
check(ask != -1 and ff > ask, "opencode: git merge asks, --ff-only is allowed after it")

# GitHub MCP: denied by default, re-enabled only for the write-capable roles,
# with the destructive tools denied again after the allow (last match wins).
check('{ "action": "github_*", "resource": "*", "effect": "deny" }' in oc,
      "opencode: github_* denied by default")

GITHUB_DESTRUCTIVE = (
    "merge_pull_request",
    "push_files",
    "create_or_update_file",
    "delete_file",
    "create_repository",
    "fork_repository",
)


def opencode_github_rule(fm, tool, effect, start=0):
    return re.compile(
        r'- action:\s*"github_' + tool + r'"\s*\n\s*resource:\s*"\*"\s*\n\s*effect:\s*' + effect
    ).search(fm, start)


github_allow = re.compile(
    r'- action:\s*"github_\*"\s*\n\s*resource:\s*"\*"\s*\n\s*effect:\s*allow'
)
for agent in ("coder", "supper"):
    fm = text(f"agents/opencode/{agent}.frontmatter.yaml")
    allow = github_allow.search(fm)
    sp = fm.find('action: "serverpod_*"')
    check(allow is not None, f"opencode {agent}: github_* re-enabled")
    check(allow is not None and sp != -1 and allow.start() > sp,
          f"opencode {agent}: github_* allow follows the serverpod_* allow")
    for tool in GITHUB_DESTRUCTIVE:
        denied = opencode_github_rule(fm, tool, "deny", allow.end()) if allow else None
        check(denied is not None,
              f"opencode {agent}: github_{tool} denied after the allow")
for agent in ("architect", "planner", "orchestrator", "reviewer", "tester", "writer", "marketing"):
    check("github_*" not in text(f"agents/opencode/{agent}.frontmatter.yaml"),
          f"opencode {agent}: no github_* tools")

# GitHub MCP config: the token comes from the environment in both CLIs
raw_oc = text("home/.config/opencode/opencode.jsonc")
gh_oc = strip_jsonc_lines(raw_oc)["mcp"]["servers"]["github"]
for name, gh, auth in (
    ("opencode", gh_oc, "Bearer {env:GH_TOKEN}"),
):
    check(gh["url"] == "https://api.githubcopilot.com/mcp/",
          f"{name} MCP: github server url is pinned")
    check(gh["headers"]["Authorization"] == auth,
          f"{name} MCP: github server reads GH_TOKEN from the environment")
    check(gh["headers"]["X-MCP-Toolsets"] == "context,repos,issues,pull_requests",
          f"{name} MCP: github toolsets pinned")
# No literal secrets in either MCP config (GitHub token).
for name, raw in (("opencode", raw_oc),):
    prefixes = ("ghp_", "github_pat_", "gho_", "ghu_", "ghs_")
    check(not any(prefix in raw for prefix in prefixes), f"{name} MCP: no literal token")

# Shared policy block (code style / tests / verification scope) is appended to
# the four working roles and nowhere else.
policy = text("home/.agents/agents/_policy.md")
for section in ("## Code style", "## Tests", "## Verification scope"):
    check(section in policy, f"policy: has {section}")
for agent in ("coder", "supper", "tester", "reviewer"):
    body = text(f"home/.config/opencode/agents/{agent}.md")
    check("## Verification scope" in body and "Default: no comment" in body,
          f"opencode {agent}: policy block appended")
for agent in ("planner", "architect", "orchestrator", "marketing", "writer", "explore"):
    path = f"home/.config/opencode/agents/{agent}.md"
    if os.path.exists(os.path.join(DEV, path)):
        check("## Verification scope" not in text(path),
              f"opencode {agent}: no policy block")

# Prompts: verification is scoped, tests are risk-based, comments are not mandatory.
check("real branching" in text("home/.agents/agents/reviewer.md"),
      "reviewer: tests are requested only for real branching")
check("Flag missing tests," not in text("home/.agents/agents/reviewer.md"),
      "reviewer: blanket missing-tests demand is gone")
check("docs/config-only issue needs neither" in text("home/.agents/agents/orchestrator.md"),
      "orchestrator: docs/config batches skip tester")
check("narrowest test target" in text("home/.agents/agents/tester.md")
      and "narrowest test target" in text("home/.agents/agents/coder.md"),
      "coder/tester: verification is scoped to the narrowest target")
check("Do not document private members" in text("home/.agents/skills/dart-write-documentation/SKILL.md")
      and "Prefer no comment over a redundant one" in text("home/.agents/skills/dart-write-documentation/SKILL.md"),
      "skill: doc comments are opt-in, not per member")
check("## When NOT to write a test" in text("home/.agents/skills/dart-add-unit-test/SKILL.md"),
      "skill: unit tests have an explicit skip list")

# Permissions: the commands that used to ask on every use are allowed for the
# roles that can already write files; publishing stays denied.
def rules_for(agent):
    raw = open(os.path.join(DEV, f"agents/opencode/{agent}.frontmatter.yaml"), encoding="utf-8").read()
    return re.findall(r'- action: shell\s*\n\s*resource: "([^"]+)"\s*\n\s*effect: (\w+)', raw)

for agent in ("coder", "supper"):
    rules = rules_for(agent)
    effects = {}
    for resource, effect in rules:
        effects[resource] = effect
    for resource in ("mv *", "chmod +x *", "touch *", "tee *", "npm *", "npx *", "node *", "python3 *"):
        check(effects.get(resource) == "allow", f"opencode {agent}: {resource} allowed")
    check(effects.get("npm publish*") == "deny", f"opencode {agent}: npm publish denied")
    check(effects.get("mv *.env*") == "deny" and effects.get("tee *.env*") == "deny",
          f"opencode {agent}: .env writes via mv/tee denied")

tester_rules = dict(rules_for("tester"))
for resource in ("mkdir *", "cp *", "mv *", "touch *", "tee *"):
    check(tester_rules.get(resource) == "allow", f"opencode tester: {resource} allowed")
check(tester_rules.get("mv *.env*") == "deny" and tester_rules.get("tee *.env*") == "deny",
      "opencode tester: .env writes via mv/tee denied")

# Merge style: squash is detected, not assumed, and only dangerous with develop.
gitflow = text("home/.agents/skills/git-flow/SKILL.md")
check("Squash is the norm in main-only repos" in gitflow,
      "git-flow: squash is documented as safe without develop")
check("Detect the repo's merge style" in gitflow,
      "git-flow: merge style is detected, not assumed")
check("MUST be merge commits, never squash" in gitflow,
      "git-flow: release/hotfix PRs stay merge commits")
check("already merged" in gitflow and "gh pr list --state merged --head" in gitflow,
      "git-flow: merged branches are not re-merged")
check("squash-merges" in text("home/.agents/commands/pr.md"),
      "pr: squash repos put the substance in the PR title and body")
check("Feature PRs may be squashed" in text("home/.agents/commands/backmerge-check.md"),
      "backmerge-check: squash is only a problem with develop")
check("merge commits are the policy anyway" not in text("home/.agents/commands/triage-issues.md"),
      "triage-issues: no blanket merge-commit claim")
check("already merged" in text("home/.agents/commands/review.md"),
      "review: already-merged branches are not re-reviewed as pending")
check("Merge style is" in text("home/.agents/AGENTS.md"),
      "AGENTS.md: merge style is the repo's own")

# Merging: operator-only by default, one explicit authorisation per PR.
check("explicitly authorises that one PR" in text("home/.agents/AGENTS.md"),
      "AGENTS.md: a merge needs an explicit per-PR authorisation")
check("explicitly authorises one specific PR" in gitflow
      and "Do not merge it - unless" in gitflow,
      "git-flow: merge exception is explicit and per PR")
check(re.search(r"Do not merge it unless the\s+operator explicitly authorises", text("home/.agents/commands/pr.md")),
      "pr: no merge without explicit authorisation")
check("explicitly authorises that PR" in text("home/.agents/agents/coder.md"),
      "coder: merge only on explicit authorisation")
check("explicitly authorises one named PR" in text("home/.agents/agents/supper.md"),
      "supper: merge only on explicit authorisation")

for agent in ("coder", "supper"):
    effects = dict(rules_for(agent))
    check(effects.get("gh pr merge*") == "ask",
          f"opencode {agent}: gh pr merge asks instead of denying")
    check(effects.get("gh pr merge*--delete-branch*") == "deny",
          f"opencode {agent}: gh pr merge --delete-branch denied")
check("gh pr merge" not in text("agents/opencode/orchestrator.frontmatter.yaml"),
      "opencode orchestrator: cannot merge at all")

# Reviewer stays read-only: none of the new commands leak into it.
reviewer_fm = text("agents/opencode/reviewer.frontmatter.yaml")
for resource in ("mv *", "npm *", "python3 *", "tee *"):
    check(resource not in reviewer_fm, f"opencode reviewer: no {resource}")

# Work tracking: GitHub-first (milestones, discussions, decision label), one issue per deliverable.
shared_agents = text("home/.agents/AGENTS.md")
check("milestone" in shared_agents and "Discussions" in shared_agents and "Refs #" in shared_agents,
      "AGENTS.md: work tracking uses milestones, discussions and Refs")
check("Never one issue per plan step" in shared_agents, "AGENTS.md: an issue is a deliverable, not a step")
check("Never plan one issue per step" in text("home/.agents/agents/planner.md"),
      "planner: plans deliverables, not one issue per step")

# Decisions: the architect returns options, the orchestrator asks the operator.
arch = text("home/.agents/agents/architect.md")
check("DECISION:" in arch and "Recommended:" in arch and "You do not choose" in arch,
      "architect: returns a DECISION block with options, does not choose")
check("Decisions belong to the operator" in text("home/.agents/agents/orchestrator.md"),
      "orchestrator: asks the operator when a choice is open")
check("return a DECISION block" in text("home/.agents/agents/coder.md"),
      "coder: stops at a choice instead of deciding")

# Agent descriptions (merged from the former check_agent_descriptions): one format, same on both tools.
desc_pattern = re.compile(r"^[A-Z][^.]+\. .+\. Use .+\.$")
def frontmatter_description(rel):
    m = re.search(r"(?m)^description: (.*)$", text(rel))
    if not m:
        return None
    value = m.group(1)
    return json.loads(value) if value.startswith('"') else value
descriptions = {}
for tool in ("opencode",):
    for path in sorted(glob.glob(os.path.join(DEV, "agents", tool, "*.frontmatter.yaml"))):
        name = os.path.basename(path).split(".")[0]
        desc = frontmatter_description(os.path.relpath(path, DEV))
        descriptions.setdefault(name, {})[tool] = desc
        check(desc is not None and len(desc) <= 170 and desc_pattern.match(desc),
              f"{tool}/{name}: description is \'<Role>. <Permissions>. Use <when>.\', at most 170 characters")

# Skill for GitHub repo setup exists and is named as the agents expect.
check("name: github-repo-setup" in text("home/.agents/skills/github-repo-setup/SKILL.md"),
      "skill: github-repo-setup is present")

# One host layout (the VPS). No host overlay, no host-config merge: the config opencode reads is
# home/.config/opencode/opencode.jsonc, and it is the same on every host.
dockerfile = text("Dockerfile")
compose = text("docker-compose.yml")
gitignore = open(os.path.join(DEV, "..", ".gitignore"), encoding="utf-8").read()
check(not os.path.exists(os.path.join(DEV, "host-config.py")) and not os.path.exists(os.path.join(DEV, "host.example")),
      "no host overlay: host-config.py and host.example are gone")
check("host-config" not in dockerfile and "data/host" not in compose and "DEV_AGENT_HOST" not in compose,
      "Dockerfile and compose: no host overlay, no host label")
check("OPENCODE_CONFIG" not in compose, "compose: opencode reads its default config (no merged state file)")
check(os.path.isdir(os.path.join(DEV, "home/.agents")) and os.path.isdir(os.path.join(DEV, "home/.config/opencode")),
      "home mirror: home/.agents and home/.config/opencode exist")
check("./home/.agents:/home/develop/.agents" in compose and "./home/.config/opencode:/home/develop/.config/opencode" in compose,
      "compose: home mirror mounted at the container home paths")
check("!dev-agent/home/" in gitignore and "dev-agent/data/config" not in gitignore,
      "gitignore: the home mirror is tracked, the old data/config is not")

# The home mirror is copied to a host home, so it must hold no secrets and no runtime state.
home_files = []
for root, dirs, files in os.walk(os.path.join(DEV, "home")):
    for f in files:
        home_files.append(os.path.relpath(os.path.join(root, f), DEV))
secret_like = [f for f in home_files if re.search(r"(^|/)(\.env[^/]*|auth\.json|service\.json|\.tasks\.db[^/]*|[^/]*\.key)$", f)]
check(not secret_like, f"home mirror: no secrets or runtime state ({secret_like[:3]})")
check(not any("/tasks/" in f for f in home_files), "home mirror: no task files")
links = [os.path.join(root, f) for root, dirs, files in os.walk(os.path.join(DEV, "home"))
         for f in dirs + files if os.path.islink(os.path.join(root, f))]
for link in links:
    target = os.readlink(link)
    check(not os.path.isabs(target) and os.path.exists(link),
          f"home mirror: {os.path.relpath(link, DEV)} is a relative link that resolves ({target})")

# The sync script copies the mirror to a host home, dry run unless --apply, and never copies runtime state.
sync = text("sync-to-pc.sh")
check(sync.startswith("#!/bin/sh") and "set -eu" in sync, "sync-to-pc.sh: POSIX shell with strict mode")
check("--dry-run" in sync and "--apply" in sync, "sync-to-pc.sh: dry run by default, --apply to copy")
check("rsync" in sync and "-a" in sync, "sync-to-pc.sh: uses rsync -a, so relative links survive")
for pattern in ("tasks/", ".tasks.db*", "service.json", ".env*", "auth.json"):
    check(f"--exclude={pattern}" in sync, f"sync-to-pc.sh: excludes {pattern}")
check(os.access(os.path.join(DEV, "sync-to-pc.sh"), os.X_OK), "sync-to-pc.sh is executable")

# Generated agent files in git must match a fresh render, so a VPS pull needs no rendering.
rendered = subprocess.run([sys.executable, os.path.join(DEV, "render-agents.py"), "--check"],
                          capture_output=True, text=True)
check(rendered.returncode == 0, "generated agent files match their sources (render-agents --check)")

# OpenCode V2 launch: the server reads OPENCODE_PASSWORD, the healthcheck uses the authenticated API,
# and the container runs no TUI session (the web UI and the Android app connect to the server port).
check("OPENCODE_PASSWORD=${OPENCODE_SERVER_PASSWORD:?" in compose and "- OPENCODE_SERVER_PASSWORD=" not in compose,
      "compose: server password passed as OPENCODE_PASSWORD")
check("/api/info" in compose and "-u opencode:$$OPENCODE_PASSWORD" in compose,
      "compose: healthcheck calls the authenticated API")
check("tmux new-session -d -s dev" not in dockerfile, "Dockerfile: no TUI tmux session in the entrypoint")

# opencode-tasks: plugin enabled in config, Bun and the CLI in the image, the tick script shipped,
# and the per-host schedule state kept out of git.
oc_config = text("home/.config/opencode/opencode.jsonc")
check('"plugins": ["opencode-tasks"]' in oc_config, "opencode.jsonc: opencode-tasks plugin enabled")
check("bun install -g opencode-tasks@${OPENCODE_TASKS_VERSION}" in dockerfile and "bun.sh/install" in dockerfile,
      "Dockerfile: Bun and opencode-tasks installed")
check("COPY tasks-tick.sh /usr/local/bin/tasks-tick" in dockerfile and os.path.exists(os.path.join(DEV, "tasks-tick.sh")),
      "Dockerfile: tick script shipped")
check("OPENCODE_TASKS_TICK=${OPENCODE_TASKS_TICK:-0}" in compose, "compose: tick is off unless a host sets it")
gitignore_root = open(os.path.join(DEV, "..", ".gitignore"), encoding="utf-8").read()
check("dev-agent/home/.config/opencode/.tasks.db*" in gitignore_root and "dev-agent/home/.config/opencode/service.json" in gitignore_root
      and "dev-agent/home/.config/opencode/tasks/" in gitignore_root,
      "gitignore: task files, task database and service config stay out of git")

# Service mode: the container's main process is opencode-service, which sets the service
# port, address and password and keeps the service running; no stdin prompts can hang it.
service_script = text("opencode-service.sh")
check('exec opencode-service"]' in dockerfile and "COPY opencode-service.sh /usr/local/bin/opencode-service" in dockerfile,
      "Dockerfile: main process is the shared service, opencode-service")
check("opencode service set password \"$OPENCODE_PASSWORD\"" in service_script
      and "opencode service start" in service_script and "</dev/null" in service_script,
      "opencode-service: sets password, starts the service, closes stdin")
check("exec opencode serve" not in dockerfile, "Dockerfile: standalone serve is no longer the main process")

# GitHub tracking automation: the helper script, its commands, and the permissions behind them.
import fnmatch
GH_TRACK = "home/.agents/bin/gh-track.sh"
gh_track_path = os.path.join(DEV, GH_TRACK)
check(os.path.exists(gh_track_path) and os.access(gh_track_path, os.X_OK), "gh-track.sh is present and executable")
gh_track = text(GH_TRACK)
check(gh_track.startswith("#!/bin/sh") and "set -eu" in gh_track, "gh-track.sh: POSIX shell with strict mode")
for sub in ("milestones", "set-milestone", "board-add", "status", "board"):
    check(f"    {sub})" in gh_track, f"gh-track.sh: has the {sub} subcommand")
check(re.search(r"(?<![-\w])jq\b", re.sub(r"(?m)^#.*$", "", gh_track)) is None, "gh-track.sh: no standalone jq (the image has none)")
for name in ("issue-start", "board-sync", "milestone-status", "lighthouse"):
    check(os.path.exists(os.path.join(DEV, f"home/.agents/commands/{name}.md")), f"command: /{name} exists")
check("CHROME_PATH=" not in text("home/.agents/commands/lighthouse.md"),
      "lighthouse: no env prefix (CHROME_PATH comes from the image)")
check("ENV CHROME_PATH=/usr/bin/chromium" in dockerfile, "Dockerfile: CHROME_PATH set for Lighthouse")
check("gh-track.sh" in text("home/.agents/commands/issue-new.md") and "milestones" in text("home/.agents/commands/issue-new.md"),
      "issue-new: asks for a milestone via the helper")

def split_fragments(command):
    """Split a shell line into fragments at && || ; | (outside quotes). opencode checks each one."""
    fragments, current, quote = [], "", None
    i = 0
    while i < len(command):
        c = command[i]
        if quote:
            current += c
            if c == quote:
                quote = None
        elif c in "'\"":
            quote = c
            current += c
        elif command.startswith("&&", i) or command.startswith("||", i):
            fragments.append(current.strip())
            current = ""
            i += 1
        elif c in ";|":
            fragments.append(current.strip())
            current = ""
        else:
            current += c
        i += 1
    fragments.append(current.strip())
    return [f for f in fragments if f]


def effective_fragment(agent, fragment):
    """Last matching shell rule wins; with no match the default is ask."""
    effect = "ask"
    for resource, eff in rules_for(agent):
        if fnmatch.fnmatchcase(fragment, resource):
            effect = eff
    return effect


def effective_shell(agent, command):
    """Each fragment is decided on its own: any deny wins, then any ask, else allow."""
    effects = [effective_fragment(agent, f) for f in split_fragments(command)] or ["ask"]
    if "deny" in effects:
        return "deny"
    if "ask" in effects:
        return "ask"
    return "allow"

cases = [
    ("coder", "gh api repos/dip-develop/dip-lab/milestones -X POST", "allow"),
    ("coder", "gh api repos/dip-develop/dip-lab/milestones -f title=v1", "allow"),
    ("coder", "gh api repos/dip-develop/dip-lab/milestones/3 -X PATCH", "deny"),
    ("coder", "gh api repos/dip-develop/dip-lab/milestones/3 --method DELETE", "deny"),
    ("coder", "gh api repos/dip-develop/dip-lab/milestones/3 -X PUT", "deny"),
    ("coder", "gh api repos/dip-develop/dip-lab/issues -X POST", "ask"),
    ("coder", "gh label create type:feature", "allow"),
    ("coder", "gh-track.sh board-add 5", "allow"),
    ("coder", "gh pr merge 5", "ask"),
    ("tester", "npx --yes lighthouse@12.2.1 https://dipdev.de/", "allow"),
    ("tester", "CHROME_PATH=/usr/bin/chromium npx --yes lighthouse@12.2.1 https://dipdev.de/", "ask"),
    # Merges: --delete-branch is denied for every agent, a plain merge asks (a subagent cannot answer that).
    ("coder", "gh pr merge 8 --squash --delete-branch -R dip-develop/animon", "deny"),
    ("coder", "gh pr merge 8 --squash -R dip-develop/animon", "ask"),
    # Compound read-only lookups: every fragment must be allowed (explore: cd and echo were missing).
    ("explore", "ls -la /home/develop/projects/animon && cd /home/develop/projects/animon && git status 2>&1 | head -5 && git log --oneline -5 2>&1 | head -6", "allow"),
    ("explore", "echo --- && ls -la /home/develop/projects/animon", "allow"),
    ("explore", "git status && rm -rf build", "deny"),
    # Dart runs from the repo are allowed for coder; a leading env assignment is not, so it asks.
    ("coder", "dart run tool/fold_probe.dart http://localhost:8199", "allow"),
    ("coder", "CHROME_BIN=/usr/bin/chromium dart run tool/fold_probe.dart http://localhost:8199", "ask"),
    # Screenshot helper: the only browser route for coder and tester.
    ("coder", "web-shot.sh http://localhost:8199 desktop home", "allow"),
    ("tester", "web-shot.sh http://localhost:8199 mobile home", "allow"),
    ("tester", "chromium --headless=new http://localhost/", "ask"),
]
for agent, command, expected in cases:
    got = effective_shell(agent, command)
    check(got == expected, f"permissions: {agent}: '{command[:70]}' is {expected} (got {got})")

# Subagents cannot answer an ask prompt: an ask there is a refusal in practice. Every ask other
# than the catch-all in a subagent must be listed here with the reason it is kept. A new one fails
# this check until someone decides it (allow it, deny it, or add it here).
SUBAGENT_ASKS_KNOWN = {
    # destructive or irreversible: kept as ask for the primary coder; a subagent is refused
    ("coder", r) for r in (
        "rm *..*", "rm /*", "rm -r /*", "rm -rf /*",
        "git reset*--hard*", "git -C * reset*--hard*",
        "git clean*-f*", "git -C * clean*-f*",
        "git gc*--aggressive*", "git -C * gc*--aggressive*",
        "git config --global*", "git -C * config --global*",
        "git remote remove*", "git remote rm*", "git remote set-url*",
        "gh pr merge*", "gh api*-X POST*", "gh api*--method POST*", "gh release create*",
    )
}
for agent in sorted(glob.glob(os.path.join(DEV, "agents/opencode/*.frontmatter.yaml"))):
    name = os.path.basename(agent).split(".")[0]
    if not re.search(r"(?m)^mode: subagent", open(agent, encoding="utf-8").read()):
        continue
    for resource, effect in rules_for(name):
        if effect == "ask" and resource != "*":
            check((name, resource) in SUBAGENT_ASKS_KNOWN,
                  f"subagent {name}: ask on '{resource}' is listed in SUBAGENT_ASKS_KNOWN")

# Tool commands in AGENTS.md must be installed by the image or shipped in data/shared, or the agents
# will look for them or trust a wrong name. Each command in the table's "Command" column is checked
# by its first word: the image installs it (named in the Dockerfile) or it is a helper in home/.agents/bin.
agents_md = text("home/.agents/AGENTS.md")
tools_section = agents_md.split("## Installed tools and paths", 1)[-1]
dockerfile = text("Dockerfile")
shared_bin = {os.path.basename(p) for p in glob.glob(os.path.join(DEV, "home/.agents/bin/*"))}
commands = set()
for row in tools_section.splitlines():
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    if len(cells) < 2 or cells[0] in ("Tool", "---", "") or set(cells[0]) <= set("-"):
        continue
    commands.update(tok.split()[0] for tok in re.findall(r"`([^`]+)`", cells[1]))
for command in sorted(commands):
    check(command in dockerfile or command in shared_bin,
          f"AGENTS.md command '{command}' is installed by the image or shipped in home/.agents/bin")
check("/home/develop/.agents/bin" in dockerfile, "image: ~/.agents/bin is on PATH (shared helpers resolve by name)")

# Browser checks: the screenshot helper, /web-check, the permissions behind them, and Chromium's /dev/shm.
WEB_SHOT = "home/.agents/bin/web-shot.sh"
web_shot_path = os.path.join(DEV, WEB_SHOT)
check(os.path.exists(web_shot_path) and os.access(web_shot_path, os.X_OK), "web-shot.sh is present and executable")
web_shot = text(WEB_SHOT)
check(web_shot.startswith("#!/bin/sh") and "set -eu" in web_shot, "web-shot.sh: POSIX shell with strict mode")
for flag in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage", "--screenshot="):
    check(flag in web_shot, f"web-shot.sh: chromium runs with {flag}")
check("timeout 90" in web_shot, "web-shot.sh: a hung browser is killed after 90 seconds")
check(os.path.exists(os.path.join(DEV, "home/.agents/commands/web-check.md")), "command: /web-check exists")
check("agent: tester" in text("home/.agents/commands/web-check.md"), "web-check: runs on the tester role")
for role in ("coder", "tester"):
    check(effective_shell(role, "web-shot.sh http://localhost/ desktop home") == "allow",
          f"permissions: {role} may run the screenshot helper")
check(effective_shell("tester", "chromium --headless=new http://localhost/") == "ask",
      "permissions: tester has no direct browser command (it uses the helper)")
check(effective_shell("tester", "npx --yes playwright@latest test") == "ask",
      "permissions: tester cannot run arbitrary npx (only the pinned Lighthouse)")
check("shm_size:" in compose and "1gb" in compose, "compose: dev-agent has shm_size 1gb for Chromium")
check("web-shot.sh" in text("home/.agents/agents/tester.md") or "web-check" in text("home/.agents/agents/tester.md"),
      "tester prompt: points browser checks at the helper")

passed = sum(results)
print(f"{passed}/{len(results)} checks passed" if all(results)
      else f"{passed}/{len(results)} checks passed, {len(results) - passed} failed")
sys.exit(0 if all(results) else 1)
