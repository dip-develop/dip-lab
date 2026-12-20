#!/bin/sh
# opencode-tasks scheduler tick: runs due recurring and one-off tasks once a minute.
# Started only when OPENCODE_TASKS_TICK=1. Schedules live per host (see README).
while true; do
  opencode-tasks --run-once || echo "tasks-tick: tick failed" >&2
  sleep 60
done
