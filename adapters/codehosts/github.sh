#!/usr/bin/env bash
# GitHub 代码仓适配器（公开 + 私有仓库，gh CLI 或 GITHUB_TOKEN + git credentials）
# 支持 git@github.com 与 https://github.com；私有仓库需要 gh auth 或 ~/.git-credentials。
# 子命令同 codehosts/generic-git.sh；额外: pr <branch> <title>。
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/../lib/common.sh"
REPO_DIR="${ORCA_REPO_DIR:-$PWD}"
BASE="${ORCA_BASE_BRANCH:-main}"
DRY="${ORCA_ADAPTER_DRY_RUN:-0}"

g() { if [ "$DRY" = "1" ]; then log "DRY-RUN: git $*"; return 0; fi; git -C "$REPO_DIR" "$@"; }
ghx() { if [ "$DRY" = "1" ]; then log "DRY-RUN: gh $*"; return 0; fi; gh "$@"; }

cmd="${1:-}"; shift || true
case "$cmd" in
  clone)   url="${1:?clone url}"; [ -d "$REPO_DIR/.git" ] || g clone "$url" "$REPO_DIR" ;;
  checkout) branch="${1:?branch}"; g fetch origin --prune; g checkout "$BASE"; g pull --ff-only origin "$BASE"; g checkout -b "$branch" ;;
  commit)   msg="${1:?message}"; g add -A; g commit -m "$msg" ;;
  push)     branch="${1:?branch}"; g push origin "$branch" ;;
  pr|merge-request) branch="${2:?branch}"; title="${3:-$branch}"; ghx pr create --repo "$(gh repo view --json nameWithOwner -q .nameWithOwner 2>/dev/null || true)" --head "$branch" --base "$BASE" --title "$title" --body "由 Orca 软件工厂自动创建，等待独立验证与库主批准合并。" ;;
  merge)    branch="${2:?branch}"; g checkout "$BASE"; g pull --ff-only origin "$BASE"; g merge --ff-only "$branch"; g push origin "$BASE" ;;
  status)   g status --short --branch ;;
  *) echo "用法: $0 {clone|checkout|commit|push|pr <branch> <title>|merge|status}" >&2; exit 2 ;;
esac
