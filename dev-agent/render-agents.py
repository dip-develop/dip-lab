#!/usr/bin/env python3
"""Render opencode agent files from one shared prompt body.

Sources (edit these, never the generated files):
  home/.agents/agents/<n>.md             shared prompt body, no frontmatter
  agents/opencode/<n>.frontmatter.yaml  opencode frontmatter, YAML between the --- lines

Output (generated, committed):
  home/.config/opencode/agents/<n>.md             frontmatter + body, one file per agent

Placeholders in bodies ({{NAME}}) are replaced.

Agents listed in POLICY_AGENTS also get home/.agents/agents/_policy.md appended
to their body: the shared code-style, testing and verification-scope rules.
One file instead of four copies of the same text.

Run from anywhere:
  python3 dev-agent/render-agents.py

Verify without writing (used by the tests):
  python3 dev-agent/render-agents.py --check
"""
import glob
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
# Agents that get the shared policy block appended to their body.
POLICY_AGENTS = {"coder", "supper", "tester", "reviewer"}
POLICY_FILE = "home/.agents/agents/_policy.md"
VARS = {
    "DELEGATE_TOOL": "subagent",
    "FILE_SEARCH": "glob",
    "READ_TOOLS": "read, glob, grep",
    "ID_NOTE": "This OpenCode version does not list\nthe IDs in the tool, so never guess.",
}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


CHECK = "--check" in sys.argv
DRIFT = []


def write(relpath, text):
    path = os.path.join(ROOT, relpath)
    if CHECK:
        # Verify mode: a generated file that differs from a fresh render is stale.
        if not os.path.exists(path) or read(path) != text:
            DRIFT.append(relpath)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {relpath}")


def fill(body, variables, name):
    for key, value in variables.items():
        body = body.replace("{{" + key + "}}", value)
    if "{{" in body:
        raise SystemExit(f"unresolved placeholder in {name}")
    return body


def main():
    for fm_path in sorted(glob.glob(os.path.join(ROOT, "agents/opencode/*.frontmatter.yaml"))):
        name = os.path.basename(fm_path)[: -len(".frontmatter.yaml")]
        frontmatter = read(fm_path)
        body = fill(read(os.path.join(ROOT, "home/.agents/agents", name + ".md")), VARS, name)
        if name in POLICY_AGENTS:
            body = body.rstrip("\n") + "\n\n" + read(os.path.join(ROOT, POLICY_FILE)).strip() + "\n"
        write(f"home/.config/opencode/agents/{name}.md", "---\n" + frontmatter + "---\n" + body)


if __name__ == "__main__":
    main()
    if CHECK:
        if DRIFT:
            print("stale generated files, run: python3 dev-agent/render-agents.py")
            print("\n".join("  " + p for p in DRIFT))
            sys.exit(1)
        print("generated agent files are up to date")
