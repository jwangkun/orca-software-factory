#!/usr/bin/env bash
# 手工 / 本地队列任务源：todos.md 或用 ORCA_TASK_FILE 指定的 JSONL。
# 每行 JSON: {"id":"1","title":"...","description":"...","status":"queued","reporter":"me","url":""}
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/../lib/common.sh"

FILE="${ORCA_TASK_FILE:-$PWD/todos.jsonl}"
cmd="${1:-}"; shift || true
case "$cmd" in
  whoami) echo "local" ;;
  list) [ -f "$FILE" ] && cat "$FILE" || echo "无任务文件: $FILE" >&2 ;;
  show) id="${1:?id}"; jq -c --arg id "$id" 'select(.id==$id)' "$FILE" ;;
  claim) id="${1:?id}"; log "本地队列认领 ${id}（状态写在 ${FILE}）" ;;
  comment) id="${1:?id}"; text="${3:?text}"; log "本地评论 [$id] $text" ;;
  update) id="${1:?id}"; status="${3:?status}"; log "本地状态 [$id] -> $status" ;;
  *) echo "用法: $0 {whoami|list|show <id>|claim <id>|comment <id> local <text>|update <id> local <status>}" >&2; exit 2 ;;
esac
