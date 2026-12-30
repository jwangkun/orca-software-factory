#!/usr/bin/env bash
# 通知适配器统一入口。
#   notify.sh <channel> "<title>" "<content>" [doc_type]
#   notify.sh --list            列出通道与能力
#   notify.sh --supports <channel> <type>   返回 0/1（type: text|markdown|html|image|video）
# 能力以 capabilities.json 为准；不支持的类型返回 2 并给出替代方式，不做静默降级。
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CAP="$DIR/capabilities.json"

if [ "${1:-}" = "--list" ]; then
  jq -r '.channels | to_entries[] | "\(.key)\t\(.value.supports|join(","))\t拒绝: \(.value.rejects|join(",") // "-")"' "$CAP"
  exit 0
fi
if [ "${1:-}" = "--supports" ]; then
  ch="${2:?channel}"; typ="${3:?type}"
  if jq -e --arg c "$ch" --arg t "$typ" '.channels[$c].supports | index($t) != null' "$CAP" >/dev/null; then exit 0; else exit 1; fi
fi

CH="${1:?channel}"; TITLE="${2:?title}"; CONTENT="${3:?content}"; DOCTYPE="${4:-markdown}"
jq -e --arg c "$CH" '.channels[$c] != null' "$CAP" >/dev/null || { echo "未知通道: ${CH}（--list 查看）" >&2; exit 2; }

# 视频/图像载荷校验：豆包等通道明确不支持
case "$DOCTYPE" in
  video|mp4|image|png|jpg|gif)
    if ! jq -e --arg c "$CH" --arg t "$DOCTYPE" '.channels[$c].supports | index($t) != null' "$CAP" >/dev/null; then
      echo "通道 ${CH} 不支持 ${DOCTYPE}；请改为发送文本摘要 + 证据路径/链接（证据留在 artifacts/verify-<date>/）" >&2
      exit 2
    fi ;;
esac

exec "$DIR/$CH.sh" "$TITLE" "$CONTENT" "$DOCTYPE"
