#!/usr/bin/env bash
# 部署漂移对账适配器（通用化 Kylin deploy-drift.sh 契约）
# 一个项目通过 adapters/deploy/<project>.sh 实现：
#   check   只报告漂移（有漂移返回 1）
#   apply   对账并补部署漂移模块
#   force <module...>  强制重建/重发
#   verify  线上验证（必须真 200，30x 跟随到最终结果）
# 通用实现读取 ORCA_DEPLOY_SPEC（JSON）配置模块 → 检测方式（docker compose 容器 StartedAt / 前端目录 mtime）。
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$DIR/../lib/common.sh"

SPEC="${ORCA_DEPLOY_SPEC:-$PWD/deploy.spec.json}"
[ -f "$SPEC" ] || { echo "找不到部署规格: ${SPEC}（模板见 templates/deploy.spec.json）" >&2; exit 1; }

cmd="${1:-check}"; shift || true
log "deploy($cmd) spec=$SPEC"

# 漂移判定：main 最后提交时间 > 已部署时间 + 3 秒
is_drift() { [ "${1:-0}" -gt 0 ] && [ "${2:-0}" -gt 0 ] && [ "$1" -gt $(( $2 + 3 )) ]; }
commit_epoch() { git -C "${ORCA_REPO_DIR:-$PWD}" log -1 --format=%ct "${ORCA_BASE_BRANCH:-main}" -- "$1" 2>/dev/null || echo 0; }

case "$cmd" in
  check)
    drifted=0
    while IFS=$'\t' read -r name kind target; do
      [ -z "$name" ] && continue
      ce=$(commit_epoch "$target")
      if [ "$kind" = docker ]; then
        cid=$(docker compose -f "${ORCA_COMPOSE_FILE:-deploy/docker-compose/docker-compose.yml}" ps -q "$name" 2>/dev/null || true)
        [ -z "$cid" ] && { log "SKIP $name 未运行"; continue; }
        de=$(date -u -d "$(docker inspect -f '{{.State.StartedAt}}' "$cid")" +%s 2>/dev/null || echo 0)
      else
        de=$(stat -c %Y "$name" 2>/dev/null || stat -f %m "$name" 2>/dev/null || echo 0)
      fi
      if is_drift "$ce" "$de"; then echo "DRIFT $name commit=$ce deployed=$de"; drifted=1; else log "OK $name"; fi
    done < <(jq -r '.modules[]? | [.name,.kind,(.path // .service)] | @tsv' "$SPEC")
    exit "$drifted" ;;
  apply|force)
    log "apply/force 需项目脚本实现（参考 templates/deploy-drift-agent.md 与 Kylin source 脚本）"
    "$DIR/../lib/notify.sh" stdout "部署漂移" "adapter $cmd 未实现：请为项目提供 adapters/deploy/<project>.sh" text || true
    exit 3 ;;
  verify)
    while IFS= read -r url; do
      code=$(curl -sS -L --max-time 20 -o /dev/null -w '%{http_code}' -H 'Accept: */*' "$url" 2>/dev/null || echo 000)
      echo "$url -> $code"
      [ "$code" = "200" ] || exit 1
    done < <(jq -r '.verify_urls[]?' "$SPEC") ;;
  *) echo "用法: $0 {check|apply|force|verify}" >&2; exit 2 ;;
esac
