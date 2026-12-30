#!/usr/bin/env bash
# 适配器契约——所有 task source 适配器实现这几项；不实现就视为未接入。
#
# 约定：每个适配器脚本支持子命令，输出统一 JSONL 到 stdout，日志到 stderr。
#   list         列出待办（已分配给我、未终结、未认领他人）
#   show <id>    取单条详情（标题/描述/验收/报告人/状态/链接）
#   claim <id>   认领；失败返回非 0
#   comment <id> <text>   留痕（认领即评论、进展、完成）
#   update <id> <status>  回写状态（resolved/closed/in_progress…）
#   whoami       返回当前账号标识
#
# 通用环境变量：
#   ORCA_ADAPTER_DRY_RUN=1  只打印将要执行的命令，不产生副作用
#   ORCA_FACTORY_LOG        日志文件路径（默认 ~/.orca-software-factory/adapters.log）

set -euo pipefail

ORCA_ADAPTER_DRY_RUN="${ORCA_ADAPTER_DRY_RUN:-0}"
ORCA_FACTORY_LOG="${ORCA_FACTORY_LOG:-$HOME/.orca-software-factory/adapters.log}"

log() { mkdir -p "$(dirname "$ORCA_FACTORY_LOG")"; echo "[$(date '+%F %T')] $*" | tee -a "$ORCA_FACTORY_LOG" >&2; }

# 执行一条命令：dry-run 时只打印
run() {
  if [ "$ORCA_ADAPTER_DRY_RUN" = "1" ]; then
    log "DRY-RUN: $*"
    return 0
  fi
  log "RUN: $*"
  "$@"
}

# 需求不明时回退给发起人：默认把 owner 改回报告人并评论。各适配器可覆盖。
fallback_to_reporter() {
  local id="$1" text="$2"
  run "$0" update "$id" "waiting_clarification"
  run "$0" comment "$id" "$text"
}

# 校验凭据存在（不打印值）
require_env() {
  local v
  for v in "$@"; do
    if [ -z "${!v:-}" ]; then
      log "缺少环境变量: $v"
      return 1
    fi
  done
}
