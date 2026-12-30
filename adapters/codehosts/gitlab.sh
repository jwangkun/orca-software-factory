#!/usr/bin/env bash
# GitLab 代码仓适配器（gitlab.com 与自建私有实例）
# 环境: GITLAB_URL（默认 https://gitlab.com）、GITLAB_TOKEN（api scope）、GITLAB_PROJECT（URL-encoded path 或数字 ID）
# 子命令同 github.sh；merge-request 通过 API 创建，merge 使用 ff-only。
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/../lib/common.sh"
REPO_DIR="${ORCA_REPO_DIR:-$PWD}"
BASE="${ORCA_BASE_BRANCH:-main}"
DRY="${ORCA_ADAPTER_DRY_RUN:-0}"
GL="${GITLAB_URL:-https://gitlab.com}"

g() { if [ "$DRY" = "1" ]; then log "DRY-RUN: git $*"; return 0; fi; git -C "$REPO_DIR" "$@"; }
glx() {
  local method="$1" path="$2" data="${3:-}"
  if [ "$DRY" = "1" ]; then log "DRY-RUN: gitlab $method $path"; return 0; fi
  require_env GITLAB_TOKEN GITLAB_PROJECT
  curl -sS --max-time 30 -X "$method" "$GL/api/v4$path" \
    -H "PRIVATE-TOKEN: $GITLAB_TOKEN" -H "Content-Type: application/json" ${data:+--data "$data"}
}

cmd="${1:-}"; shift || true
case "$cmd" in
  clone)   url="${1:?clone url}"; [ -d "$REPO_DIR/.git" ] || g clone "$url" "$REPO_DIR" ;;
  checkout) branch="${1:?branch}"; g fetch origin --prune; g checkout "$BASE"; g pull --ff-only origin "$BASE"; g checkout -b "$branch" ;;
  commit)   msg="${1:?message}"; g add -A; g commit -m "$msg" ;;
  push)     branch="${1:?branch}"; g push -o ci.skip origin "$branch" ;;
  merge-request|pr) branch="${2:?branch}"; title="${3:-$branch}"
    glx POST "/projects/$GITLAB_PROJECT/merge_requests" "$(jq -nc --arg src "$branch" --arg tgt "$BASE" --arg t "$title" '{source_branch:$src,target_branch:$tgt,title:$t,description:"由 Orca 软件工厂自动创建，等待独立验证与库主批准合并。"}')" ;;
  merge)    branch="${2:?branch}"; g checkout "$BASE"; g pull --ff-only origin "$BASE"; g merge --ff-only "$branch"; g push origin "$BASE" ;;
  status)   g status --short --branch ;;
  *) echo "用法: $0 {clone|checkout|commit|push|merge-request <branch> <title>|merge|status}" >&2; exit 2 ;;
esac
