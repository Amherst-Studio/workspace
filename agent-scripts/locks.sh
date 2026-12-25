#!/usr/bin/env bash
# Show what every agent has claimed, read from TASKS.md on each pushed branch.
set -euo pipefail

cd "$(dirname "$0")"
cd "$(git rev-parse --show-toplevel)"
git fetch --quiet --prune origin

declare -A heading=([claude]=Claude-Code [codex]=Codex [grok]=Grok-Build [antigravity]=Antigravity)
for agent in claude codex grok antigravity; do
  echo "== ${heading[$agent]}"
  if ! git show-ref --verify --quiet "refs/remotes/origin/agent/$agent"; then
    echo "(nothing pushed yet)"
    continue
  fi
  # An agent's own branch holds the only current copy of its own section.
  { git show "origin/agent/$agent:TASKS.md" 2>/dev/null || true; } |
    awk -v h="## ${heading[$agent]}" '
      { sub(/[ \t\r]+$/, "") }
      /^## / { on = ($0 == h) }
      on && /^\|/ && !/^\| *(Task *\||:?-)/' |
    grep . || echo "(nothing claimed)"
done
