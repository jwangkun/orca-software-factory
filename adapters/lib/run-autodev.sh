#!/usr/bin/env bash
# 无人值守自动开发入口（通用 Kylin 循环的 Orca 化实现）
#
# 职责：flock 防重入 → 拉取最新代码 → 通过任务源适配器取待办 → 认领即评论 →
#       调用 Agent CLI 执行一轮分派卡 → 429 限流退避 → 通知与日志清理。
# 不直接在脚本里写业务代码；所有对外动作通过 adapters/ 进行。
#
# 环境变量（详见 README §3.4）：
#   ORCA_TASK_SOURCE      任务源：tapd|github-issues|linear|jira|gitlab-issues|manual（默认 manual）
#   ORCA_TASK_TYPE        工单类型（tapd 用 bug|story|task，默认 bug）
#   ORCA_AGENT_CMD        Agent 命令（默认探测 pi/zcode/claude/opencode/codebuddy）
#   ORCA_REPO_DIR         代码仓路径
#   ORCA_BASE_BRANCH      默认 main
#   ORCA_MAX_ITEMS_PER_RUN 每轮最多处理条数（默认 1）
#   ORCA_NOTIFY_CHANNEL   通知通道（默认 stdout；无待办静默）
#   ORCA_ADAPTER_DRY_RUN  1 = 只打印不执行
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
LOG_DIR="${ORCA_LOG_DIR:-$HOME/.orca-software-factory/logs}"
LOCK="${ORCA_LOCK:-/tmp/orca-autodev.lock}"
SOURCE="${ORCA_TASK_SOURCE:-manual}"
TYPE="${ORCA_TASK_TYPE:-bug}"
REPO_DIR="${ORCA_REPO_DIR:-$PWD}"
BASE="${ORCA_BASE_BRANCH:-main}"
MAX_ITEMS="${ORCA_MAX_ITEMS_PER_RUN:-1}"
NOTIFY_CH="${ORCA_NOTIFY_CHANNEL:-stdout}"
ADAPTER="$ROOT/adapters/tasks/$SOURCE.sh"
NOTIFY="$ROOT/adapters/notify/notify.sh"

[ -f "$ADAPTER" ] || { echo "未知任务源: ${SOURCE}（见 adapters/tasks/）" >&2; exit 2; }
mkdir -p "$LOG_DIR"
LOCK_HELD=0
if command -v flock >/dev/null 2>&1; then
  exec 9>"$LOCK"
  flock -n 9 || { echo "$(date '+%F %T') 上一轮仍在运行，跳过本轮" >>"$LOG_DIR/skip.log"; exit 0; }
  LOCK_HELD=1
else
  # macOS 无 flock：用原子 mkdir 实现互斥，退出时清理
  DIR_LOCK="${LOCK}.dir"
  if ! mkdir "$DIR_LOCK" 2>/dev/null; then
    echo "$(date '+%F %T') 上一轮仍在运行，跳过本轮" >>"$LOG_DIR/skip.log"
    exit 0
  fi
  trap 'rmdir "$DIR_LOCK" 2>/dev/null || true' EXIT
fi

STAMP=$(date '+%Y%m%d_%H%M')
LOG="$LOG_DIR/run_$STAMP.log"
log() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
notify() { [ "${ORCA_ADAPTER_DRY_RUN:-0}" = "1" ] && { log "NOTIFY(dry-run): $1 | $2"; return 0; }; "$NOTIFY" "$NOTIFY_CH" "$1" "$2" markdown || log "notify 失败（不阻断）"; }

log "===== 本轮开始 source=$SOURCE repo=$REPO_DIR ====="
[ -d "$REPO_DIR/.git" ] && (cd "$REPO_DIR" && git fetch origin --prune >>"$LOG" 2>&1 || log "git fetch 失败（不阻断）")

# 取待办列表 → 提取 ID（支持 JSON 数组 / JSONL / 纯文本）
RAW_LIST="$("$ADAPTER" list 2>>"$LOG")" || { log "任务源 list 失败"; notify "Orca-失败" "任务源 $SOURCE 拉取失败，日志 $LOG"; exit 1; }
IDS="$(printf '%s\n' "$RAW_LIST" | jq -r 'if type=="array" then .[] else . end | (.number // .id // .identifier // .key // .iid // empty) | tostring' 2>/dev/null \
  || printf '%s\n' "$RAW_LIST" | awk 'NF {print $1}')"
[ -n "$IDS" ] || { log "无待办，静默结束"; exit 0; }

PROCESSED=0
while IFS= read -r ID; do
  [ -z "$ID" ] && continue
  [ "$PROCESSED" -ge "$MAX_ITEMS" ] && break
  PROCESSED=$((PROCESSED + 1))
  DETAIL="$("$ADAPTER" show "$ID" "$TYPE" 2>>"$LOG" || true)"

  # 认领即评论（铁律：先评论，后动手）
  "$ADAPTER" claim "$ID" "$TYPE" >>"$LOG" 2>&1 || { log "认领 $ID 失败"; continue; }
  "$ADAPTER" comment "$ID" "$TYPE" "已认领：${ID}。打算按分派卡实现并独立验证；完成后回写实际做法与证据。" >>"$LOG" 2>&1 || log "警告：认领评论失败"

  # 引擎探测
  AGENT="${ORCA_AGENT_CMD:-}"
  if [ -z "$AGENT" ]; then
    for c in pi zcode claude opencode codebuddy; do
      if command -v "$c" >/dev/null 2>&1; then
        case "$c" in claude) AGENT="claude -p";; opencode) AGENT="opencode run";; *) AGENT="$c -p";; esac
        break
      fi
    done
  fi
  [ -n "$AGENT" ] || { log "未检测到 Agent CLI，请设置 ORCA_AGENT_CMD"; notify "Orca-自动化配置错误" "未检测到 Agent CLI"; exit 1; }

  PROMPT="请按 $ROOT/templates/dispatch-card.md 与 $ROOT/prompts/core/autonomy-loop/PROMPT.md 执行任务 ${ID}（来源=${SOURCE}，类型=${TYPE}）。详情：${DETAIL}。仓库=${REPO_DIR}，主分支=${BASE}。写路径隔离、独立验证、L1-L4 完成判据；禁止 force push 与绕过库主对外发布。"

  MAX_RETRIES="${ORCA_MAX_RATE_RETRIES:-3}"
  BACKOFFS=(60 120 240)
  attempt=0; RC=0
  while :; do
    attempt=$((attempt + 1))
    OUT="$(mktemp)"
    log "----- $ID 第 $attempt 次尝试：$AGENT -----"
    if [ "${ORCA_ADAPTER_DRY_RUN:-0}" = "1" ]; then
      log "DRY-RUN: 跳过 Agent 执行（PROMPT 长度 ${#PROMPT} 字符）"
      RC=0
    else
      $AGENT "$PROMPT" >"$OUT" 2>>"$LOG"
      RC=$?
      cat "$OUT" >>"$LOG"
    fi
    rm -f "$OUT"
    [ "$RC" -eq 0 ] && break
    if grep -qE 'concurrency_limited|rate_limit_error' "$LOG" && [ "$attempt" -le "$MAX_RETRIES" ]; then
      WAIT="${BACKOFFS[$((attempt - 1))]:-240}"
      log "命中限流，${WAIT}s 后重试"
      sleep "$WAIT"; continue
    fi
    break
  done

  if [ "$RC" -ne 0 ]; then
    log "$ID agent 失败 exit=$RC"
    "$ADAPTER" comment "$ID" "$TYPE" "自动开发失败（exit=${RC}），日志 ${LOG}，等待人工处理。" >>"$LOG" 2>&1 || true
    notify "Orca-失败" "任务 $ID 执行失败(exit=$RC)，日志 $LOG"
  else
    log "$ID agent 完成（需独立验证后才回写 done）"
    notify "Orca-待验证" "任务 $ID 实现完成，等待 Test&Verifier 复核；日志 $LOG"
  fi
done < <(printf '%s\n' "$IDS")

find "$LOG_DIR" -name 'run_*.log' -mtime +30 -delete 2>/dev/null || true
exit 0
