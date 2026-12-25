#!/bin/bash
set -e
BASE="$(cd "$(dirname "$0")" && pwd)"
# No home/.config/opencode/instructions/ on purpose: opencode V2 accepts the
# "instructions" config key but does not load its entries, so a policy
# file placed there is silently never seen by any agent. Global policy
# lives in home/.config/opencode/AGENTS.md, which V2 does load.
mkdir -p "$BASE/home/.config/opencode/agents"
