#!/usr/bin/env bash
# 聚合云推（Juhe push）：title ≤20 字，content ≤4000 字，成功判定响应含 "code":200
set -euo pipefail
TITLE="${1:?title}"; CONTENT="${2:?content}"; DOCTYPE="${3:-markdown}"
if [ "${#TITLE}" -gt 20 ]; then TITLE="${TITLE:0:19}"; fi
if [ -z "${JUHE_SERVICE_ID:-}" ] || [ -z "${JUHE_PUSH_TOKEN:-}" ]; then echo "juhe: 缺少 JUHE_SERVICE_ID / JUHE_PUSH_TOKEN" >&2; exit 1; fi
RESP=$(curl -sS --max-time 30 -X POST "https://tui.juhe.cn/api/plus/pushApi" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "token=${JUHE_PUSH_TOKEN}" --data-urlencode "service_id=${JUHE_SERVICE_ID}" \
  --data-urlencode "title=${TITLE}" --data-urlencode "content=${CONTENT}" \
  --data-urlencode "doc_type=${DOCTYPE}" 2>&1) || { echo "juhe: 请求失败: $RESP" >&2; exit 1; }
echo "$RESP"
[[ "$RESP" == *'"code":200'* ]]
