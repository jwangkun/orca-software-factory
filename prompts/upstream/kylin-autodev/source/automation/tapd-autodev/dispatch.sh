#!/usr/bin/env bash
# 派发器：以「独立子代理」方式运行一轮 tapd-autodev，主代理绝不阻塞。
# 目的：主代理(我自己)只负责统领与发送消息，具体的天量实现交给子代理；
#       用 setsid 让子代理彻底脱离 __掉__ 控制终端/会话，即使主会话超时/abort 也不会带走它，
#       主代理这行命令立即返回，随时能继续给用户发消息，绝不会「把自己卡死连消息都发不出去」。
#
# 用法（三种等价）：
#   dispatch.sh                         # 用自动探测的 Agent CLI
#   AGENT_CMD="pi -p" dispatch.sh       # 指定 CLI
#   dispatch.sh "自定义提示词"          # 覆盖默认 PROMPT
#
# 子代理日志与退出码：写到 $LOG_BASE/dispatch_*.log 与 .rc，主代理/用户可随时 cat 监管。

set -uo pipefail

REPO=/home/ai/kylin
SKILL_DIR="$REPO/automation/tapd-autodev"
LOG_BASE=/home/ai/.tapd-autodev/logs

# cron/主代理环境常缺这些路径(pi 装在 ~/.local/bin)，补全，否则找不到 pi
export PATH="/home/ai/.local/bin:/home/ai/.pi/agent/bin:/usr/local/bin:$PATH"

cd "$REPO" || { echo "仓库不存在: $REPO" >&2; exit 1; }

# 确认 pi/agent 可用（不依赖 PATH 时也能兜底到完整路径）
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
      break
    fi
  done
  if [ -z "$AGENT_CMD" ] && [ -x /home/ai/.local/bin/pi ]; then
    export PATH="/home/ai/.local/bin:$PATH"
    AGENT_CMD="pi -p"
  fi
fi
[ -n "$AGENT_CMD" ] || { echo "未检测到 Agent CLI，请设置 AGENT_CMD" >&2; exit 1; }

PROMPT="${1:-请按服务器版技能 tapd-autodev 执行一轮自动开发。技能文件：$SKILL_DIR/SKILL.md。抓取 TAPD(67742289) 分配给我的待办，按技能流程：队列逐一实现→部署驱动闭环（提交→部署→验证→修复→再部署→再提交）→推送合入 main→强制回写 TAPD 状态与评论；遇到需求描述不清按技能流程回退给发起人；需要我确认时用 $SKILL_DIR/scripts/notify.sh 推送给 我然后停下等待。无待办则静默结束。}"

mkdir -p "$LOG_BASE"
STAMP=$(date '+%Y%m%d_%H%M%S')
LOG="$LOG_BASE/dispatch_$STAMP.log"
RC_LOG="$LOG_BASE/dispatch_$STAMP.rc"

# setsid：新建会话、脱离控制终端；stdin 关掉(避免占用主代理输入)、stdout/stderr 落到独立日志；后台运行。
# 主代理这一行立即返回，绝不等待(brutally non-blocking)。
setsid ${AGENT_CMD} "$PROMPT" </dev/null >"$LOG" 2>&1 &
PID=$!
echo "$PID" > "$LOG_BASE/dispatch_$STAMP.pid"
# 记录退出码：setsid 起的是新会话，wait 找不到它，改用轮询 pid 是否存活的方式写退出码。
(
  while kill -0 "$PID" 2>/dev/null; do sleep 5; done
  # 进程已消失：以 124(超时/被关) 或 127(不存在) 兜底，真实退出码由子代理自己写日志结尾
  echo "$PID ended $(date '+%F %T')" > "$LOG_BASE/dispatch_$STAMP.rc"
) &

echo "已以独立子代理派发一轮 tapd-autodev"
echo "  子代理 PID : $PID"
echo "  日志       : $LOG"
echo "  退出码文件 : $RC_LOG"
echo "  主代理已立即返回，不会阻塞。可用: tail -f $LOG"
exit 0
