#!/usr/bin/env bash
# Jira 任务源适配器（Jira Cloud / Server REST API）
# 依赖: JIRA_URL（如 https://yourorg.atlassian.net）, JIRA_EMAIL, JIRA_API_TOKEN（Cloud）
#       Server/DC 可用 JIRA_PAT（Bearer）
# 用法同 adapters/README.md 契约。
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/../lib/common.sh"

JIRA_URL="${JIRA_URL:-}"; JIRA_JQL="${JIRA_JQL:-assignee = currentUser() AND resolution = Unresolved ORDER BY created DESC}"
api() {
  local method="$1" path="$2" data="${3:-}"
  if [ "$ORCA_ADAPTER_DRY_RUN" = "1" ]; then log "DRY-RUN: jira $method $path"; return 0; fi
  require_env JIRA_URL
  local auth
  if [ -n "${JIRA_PAT:-}" ]; then auth=(-H "Authorization: Bearer $JIRA_PAT")
  else require_env JIRA_EMAIL JIRA_API_TOKEN; auth=(-u "$JIRA_EMAIL:$JIRA_API_TOKEN"); fi
  curl -sS --max-time 30 -X "$method" "$JIRA_URL/rest/api/3$path" \
    -H "Content-Type: application/json" "${auth[@]}" \
    ${data:+--data "$data"}
}

cmd="${1:-}"; shift || true
case "$cmd" in
  whoami) api GET /myself | jq -r '.displayName + " <" + .emailAddress + ">"' ;;
  list) api GET "/search?jql=$(printf '%s' "$JIRA_JQL" | jq -sRr @uri)&maxResults=${JIRA_LIMIT:-50}" | jq '.issues[] | {key, fields}' ;;
  show) id="${1:?issue key}"; api GET "/issue/$id" ;;
  claim) id="${1:?issue key}"; api PUT "/issue/$id/assignee" '{"accountId":null}' >/dev/null; api GET /myself | jq -r '.accountId' ;;
  comment) id="${1:?issue key}"; text="${3:?text}"; api POST "/issue/$id/comment" "$(jq -nc --arg b "$text" '{body:{type:"doc",version:1,content:[{type:"paragraph",content:[{type:"text",text:$b}]}]}}')" ;;
  update) id="${1:?issue key}"; status="${3:?status}"
    local transition
    case "$status" in resolved|done) transition="${JIRA_RESOLVED_TRANSITION:-Done}";; waiting_clarification) transition="${JIRA_CLARIFY_TRANSITION:-In Progress}";; *) transition="$status";; esac
    api POST "/issue/$id/transitions" "$(jq -nc --arg n "$transition" '{transition:{name:$n}}')" ;;
  *) echo "用法: $0 {whoami|list|show <KEY>|claim <KEY>|comment <KEY> issue <text>|update <KEY> issue <status>}" >&2; exit 2 ;;
esac
