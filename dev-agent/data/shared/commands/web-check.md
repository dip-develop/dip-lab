---
description: Screenshot a running web app at desktop and mobile sizes and report its browser console errors; read-only apart from the screenshots in /tmp/opencode/shots
agent: tester
subagent: true
---
If you are the orchestrator, hand the whole job below to one `tester` subagent call instead of running it yourself.

Check this URL: $ARGUMENTS (if empty, ask the operator which running app to check; do not start a server).

1. For each size, run the helper with the URL, the size and a name for the page:
   `/home/develop/.agents/bin/web-shot.sh <url> desktop home`
   `/home/develop/.agents/bin/web-shot.sh <url> mobile home`
   Use the same name for both sizes. Browser is set by the image, so do not add an environment prefix or start Chromium yourself.
2. Read the console errors each run prints. Report them grouped by size, with the message text.
3. Report the screenshot paths. The operator can copy them to the host with `docker cp dev-agent:/tmp/opencode/shots ./shots`.
4. If a run fails, show the last log lines the helper printed. Do not retry more than once.
5. Do not change any project file and do not run the app's server. Only the URL the operator named is checked.
