#!/usr/bin/env bash
# GitHub Issues 任务源适配器（gh CLI，已认证）
# 依赖: gh（gh auth login）或 GITHUB_TOKEN；目标仓库 GH_REPO=owner/repo
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/../lib/common.sh"

REPO="${GH_REPO:-$(gh repo view --json nameWithOwner -q .nameWithOwner 2>/dev/null || true)}"
[ -n "$REPO" ] || { echo "未设置 GH_REPO，且不在 GitHub 仓库内" >&2; exit 1; }

cmd="${1:-}"; shift || true
case "$cmd" in
  whoami)
    run gh api user -q .login ;;
  list)
    # 分配给我、未关闭的 issue
    run gh issue list --repo "$REPO" --assignee @me --state open --limit "${GH_LIMIT:-50}" \
      --json number,title,body,labels,author,url,createdAt ;;
  show)
    id="${1:?id}"
    run gh issue view "$id" --repo "$REPO" --json number,title,body,labels,author,state,url ;;
  claim)
    id="${1:?id}"; me="$(gh api user -q .login 2>/dev/null || echo '')"
    run gh issue edit "$id" --repo "$REPO" --add-assignee "${me:-@me}" ;;
  comment)
    id="${1:?id}"; text="${3:?text}"
    run gh issue comment "$id" --repo "$REPO" --body "$text" ;;
  update)
    id="${1:?id}"; status="${3:?status}"
    case "$status" in
      resolved|done|closed) run gh issue close "$id" --repo "$REPO" ;;
      waiting_clarification) run gh issue edit "$id" --repo "$REPO" --add-label needs-info || true ;;
      *) run gh issue edit "$id" --repo "$REPO" --add-label "status:$status" || true ;;
    esac ;;
  *) echo "用法: $0 {whoami|list|show <n>|claim <n>|comment <n> issue <text>|update <n> issue <status>}" >&2; exit 2 ;;
esac
