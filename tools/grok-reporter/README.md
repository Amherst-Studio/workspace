# Grok progress bot

Reports what the coding agents and people pushed, to a chat webhook, a rolling GitHub issue, and the job summary.

- Runs on pushes to `main` and `agent/*`. On agent branches it covers only commits not already on the default branch, and a rebase does not re-report old commits.
- `workflow_dispatch` (input `hours`) and the optional daily schedule post a summary of the last N hours across `main` and all `agent/*` branches.
- Grok writes the short "what shipped" text. Counts, per-agent breakdown, file lists and risks (merge conflicts with the default branch, files or binary/scene assets changed on several agent branches, commits with no `Agent:`/`Model:` attribution) are computed by code.
- If Grok is unavailable the report still goes out, listing commit subjects.

## What is sent to xAI

Commit subjects and bodies, author names, file names and line counts. Never file contents.

## Setup

Run from any clone, once per repository (the first two prompt for the value, so it stays out of shell history):

```
gh secret set XAI_API_KEY --repo Amherst-Studio/<repo>
gh secret set REPORT_WEBHOOK_URL --repo Amherst-Studio/<repo>
gh variable set GROK_MODEL --repo Amherst-Studio/<repo>            # optional, default grok-4.3
gh variable set REPORT_TO_ISSUE --repo Amherst-Studio/<repo>       # 'true' to use the rolling issue when no webhook is set
gh variable set GROK_DAILY_SUMMARY --repo Amherst-Studio/<repo>    # 'true' to enable the 22:00 UTC summary
```

The webhook type is detected from the host (Discord, Slack, Teams; https only). For anything else set the variable `REPORT_WEBHOOK_KIND` to `discord`, `slack` or `teams`.

`workflow_dispatch` and `schedule` only work once the workflow file is on the default branch. The workflow lists `main` as the push branch; change it if your default branch has another name.

The job uses a blobless clone, so git fetches file blobs on demand for line counts and conflict checks.

## Local use

```
node --env-file=tools/grok-reporter/.env tools/grok-reporter/report.mjs --dry-run
node --env-file=tools/grok-reporter/.env tools/grok-reporter/report.mjs --dry-run --hours 24
```

`--dry-run` prints the report and delivers nothing (it still calls Grok if `XAI_API_KEY` is set; add `--no-ai` to skip that). Branch comparisons use `origin/*` refs, so `git fetch` first.

## Tests

```
node --test tools/grok-reporter/report.test.mjs
```

Tests set `GROK_REPORTER_ALLOW_LOCAL_HTTP=1` to allow `http://127.0.0.1`. It is ignored when `GITHUB_ACTIONS=true`, and only `127.0.0.1` is accepted.
