#!/usr/bin/env bash
# 飞书自定义机器人 webhook：FEISHU_WEBHOOK_URL（支持 text/markdown；卡片用 interactive）
set -euo pipefail
PLAYLOAD_MSG="${2:?content}"
[ -n "${FEISHU_WEBHOOK_URL:-}" ] || { echo "feishu: 缺少 FEISHU_WEBHOOK_URL" >&2; exit 1; }
case "${3:-text}" in
  markdown|card) BODY=$(jq -nc --arg t "$1" --arg c "$PLAYLOAD_MSG" '{msg_type:"interactive",card:{header:{title:{tag:"plain_text",content:$t}},elements:[{tag:"markdown",content:$c}]}}') ;;
  *) BODY=$(jq -nc --arg c "$1"$'\n'"$PLAYLOAD_MSG" '{msg_type:"text",content:{text:$c}}') ;;
esac
curl -sS --max-time 30 -X POST "$FEISHU_WEBHOOK_URL" -H 'Content-Type: application/json' -d "$BODY"
