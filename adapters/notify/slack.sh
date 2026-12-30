#!/usr/bin/env bash
# Slack Incoming Webhook：SLACK_WEBHOOK_URL
set -euo pipefail
[ -n "${SLACK_WEBHOOK_URL:-}" ] || { echo "slack: 缺少 SLACK_WEBHOOK_URL" >&2; exit 1; }
curl -sS --max-time 30 -X POST "$SLACK_WEBHOOK_URL" -H 'Content-Type: application/json' \
  -d "$(jq -nc --arg t "$1" --arg c "$2" '{text:("*"+$t+"*\n"+$c)}')"
