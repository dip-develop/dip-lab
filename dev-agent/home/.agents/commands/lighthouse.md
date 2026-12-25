---
description: Run a Lighthouse performance audit of a page on mobile and report the score and the main metrics; read-only apart from the output file in /tmp/opencode
agent: tester
subagent: true
---
If you are the orchestrator, hand the whole job below to one `tester` subagent call instead of running it yourself.

Audit this URL: $ARGUMENTS (default: https://dipdev.de/)

1. Make the scratch folder: `mkdir -p /tmp/opencode`.
2. Run the audit, with the URL in place of `<url>`. Chrome is already set through the image's `CHROME_PATH`, so do not add an environment prefix to the command:
   `cd /tmp/opencode && npx --yes lighthouse@12.2.1 <url> --only-categories=performance --form-factor=mobile --output=json --output-path=/tmp/opencode/lh_home.json --chrome-flags="--headless=new --no-sandbox" --quiet 2>&1 | tail -5`
3. Read the numbers without loading the whole file, which is one long line. Split it at each `{` and keep the objects that matter:
   `tr '{' '\n' < /tmp/opencode/lh_home.json | grep -e '"id":"performance"' -e '"id":"first-contentful-paint"' -e '"id":"largest-contentful-paint"' -e '"id":"total-blocking-time"' -e '"id":"cumulative-layout-shift"' -e '"id":"speed-index"'`
   The `performance` line carries the score (0 to 1, times 100 for the usual figure). Each metric line carries its `displayValue`.
4. Report the score and the five metrics with their units, and the URL that was audited. Say if the run failed and show the last lines of its output.
5. Do not change any project file. Do not run it against a URL the operator did not name, apart from the default.
