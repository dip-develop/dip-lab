#!/usr/bin/env python3
"""Builds the per-host agent config at container start.

Shared MCP definitions (data/shared/mcp, mounted at ~/.agents/mcp) are merged with an
optional host overlay (data/host, mounted read-only at ~/.config/dev-agent-host). The overlay
holds what differs between the home PC and the VPS: extra MCP servers, a local LLM provider and
per-agent MCP permissions (agents.jsonc).
A missing overlay file is fine. A broken one is skipped with a warning, so the container still
starts on the shared config.

Writes two files on every start (never committed):
  ~/.local/state/dev-agent/opencode.jsonc   OPENCODE_CONFIG points here; holds only mcp and provider
  ~/.pi/agent/mcp.json                      pi reads its MCP servers from here

Outside the container (native opencode on a PC) the same merge runs with the paths overridden:
  DEV_AGENT_SHARED_MCP   directory with the shared opencode.jsonc and pi.json (default ~/.agents/mcp)
  DEV_AGENT_HOST_DIR     directory with the host overlay (default ~/.config/dev-agent-host)
  DEV_AGENT_OPENCODE_OUT file to write the merged opencode config to (default as above)
  --opencode-only       skip the pi files, so a native run does not touch ~/.pi
"""
import json
import os
import re
import sys

HOME = os.path.expanduser("~")
SHARED = os.environ.get("DEV_AGENT_SHARED_MCP") or os.path.join(HOME, ".agents", "mcp")
HOST = os.environ.get("DEV_AGENT_HOST_DIR") or os.path.join(HOME, ".config", "dev-agent-host")
OUT_OPENCODE = os.environ.get("DEV_AGENT_OPENCODE_OUT") or os.path.join(
    HOME, ".local", "state", "dev-agent", "opencode.jsonc")
OUT_PI = os.path.join(HOME, ".pi", "agent", "mcp.json")
OPENCODE_KEYS = ("mcp", "provider")
OPENCODE_OVERLAYS = ("mcp.jsonc", "provider.jsonc")
# Per-host MCP permissions. Only the overlay sets these; opencode appends them after the shared rules.
POLICY_OVERLAY = "agents.jsonc"
# Agents that never get MCP tools, whatever the host overlay says.
NO_MCP_AGENTS = ("orchestrator",)
PI_OVERLAY = "pi.json"


def load(path):
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    return json.loads(re.sub(r"(?m)^\s*//.*$", "", raw))


def merge(base, extra):
    out = dict(base)
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = merge(out[key], value)
        else:
            out[key] = value
    return out


def overlay(name):
    path = os.path.join(HOST, name)
    if not os.path.isfile(path):
        return {}
    try:
        return load(path)
    except (OSError, ValueError) as err:
        print(f"host-config: skipping {name}: {err}", file=sys.stderr)
        return {}


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def policy_rules(policy, servers, host_servers):
    """Keep only overlay permission rules that target an MCP tool of a configured server.

    opencode appends the overlay after the shared rules, and the last match wins. Without this
    check an overlay rule could re-allow `git push` or `shell`. A rule is kept only when its
    action is `<server>_...` for a server defined in the merged config; anything else is skipped
    with a warning, like a broken overlay file, so the container still starts.
    """
    def keep(rule, where):
        action = rule.get("action") if isinstance(rule, dict) else None
        ok = (isinstance(action, str) and any(action.startswith(s + "_") for s in servers)
              and isinstance(rule.get("resource"), str) and rule.get("effect") in ("allow", "deny", "ask"))
        if not ok:
            print(f"host-config: skipping {where} rule {rule!r}: not an MCP action of a configured server",
                  file=sys.stderr)
        return ok

    out = {}
    perms = [r for r in (policy.get("permissions") or []) if keep(r, "permissions")] \
        if isinstance(policy.get("permissions"), list) else []
    # A server defined only on this host is hidden by default: its tools would otherwise be
    # listed in every request for every agent (Code Mode is off, so MCP tools are listed directly).
    denied = {r["action"] for r in perms if r.get("effect") == "deny"}
    for s in sorted(host_servers):
        if f"{s}_*" not in denied:
            perms.insert(0, {"action": f"{s}_*", "resource": "*", "effect": "deny"})
    if perms:
        out["permissions"] = perms
    agents = {}
    for name, body in (policy.get("agents") or {}).items():
        rules = body.get("permissions") if isinstance(body, dict) else None
        if not isinstance(rules, list):
            print(f"host-config: skipping agents.{name}: expected an object with a permissions list", file=sys.stderr)
            continue
        if name in NO_MCP_AGENTS:
            for r in rules:
                if isinstance(r, dict) and r.get("effect") == "allow":
                    print(f"host-config: skipping agents.{name} allow {r!r}: this agent gets no MCP", file=sys.stderr)
            rules = [r for r in rules if not (isinstance(r, dict) and r.get("effect") == "allow")]
        agents[name] = {"permissions": [r for r in rules if keep(r, f"agents.{name}")]}
    if agents:
        out["agents"] = agents
    return out


def main():
    host = os.environ.get("DEV_AGENT_HOST") or "unset"
    shared_oc = load(os.path.join(SHARED, "opencode.jsonc"))
    oc = {k: shared_oc[k] for k in OPENCODE_KEYS if k in shared_oc}
    for name in OPENCODE_OVERLAYS:
        extra = overlay(name)
        oc = merge(oc, {k: v for k, v in extra.items() if k in OPENCODE_KEYS})
    servers = set((oc.get("mcp") or {}).get("servers") or {})
    host_servers = set(((overlay("mcp.jsonc").get("mcp") or {}).get("servers") or {}))
    oc.update(policy_rules(overlay(POLICY_OVERLAY), servers, host_servers))
    write(OUT_OPENCODE, oc)

    if "--opencode-only" not in sys.argv:
        pi = load(os.path.join(SHARED, "pi.json"))
        pi = merge(pi, overlay(PI_OVERLAY))
        write(OUT_PI, pi)

    overlays = [n for n in OPENCODE_OVERLAYS + (POLICY_OVERLAY, PI_OVERLAY)
                if os.path.isfile(os.path.join(HOST, n))]
    print(f"host-config: host={host}, overlay files={overlays or 'none'}")


if __name__ == "__main__":
    main()
