#!/bin/sh
# Runs OpenCode's shared background service as the container's main process (PID 1 under tini).
# The service owns sessions, the web UI, the Android app and the opencode-tasks scheduler, so
# every client talks to the same server. Its settings are set with `opencode service set` before
# each start; a set stops a running service, so the order below matters.
# stdin is closed on every call so that an interactive prompt cannot hang the container.
set -eu
opencode service set hostname 0.0.0.0 </dev/null
opencode service set port "$OPENCODE_PORT" </dev/null
opencode service set password "$OPENCODE_PASSWORD" </dev/null
opencode service start </dev/null
# The service runs detached. Keep PID 1 alive and bring the service back if it stops.
while true; do
  sleep 60
  opencode service status >/dev/null 2>&1 || opencode service start </dev/null
done
