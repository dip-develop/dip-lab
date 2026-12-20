#!/usr/bin/env python3
"""Builds the per-host agent config at container start.

Shared MCP definitions (data/shared/mcp, mounted at ~/.agents/mcp) are merged with an
optional host overlay (data/host, mounted read-only at ~/.config/dev-agent-host). The overlay
holds what differs between the home PC and the VPS: extra MCP servers and a local LLM provider.
A missing overlay file is fine. A broken one is skipped with a warning, so the container still
starts on the shared config.

Writes two files on every start (never committed):
  ~/.local/state/dev-agent/opencode.jsonc   OPENCODE_CONFIG points here; holds only mcp and provider
  ~/.pi/agent/mcp.json                      pi reads its MCP servers from here
"""
import json
import os
import re
import sys

HOME = os.path.expanduser("~")
SHARED = os.path.join(HOME, ".agents", "mcp")
HOST = os.path.join(HOME, ".config", "dev-agent-host")
OUT_OPENCODE = os.path.join(HOME, ".local", "state", "dev-agent", "opencode.jsonc")
OUT_PI = os.path.join(HOME, ".pi", "agent", "mcp.json")
OPENCODE_KEYS = ("mcp", "provider")
OPENCODE_OVERLAYS = ("mcp.jsonc", "provider.jsonc")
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


def main():
    host = os.environ.get("DEV_AGENT_HOST") or "unset"
    shared_oc = load(os.path.join(SHARED, "opencode.jsonc"))
    oc = {k: shared_oc[k] for k in OPENCODE_KEYS if k in shared_oc}
    for name in OPENCODE_OVERLAYS:
        extra = overlay(name)
        oc = merge(oc, {k: v for k, v in extra.items() if k in OPENCODE_KEYS})
    write(OUT_OPENCODE, oc)

    pi = load(os.path.join(SHARED, "pi.json"))
    pi = merge(pi, overlay(PI_OVERLAY))
    write(OUT_PI, pi)

    overlays = [n for n in OPENCODE_OVERLAYS + (PI_OVERLAY,) if os.path.isfile(os.path.join(HOST, n))]
    print(f"host-config: host={host}, overlay files={overlays or 'none'}")


if __name__ == "__main__":
    main()
