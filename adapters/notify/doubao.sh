#!/usr/bin/env bash
# 豆包（Doubao）通知通道：纯文本；不发送任何视频/图片/文件载荷。
# 发送方式：环境变量 DOUBAOWEBHOOK_URL（若有官方/自建 webhook）或 DOUBAO_NOTIFY_CMD（自定义命令，参数为纯文本）。
# 若两者都没有，则降级写入 ~/.orca-software-factory/notify-doubao.log（不假装已发出）。
set -euo pipefail
TITLE="${1:?title}"; CONTENT="${2:?content}"; DOCTYPE="${3:-text}"
TEXT="[$TITLE] $CONTENT"
if [ -n "${DOUBAO_NOTIFY_CMD:-}" ]; then
  set -- $DOUBAO_NOTIFY_CMD "$TEXT"; exec "$@"
fi
if [ -n "${DOUBAO_WEBHOOK_URL:-}" ]; then
  curl -sS --max-time 30 -X POST "$DOUBAO_WEBHOOK_URL" -H 'Content-Type: application/json' \
    -d "$(jq -nc --arg t "$TEXT" '{text:$t}')"
  exit $?
fi
LOG="${HOME}/.orca-software-factory/notify-doubao.log"
mkdir -p "$(dirname "$LOG")"
echo "[$(date '+%F %T')] $TEXT" >> "$LOG"
echo "doubao: 未配置 DOUBAO_NOTIFY_CMD 或 DOUBAO_WEBHOOK_URL；已降级写日志 $LOG" >&2
exit 0
