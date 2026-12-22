#!/usr/bin/env bash
# agent-box cron, every 10 min: when a new power-rankings graph is on main AND live on hoopsgraphs.com,
# make the weekly r/nba draft task by running Zipper schedule s-0FD0EAA1. That schedule is archived
# (so it never fires on the clock) but still holds the task's title and prompt.
# GitHub starts the Tuesday update hours late, so a fixed time can't work.
set -euo pipefail
export PATH="/usr/local/bin:$PATH"
cd "$(dirname "$0")/.."
STATE="$HOME/.local/state/hoops-reddit-last-graph"
mkdir -p "$(dirname "$STATE")"
exec 9>"$STATE.lock"; flock -n 9 || exit 0

eval "$(/usr/local/bin/agent-secrets)"
git -c credential.helper= -c credential.helper='!f() { echo username=x-access-token; echo "password=$GH_TOKEN"; }; f' \
  fetch -q origin main
DAY=$(git ls-tree --name-only origin/main img/power-rankings/ \
  | sed -nE 's/.*nba-power-rankings-([0-9]{4}-[0-9]{2}-[0-9]{2})\.png$/\1/p' | sort | tail -1)
[[ -n "$DAY" && "$DAY" > "$(cat "$STATE" 2>/dev/null || true)" ]] || exit 0
# Not deployed yet: try again next time.
curl -fsS -o /dev/null -m 20 "https://hoopsgraphs.com/nba-power-rankings/$DAY.png" 2>/dev/null || exit 0

if [[ "${1:-}" == --dry-run ]]; then echo "would make the task for $DAY"; exit 0; fi
curl -fsS -m 30 -X POST http://127.0.0.1:3200/schedule -H 'content-type: application/json' \
  -d '{"op":"run","sk":"s-0FD0EAA1"}'
echo "$DAY" > "$STATE"
echo " $(date -u +%FT%TZ) made the task for $DAY"
