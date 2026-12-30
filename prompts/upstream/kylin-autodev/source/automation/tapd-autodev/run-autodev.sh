#!/usr/bin/env bash
# 服务器端定时任务入口（cron 每小时调用）
# 职责：cd 仓库 → 防重叠(flock) → 调用 pi/任意 Agent 执行 tapd-autodev skill 一轮 → 记日志 → 失败推送通知
# crontab： 0 * * * * /home/ai/kylin/automation/tapd-autodev/run-autodev.sh

set -uo pipefail

REPO=/home/ai/kylin
SKILL_DIR="$REPO/automation/tapd-autodev"
LOG_BASE=/home/ai/.tapd-autodev/logs
LOCK=/tmp/tapd-autodev.lock

# cron 环境常缺这些路径(pi 装在 ~/.local/bin)，补全，否则找不到 pi
# 与 dispatch.sh 保持一致的 PATH 处理
export PATH="/home/ai/.local/bin:/home/ai/.pi/agent/bin:/usr/local/bin:$PATH"
# 直接指定 Agent CLI 为 pi，避免上方探测失败导致整轮静默失败
AGENT_CMD="${AGENT_CMD:-pi -p}"

# --- 防重叠 ---
exec 9>"$LOCK"
if ! flock -n 9; then
  mkdir -p "$LOG_BASE"
  echo "$(date '+%F %T') 上一轮仍在运行，跳过本轮" >>"$LOG_BASE/skip.log"
  exit 0
fi

mkdir -p "$LOG_BASE"
STAMP=$(date '+%Y%m%d_%H%M')
LOG="$LOG_BASE/run_$STAMP.log"
echo "===== $(date '+%F %T') 本轮开始 =====" >"$LOG"

cd "$REPO" || { echo "仓库不存在: $REPO" >>"$LOG"; exit 1; }
echo "cwd=$(pwd) branch=$(git branch --show-current 2>/dev/null)" >>"$LOG"
git fetch origin --prune >>"$LOG" 2>&1 || echo "git fetch 失败（不影响本轮）" >>"$LOG"

# --- 确定 Agent CLI 命令：默认找 pi，其次是 zcode/claude/opencode/codebuddy ---
# 如果你的 pi 启动命令不同，直接改这行，例如： AGENT_CMD="pi -p" 或 AGENT_CMD="python3 /home/ai/pi/run.py"
AGENT_CMD="${AGENT_CMD:-}"
if [ -z "$AGENT_CMD" ]; then
  for c in pi zcode claude opencode codebuddy; do
    if command -v "$c" >/dev/null 2>&1; then
      case "$c" in
        claude)    AGENT_CMD="claude -p" ;;
        opencode)  AGENT_CMD="opencode run" ;;
        codebuddy) AGENT_CMD="codebuddy -p" ;;
        *)         AGENT_CMD="$c -p" ;;
      esac
      echo "检测到 Agent CLI: $AGENT_CMD" >>"$LOG"
      break
    fi
  done
fi
if [ -z "$AGENT_CMD" ]; then
  echo "错误：未检测到 pi/zcode/claude/opencode/codebuddy。请在 run-autodev.sh 里设置 AGENT_CMD。" >>"$LOG"
  "$SKILL_DIR/scripts/notify.sh" "麒麟AI-自动化配置错误" "服务器未检测到 Agent CLI，请在 run-autodev.sh 设置 AGENT_CMD（日志 $LOG）" markdown || true
  exit 1
fi

# --- 用 Agent 执行一轮（显式给出 skill 文件路径，凭据已内联无需任何配置文件）---
PROMPT="请按服务器版技能 tapd-autodev 执行一轮自动开发。技能文件：$SKILL_DIR/SKILL.md。抓取 TAPD(67742289) 分配给我的待办，按技能流程：队列逐一实现→部署驱动闭环（提交→部署→验证→修复→再部署→再提交）→推送合入 main→强制回写 TAPD 状态与评论；遇到需求描述不清按技能流程回退给发起人；需要我确认时用 $SKILL_DIR/scripts/notify.sh 推送给 我然后停下等待。无待办则静默结束。"

echo "命令: $AGENT_CMD <<< $PROMPT" >>"$LOG"

# --- 限流退避重试 ---
# 模型平台并发档位有限，cron 轮与交互会话共用时易收到 429(concurrency_limited/rate_limit_error)，
# 原先一次失败就 exit，导致整轮空转（如 2026-09-20 05:00 轮“认领后即被打断”）。
# 命中限流时按 60s→120s→240s 退避重试，最多 3 次（可用 MAX_RATE_RETRIES 覆盖）。
MAX_RATE_RETRIES="${MAX_RATE_RETRIES:-3}"
BACKOFFS=(60 120 240)
attempt=0
RC=0
while :; do
  attempt=$((attempt + 1))
  ATTEMPT_OUT="$(mktemp)"
  echo "----- 尝试 #$attempt $(date '+%F %T') -----" >>"$LOG"
  $AGENT_CMD "$PROMPT" >"$ATTEMPT_OUT" 2>&1
  RC=$?
  cat "$ATTEMPT_OUT" >>"$LOG"

  if [ "$RC" -eq 0 ]; then
    rm -f "$ATTEMPT_OUT"
    break
  fi
  if grep -qE 'concurrency_limited|rate_limit_error' "$ATTEMPT_OUT" && [ "$attempt" -le "$MAX_RATE_RETRIES" ]; then
    WAIT_S="${BACKOFFS[$((attempt - 1))]:-240}"
    echo "$(date '+%F %T') 命中模型平台限流(429)，第 $attempt 次尝试失败，${WAIT_S}s 后重试" >>"$LOG"
    rm -f "$ATTEMPT_OUT"
    sleep "$WAIT_S"
    continue
  fi
  rm -f "$ATTEMPT_OUT"
  break
done
echo "===== $(date '+%F %T') agent 退出码 $RC (共尝试 $attempt 次) =====" >>"$LOG"

if [ "$RC" -ne 0 ]; then
  "$SKILL_DIR/scripts/notify.sh" "麒麟AI-自动化失败" "服务器定时任务 $STAMP 轮执行失败(exit=$RC)，日志 $LOG" markdown || true
fi

find "$LOG_BASE" -name 'run_*.log' -mtime +30 -delete 2>/dev/null || true
exit "$RC"
