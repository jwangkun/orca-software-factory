#!/usr/bin/env bash
# 企业微信机器人 webhook：WECOM_WEBHOOK_URL
set -euo pipefail
[ -n "${WECOM_WEBHOOK_URL:-}" ] || { echo "wecom: 缺少 WECOM_WEBHOOK_URL" >&2; exit 1; }
curl -sS --max-time 30 -X POST "$WECOM_WEBHOOK_URL" -H 'Content-Type: application/json' \
  -d "$(jq -nc --arg c "$1"$'\n'"$2" '{msgtype:"text",text:{content:$c}}')"
