#!/usr/bin/env bash
# Tuesday cron on agent-box: after the GitHub Actions weekly update, post the r/nba draft to Edward's Zipper board.
set -euo pipefail
cd "$(dirname "$0")/.."
eval "$(agent-secrets)"
git config credential.helper '!f() { echo username=x-access-token; echo "password=$GH_TOKEN"; }; f'
git pull -q --rebase origin main
export AGENT_TASK_ID="${AGENT_TASK_ID:-reminder-697C7FF4}"
python3 scripts/reddit_draft.py
