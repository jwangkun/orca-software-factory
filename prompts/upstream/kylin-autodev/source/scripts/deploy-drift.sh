#!/usr/bin/env bash
#
# 部署漂移对账 —— 解决「代码已合入 main，但线上运行态还是旧版本」。
#
# 背景：本项目既有自动开发闭环，也有人工直接 commit/push 到 main 的路径。
#       人工提交绕过了「提交→部署→验证」，导致 TAPD 已 resolved、线上却是旧代码
#       （如 2026-09-25 的 #1008920/#1008924/#1008925/#1008931）。
#
# 做法：逐个模块比较「main 上最后一次改动时间」与「该模块当前运行态时间」
#       - 后端：容器 StartedAt（docker compose）
#       - 前端：/opt/kylin/frontend/<目标> 目录 mtime
#       发现落后即视为漂移；--apply 时只重建/重发漂移的模块。
#
# 用法：
#   bash scripts/deploy-drift.sh            # 只对账，报告漂移；有漂移退出码 1
#   bash scripts/deploy-drift.sh --check    # 同上
#   bash scripts/deploy-drift.sh --apply    # 对账并自动部署漂移模块
#   bash scripts/deploy-drift.sh --force ai-relay mcp-gateway   # 不比对，强制重建指定后端服务
#   bash scripts/deploy-drift.sh --force admin                  # 不比对，强制重发指定前端目标
#
# 被调用方：.githooks/post-merge（git pull/merge 到 main 后后台触发）
#           cron（每 10 分钟兜底）
#           也可人工执行。
#
set -uo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
COMPOSE="$REPO/deploy/docker-compose/docker-compose.yml"
FRONT_ROOT=/opt/kylin/frontend
LOG_DIR="${HOME}/.tapd-autodev/logs"
LOG="$LOG_DIR/deploy-drift.log"
LOCK="/tmp/kylin-deploy-drift.lock"
NOTIFY="$REPO/automation/tapd-autodev/scripts/notify.sh"

MODE="${1:---check}"
shift || true
FORCE_SVCS=("$@")
mkdir -p "$LOG_DIR"

# 防递归：post-merge 钩子检测到本变量为真时直接退出，避免 pull 触发钩子再 pull
if [ "${KYLIN_DEPLOY_DRIFT_RUNNING:-}" = "1" ]; then
  echo "[deploy-drift] 已在运行中，跳过嵌套调用"
  exit 0
fi
export KYLIN_DEPLOY_DRIFT_RUNNING=1

log() { echo "[$(date '+%F %T %z')] $*" | tee -a "$LOG"; }

# 说明：kylin-common / 根 pom.xml 的改动会影响"声明了该依赖"的服务，
#       但无法低成本判断影响面，且误报会导致大面积无谓重建。因此本脚本
#       只对"模块自身目录"做主判据；common/pom 变更请按全量发布处理（见文末）。

# 后端：compose 服务名 -> 模块目录
BACKEND_PAIRS=(
  "api-gateway:kylin-api-gateway"
  "ai-relay:kylin-ai-relay"
  "auth-service:kylin-auth-service"
  "mcp-gateway:kylin-mcp-gateway"
  "mcp-server:kylin-mcp-server"
  "mcp-tstc-server:kylin-mcp-tstc-server"
  "mcp-pms-server:kylin-mcp-server-pms"
  "agent-service:kylin-agent-service"
  "agent-client:kylin-agent-client"
  "skill-market:kylin-skill-market"
  "knowledge-base:kylin-knowledge-base"
  "observability:kylin-observability"
  "smart-admin:kylin-admin"
)

# 前端：部署目标 -> 模块目录(或具体文件) -> 线上目录
FRONTEND_PAIRS=(
  "admin:kylin-ui:$FRONT_ROOT/admin"
  "client:kylin-agent-client-ui:$FRONT_ROOT/client"
  "skillhub:kylin-skill-portal:$FRONT_ROOT/skillhub"
  "landing:kylin-ui/public/landing.html:$FRONT_ROOT/landing/index.html"
)

# 返回某组路径在 main 上最后一次提交的 epoch（无则 0）
last_commit_epoch() {
  local paths=("$@")
  local ct
  ct=$(git -C "$REPO" log -1 --format=%ct main -- "${paths[@]}" 2>/dev/null)
  echo "${ct:-0}"
}

# 后端：排除 src/test，测试代码不进运行时 jar，不应触发重建
backend_commit_epoch() {
  local mod="$1" ct
  ct=$(git -C "$REPO" log -1 --format=%ct main -- "$mod" ":(exclude)$mod/src/test" 2>/dev/null)
  echo "${ct:-0}"
}

epoch_of_iso() {
  local iso="$1"
  # 形如 2026-09-23T09:05:26.82060806Z
  date -u -d "$iso" +%s 2>/dev/null || echo 0
}

# 判定漂移：提交时间显著晚于部署时间（留 3 秒构建竞态容差）
is_drift() {
  local commit_epoch="$1" deploy_epoch="$2"
  [ "$commit_epoch" -gt 0 ] && [ "$deploy_epoch" -gt 0 ] && [ "$commit_epoch" -gt $((deploy_epoch + 3)) ]
}

# ---------- 后端 ----------
check_backend() {
  local svc="$1" mod="$2"
  local cid deploy_iso deploy_epoch commit_epoch
  cid=$(docker compose -f "$COMPOSE" ps -q "$svc" 2>/dev/null)
  if [ -z "$cid" ]; then
    return 1  # 未运行，不在本脚本职责内
  fi
  deploy_iso=$(docker inspect -f '{{.State.StartedAt}}' "$cid" 2>/dev/null)
  deploy_epoch=$(epoch_of_iso "$deploy_iso")
  commit_epoch=$(backend_commit_epoch "$mod")
  if is_drift "$commit_epoch" "$deploy_epoch"; then
    echo "$svc|$mod|$commit_epoch|$deploy_epoch"
  fi
}

build_backend_module() {
  local mod="$1"
  if [ "$mod" = "kylin-admin" ]; then
    ( cd "$REPO/kylin-admin" && mvn -q clean package -DskipTests )
  else
    ( cd "$REPO" && mvn -q -pl "$mod" -am package -DskipTests )
  fi
}

apply_backend() {
  local svc="$1" mod="$2"
  log "  → 重建后端 $svc（模块 $mod）"
  if ! build_backend_module "$mod"; then
    log "  ✗ 构建失败：$mod（保留旧容器，等待下次重试）"
    return 1
  fi
  if docker compose -f "$COMPOSE" build "$svc" >>"$LOG" 2>&1 \
     && docker compose -f "$COMPOSE" up -d "$svc" >>"$LOG" 2>&1; then
    log "  ✓ $svc 已重建并启动"
    return 0
  fi
  log "  ✗ $svc 镜像构建/启动失败"
  return 1
}

# ---------- 前端 ----------
check_frontend() {
  local target="$1" mod="$2" dir="$3"
  local deploy_epoch commit_epoch
  { [ -d "$dir" ] || [ -f "$dir" ]; } || return 1
  deploy_epoch=$(stat -c %Y "$dir" 2>/dev/null || echo 0)
  commit_epoch=$(last_commit_epoch "$mod")
  if is_drift "$commit_epoch" "$deploy_epoch"; then
    echo "$target|$mod|$commit_epoch|$deploy_epoch"
  fi
}

apply_frontend() {
  local target="$1"
  log "  → 重新发版前端 $target"
  if bash "$REPO/scripts/deploy-frontends.sh" "$target" >>"$LOG" 2>&1; then
    log "  ✓ 前端 $target 已发版"
    return 0
  fi
  log "  ✗ 前端 $target 发版失败"
  return 1
}

# ---------- 主流程 ----------
drifted_backend=()
drifted_frontend=()

log "===== 部署漂移对账开始（mode=$MODE）====="

# 自动部署前先同步远端，确保人工 push 到 main 的提交也能被纳入
if [ "$MODE" = "--apply" ] || [ "$MODE" = "--force" ]; then
  log "同步 origin/main ..."
  if git -C "$REPO" fetch origin main >>"$LOG" 2>&1 && \
     git -C "$REPO" pull --ff-only origin main >>"$LOG" 2>&1; then
    log "已同步至 $(git -C "$REPO" rev-parse --short main)"
  else
    log "同步失败（可能有本地改动），按当前 main 继续"
  fi
fi

for pair in "${BACKEND_PAIRS[@]}"; do
  svc="${pair%%:*}"; mod="${pair#*:}"
  row=$(check_backend "$svc" "$mod")
  if [ -n "$row" ]; then
    drifted_backend+=("$row")
    log "漂移[后端] $svc <= $mod"
  fi
done

for pair in "${FRONTEND_PAIRS[@]}"; do
  target="${pair%%:*}"; rest="${pair#*:}"; mod="${rest%%:*}"; dir="${rest#*:}"
  row=$(check_frontend "$target" "$mod" "$dir")
  if [ -n "$row" ]; then
    drifted_frontend+=("$row")
    log "漂移[前端] $target <= $mod"
  fi
done

# --force：不比对，直接重建指定后端服务 / 重发指定前端目标（用于 common/pom 等高影响面变更）
if [ "$MODE" = "--force" ]; then
  drifted_backend=(); drifted_frontend=()
  for name in "${FORCE_SVCS[@]}"; do
    matched=""
    for pair in "${BACKEND_PAIRS[@]}"; do
      svc="${pair%%:*}"; mod="${pair#*:}"
      if [ "$svc" = "$name" ]; then
        drifted_backend+=("$svc|$mod|0|0")
        log "强制部署[后端] $svc <= $mod"
        matched=1
      fi
    done
    for pair in "${FRONTEND_PAIRS[@]}"; do
      target="${pair%%:*}"; rest="${pair#*:}"; mod="${rest%%:*}"
      if [ "$target" = "$name" ]; then
        drifted_frontend+=("$target|$mod|0|0")
        log "强制发版[前端] $target <= $mod"
        matched=1
      fi
    done
    [ -z "$matched" ] && log "⚠️ --force 未知服务/目标：$name"
  done
fi

total=$(( ${#drifted_backend[@]} + ${#drifted_frontend[@]} ))
if [ "$total" -eq 0 ]; then
  log "无漂移：main 与运行态一致 ✅"
  exit 0
fi

log "共发现 $total 处漂移（后端 ${#drifted_backend[@]} / 前端 ${#drifted_frontend[@]}）"

if [ "$MODE" != "--apply" ] && [ "$MODE" != "--force" ]; then
  log "仅对账模式（--check）：未执行部署。加 --apply 自动修复。"
  exit 1
fi

# 并发保护：同一时间只允许一个部署漂移任务
exec 9>"$LOCK"
if ! flock -n 9; then
  log "已有 deploy-drift 在运行，本次跳过"
  exit 0
fi

ok_count=0; fail_count=0
for row in "${drifted_backend[@]}"; do
  IFS='|' read -r svc mod _ _ <<<"$row"
  if apply_backend "$svc" "$mod"; then ok_count=$((ok_count+1)); else fail_count=$((fail_count+1)); fi
done
for row in "${drifted_frontend[@]}"; do
  IFS='|' read -r target mod _ _ <<<"$row"
  if apply_frontend "$target"; then ok_count=$((ok_count+1)); else fail_count=$((fail_count+1)); fi
done

log "部署完成：成功 $ok_count / 失败 $fail_count"

# common / 根 pom 变更影响面大，本脚本不自动处理，只做近期提醒
_ce=$(last_commit_epoch kylin-common pom.xml)
_now=$(date +%s)
if [ "$_ce" -gt 0 ] && [ $((_now - _ce)) -lt 604800 ]; then
  log "注意：最近 7 天内 kylin-common / 根 pom.xml 有变更，如相关服务未全量重建请执行：cd deploy/docker-compose && ./start.sh"
fi

if [ -x "$NOTIFY" ] && { [ "$ok_count" -gt 0 ] || [ "$fail_count" -gt 0 ]; }; then
  "$NOTIFY" "麒麟AI-部署漂移自动修复" \
    "检测到 main 与运行态漂移 $total 处，已自动部署：成功 $ok_count，失败 $fail_count。详见 deploy-drift.log。" \
    markdown >/dev/null 2>&1 || true
fi

[ "$fail_count" -eq 0 ]
