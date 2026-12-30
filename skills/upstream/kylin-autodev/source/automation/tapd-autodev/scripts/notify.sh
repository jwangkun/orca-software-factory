#!/usr/bin/env bash
# 聚合云推（juhe）消息推送脚本（服务器/本机通用）
# 用法: notify.sh "<标题(≤20字符)>" "<内容(≤4000字符)>" [doc_type=txt|html|json|markdown]
set -euo pipefail

TITLE="${1:?标题必填}"
CONTENT="${2:?内容必填}"
DOC_TYPE="${3:-markdown}"

SERVICE_ID=<JUHE_SERVICE_ID>
TOKEN=<JUHE_PUSH_TOKEN>

if [ "${#TITLE}" -gt 20 ]; then TITLE="${TITLE:0:19}"; fi

RESP=$(curl -sS --max-time 30 -X POST "https://tui.juhe.cn/api/plus/pushApi" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "token=${TOKEN}" \
  --data-urlencode "service_id=${SERVICE_ID}" \
  --data-urlencode "title=${TITLE}" \
  --data-urlencode "content=${CONTENT}" \
  --data-urlencode "doc_type=${DOC_TYPE}" 2>&1) || { echo "notify: 请求失败: $RESP" >&2; exit 1; }

echo "$RESP"
[[ "$RESP" == *'"code":200'* ]] && exit 0
exit 1
