#!/usr/bin/env bash
# GitLab Issues 任务源适配器（GitLab REST v4；公共+私有实例）
# 依赖: GITLAB_TOKEN（api scope 的 PAT）, GITLAB_URL（默认 https://gitlab.com）
#       GITLAB_PROJECT（路径 URL-encoded，如 group%2Fproject 或数字 ID）
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/../lib/common.sh"

GL="${GITLAB_URL:-https://gitlab.com}"
PROJ="${GITLAB_PROJECT:-}"
api() {
  local method="$1" path="$2" data="${3:-}"
  if [ "$ORCA_ADAPTER_DRY_RUN" = "1" ]; then log "DRY-RUN: gitlab $method $path"; return 0; fi
  require_env GITLAB_TOKEN GITLAB_PROJECT
  curl -sS --max-time 30 -X "$method" "$GL/api/v4$path" \
    -H "PRIVATE-TOKEN: $GITLAB_TOKEN" -H "Content-Type: application/json" \
    ${data:+--data "$data"}
}

cmd="${1:-}"; shift || true
case "$cmd" in
  whoami) api GET /user | jq -r '.username' ;;
  list) api GET "/projects/$PROJ/issues?state=opened&assignee_id=$(api GET /user | jq -r .id)&per_page=${GL_LIMIT:-50}" ;;
  show) id="${1:?iid}"; api GET "/projects/$PROJ/issues/$id" ;;
  claim) id="${1:?iid}"; me="$(api GET /user | jq -r .id)"; api PUT "/projects/$PROJ/issues/$id" "$(jq -nc --argjson id "$me" '{assignee_ids:[$id]}')" ;;
  comment) id="${1:?iid}"; text="${3:?text}"; api POST "/projects/$PROJ/issues/$id/notes" "$(jq -nc --arg b "$text" '{body:$b}')" ;;
  update) id="${1:?iid}"; status="${3:?status}"
    case "$status" in
      resolved|done|closed) api PUT "/projects/$PROJ/issues/$id" '{"state_event":"close"}' ;;
      waiting_clarification) api PUT "/projects/$PROJ/issues/$id" '{"labels":"status::needs-info"}' ;;
      *) api PUT "/projects/$PROJ/issues/$id" "$(jq -nc --arg s "$status" '{labels:$s}')" ;;
    esac ;;
  *) echo "用法: $0 {whoami|list|show <iid>|claim <iid>|comment <iid> issue <text>|update <iid> issue <status>}" >&2; exit 2 ;;
esac
