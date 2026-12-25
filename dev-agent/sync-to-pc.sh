#!/bin/sh
# Copy the home/ mirror to a host home (for example the home PC: ~/.agents and ~/.config/opencode).
# Relative symlinks inside the mirror are kept as they are, so they resolve after the copy.
#
# Usage: ./sync-to-pc.sh <host-home> [--apply]
#   without --apply: prints what would change (dry run)
#   with --apply:    copies
#
# Runtime state (tasks, the task database, service.json) and secrets are never copied.
set -eu

dest=${1:?usage: sync-to-pc.sh <host-home> [--apply]}
here=$(cd "$(dirname "$0")" && pwd)

mode="--dry-run"
if [ "${2:-}" = "--apply" ]; then
  mode=""
fi

# Globbing is off while rsync gets its patterns, so .env* is not expanded against this folder.
set -f
# shellcheck disable=SC2086
rsync -a --itemize-changes $mode \
  --exclude=tasks/ --exclude=.tasks.db* --exclude=service.json \
  --exclude=.env* --exclude=auth.json \
  "$here/home/" "$dest/"
set +f

if [ -z "$mode" ]; then
  echo "copied home/ to $dest"
else
  echo "dry run only; add --apply to copy"
fi
