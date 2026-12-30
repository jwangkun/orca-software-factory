#!/usr/bin/env bash
# TAPD 任务源适配器（tapd-ai-cli v1.0.0）
# 依赖: tapd; ~/.tapd.json {access_token}（chmod 600）; <repo>/.tapd.json {workspace_id}
# 用法同 adapters/README.md 契约。
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/../lib/common.sh"

WS="${TAPD_WORKSPACE_ID:-}"
if [ -z "$WS" ] && [ -f "$PWD/.tapd.json" ]; then
  WS="$(jq -r '.workspace_id // empty' "$PWD/.tapd.json" 2>/dev/null || true)"
fi

cmd="${1:-}"; shift || true
case "$cmd" in
  whoami)
    run tapd workspace info ;;
  list)
    run tapd bug todo --limit="${TAPD_LIMIT:-50}"
    run tapd story todo --limit="${TAPD_LIMIT:-50}"
    run tapd task todo --limit="${TAPD_LIMIT:-50}" ;;
  show)
    id="${1:?id}"; type="${2:-bug}"
    run tapd "$type" show "$id" ;;
  claim)
    id="${1:?id}"; type="${2:-bug}"
    run tapd "$type" update "$id" --current-user ;;
  comment)
    id="${1:?id}"; type="${2:-bug}"; text="${3:?text}"
    run tapd comment add --entry-type="$([ "$type" = story ] && echo stories || echo "$type")" --entry-id="$id" --description="$text" ;;
  update)
    id="${1:?id}"; type="${2:-bug}"; status="${3:?status}"
    case "$status" in
      resolved|done)
        if [ "$type" = bug ]; then run tapd bug update "$id" --status=resolved --resolution=fixed
        else run tapd story update "$id" --status=resolved; fi ;;
      *) run tapd "$type" update "$id" --status="$status" ;;
    esac ;;
  *) echo "用法: $0 {whoami|list|show <id> [bug|story|task]|claim <id> [type]|comment <id> <type> <text>|update <id> <type> <status>}" >&2; exit 2 ;;
esac
