#!/usr/bin/env bash
# 代码仓适配器契约（GitHub / GitLab / 私有 Git）
# 子命令:
#   clone <ref>                    克隆/确保工作副本（目录由 ORCA_REPO_DIR 指定）
#   checkout <branch> <base>       创建并切换开发分支（不改主分支）
#   commit <message>               暂存并提交
#   push <branch>                  推送开发分支（禁止 force）
#   merge-request <branch> <title> 创建 MR/PR（GitHub=PR, GitLab=MR），返回 URL
#   merge <branch>                 ff-only 合并到主分支并推送（默认需人工确认后调用）
#   status                         当前分支/工作区状态
# 环境:
#   ORCA_REPO_DIR   本地工作树路径
#   ORCA_BASE_BRANCH 默认 main（也可 master）
#   ORCA_DRY_RUN=1  只打印命令
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/../lib/common.sh"
REPO_DIR="${ORCA_REPO_DIR:-$PWD}"
BASE="${ORCA_BASE_BRANCH:-main}"
DRY="${ORCA_ADAPTER_DRY_RUN:-0}"

g() {
  if [ "$DRY" = "1" ]; then log "DRY-RUN: git $*"; return 0; fi
  git -C "$REPO_DIR" "$@"
}

case "${1:-}" in
  clone)   id="${2:?clone url/ref}"; [ -d "$REPO_DIR/.git" ] || g clone "$id" "$REPO_DIR" ;;
  checkout) branch="${2:?branch}"; g fetch origin --prune; g checkout "$BASE"; g pull --ff-only origin "$BASE"; g checkout -b "$branch" ;;
  commit)   msg="${2:?message}"; g add -A; g commit -m "$msg" ;;
  push)     branch="${2:?branch}"; g push origin "$branch" ;;
  merge)    branch="${2:?branch}"; g checkout "$BASE"; g pull --ff-only origin "$BASE"; g merge --ff-only "$branch"; g push origin "$BASE" ;;
  merge-request) echo "generic-git 不支持远端 MR 创建，请用 github.sh / gitlab.sh" >&2; exit 3 ;;
  status)   g status --short --branch ;;
  *) echo "用法: $0 {clone|checkout|commit|push|merge|status}" >&2; exit 2 ;;
esac
