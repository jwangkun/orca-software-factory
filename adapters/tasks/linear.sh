#!/usr/bin/env bash
# Linear 任务源适配器（Linear GraphQL API，静默 token）
# 依赖: LINEAR_API_KEY（个人 API key，需在 Linear Settings → API 生成），curl, jq
# 说明: Linear 没有官方稳定 CLI；本适配器用 GraphQL，country 待办 = 分配给我且状态非 completed/canceled。
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/../lib/common.sh"

API="https://api.linear.app/graphql"
gql() {
  local query="$1"
  if [ "$ORCA_ADAPTER_DRY_RUN" = "1" ]; then log "DRY-RUN: linear gql $query"; return 0; fi
  require_env LINEAR_API_KEY
  curl -sS --max-time 30 -X POST "$API" \
    -H "Authorization: $LINEAR_API_KEY" -H "Content-Type: application/json" \
    -d "$(jq -nc --arg q "$query" '{query:$q}')"
}

cmd="${1:-}"; shift || true
case "$cmd" in
  whoami) gql '{ viewer { id name email } }' ;;
  list)
    gql '{ viewer { assignedIssues(first: 50, filter: { state: { type: { nin: ["completed","canceled"] } } }) { nodes { id identifier title description url priority state { name type } } } } }' ;;
  show)
    id="${1:?issue id}"
    gql "{ issue(id: \"$id\") { id identifier title description url state { name } assignee { name } comments { nodes { body } } } }" ;;
  claim)
    id="${1:?issue id}"
    gql "mutation { issueUpdate(id: \"$id\", input: { assigned: { name: \"$LINEAR_USER_NAME\" } }) { success } }" ;;
  comment)
    id="${1:?issue id}"; text="${3:?text}"
    gql "mutation { commentCreate(input: { issueId: \"$id\", body: \"$(printf '%s' "$text" | sed 's/"/\\"/g')\" }) { success } }" ;;
  update)
    id="${1:?issue id}"; status="${3:?status}"
    # 注意：Linear 状态是团队自定义的，需按 workspace 实际状态名调整 stateId 查询
    log "Linear 状态回写需 team-specific stateId；请先查 states 再改。目标: $status"
    gql "{ issue(id: \"$id\") { team { states { nodes { id name } } } } }" ;;
  *) echo "用法: $0 {whoami|list|show <id>|claim <id>|comment <id> issue <text>|update <id> issue <status>}" >&2; exit 2 ;;
esac
