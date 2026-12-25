#!/bin/sh
# Screenshot a running web app at desktop or mobile size and collect its
# browser console errors. Used by /web-check through the tester subagent.
#
# Usage: web-shot.sh <url> [desktop|mobile] [name]
# Output: /tmp/opencode/shots/<name>-<size>.png, plus <name>-<size>.log
# (the browser log). Console errors are printed at the end.
set -eu

url=${1:?usage: web-shot.sh <url> [desktop|mobile] [name]}
size=${2:-desktop}
name=${3:-page}

case "$size" in
  desktop) width=1440; height=900 ;;
  mobile)  width=390;  height=844 ;;
  *) echo "size must be desktop or mobile, got: $size" >&2; exit 2 ;;
esac

# CHROME_EXECUTABLE is set by the image (/usr/bin/chromium). Do not hardcode another path.
browser=${CHROME_EXECUTABLE:-/usr/bin/chromium}
shots=${WEB_SHOT_DIR:-/tmp/opencode/shots}
mkdir -p "$shots"
png="$shots/$name-$size.png"
log="$shots/$name-$size.log"

# --disable-dev-shm-usage: the container's /dev/shm is small; the shm_size in
# docker-compose covers it, but the flag keeps Chromium off shared memory anyway.
# timeout 90: a hung browser is killed instead of blocking the agent.
rc=0
timeout 90 "$browser" \
  --headless=new --no-sandbox --disable-dev-shm-usage --hide-scrollbars \
  --window-size="$width,$height" --enable-logging=stderr --v=0 \
  --screenshot="$png" "$url" 2>"$log" || rc=$?

if [ "$rc" -ne 0 ] && [ ! -s "$png" ]; then
  echo "browser failed (exit $rc). Last log lines:" >&2
  tail -n 20 "$log" >&2 || true
  exit "$rc"
fi

echo "screenshot: $png"
echo "console errors:"
grep -E 'CONSOLE.*(ERROR|SEVERE)|Uncaught' "$log" || echo "  none"
