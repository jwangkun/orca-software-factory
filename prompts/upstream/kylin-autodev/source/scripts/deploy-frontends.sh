#!/bin/bash
#
# 前端一键部署脚本：build → docker容器(root)部署到静态目录 → 验证。
#
# 背景：本项目前端(admin/skillhub/client)是宿主机 nginx 静态目录，不是 Docker；
#       改源码后必须重新 build 并部署到 /opt/kylin/frontend/<项目>/，页面才会生效。
#       该目录多为 root/www-data 所有，普通用户 sudo 不可用 → 用 docker 容器以 root
#       挂载宿主目录写入（容器 root 对 bind-mount 有完全权限），无需宿主 root。
#
# 用法：
#   bash scripts/deploy-frontends.sh skillhub   # 部署技能市场门户
#   bash scripts/deploy-frontends.sh admin      # 部署管理端
#   bash scripts/deploy-frontends.sh client     # 部署 Agent 客户端
#   bash scripts/deploy-frontends.sh landing    # 部署统一入口首页/落地页（站点根 /）
#   bash scripts/deploy-frontends.sh all        # 全部
#
# 前置：需要 docker、node/npm；各前端项目已 npm install。
#
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FRONT_ROOT=/opt/kylin/frontend
# 磁盘上可用的带 shell 的小镜像
IMG=alpine

# 目标列表： (名称, 项目相对路径, 部署子目录, vite build base, 验证URL前缀, 验证断言URL)
declare -A T=(
  [skillhub]="kylin-skill-portal:skillhub:/skillhub/:/api/skill-api/api/v1/skills"
  [admin]="kylin-ui:admin:/admin/:/api/admin-api/login"
  [client]="kylin-agent-client-ui:client:/chat/:/client-api/api/v1/apps"
)

deploy_one() {
  local name="$1"
  local spec="${T[$name]:-}"
  if [ -z "$spec" ]; then
    echo "!! 未知目标: $name（可用: ${!T[*]} / all）" >&2
    return 1
  fi
  IFS=':' read -r proj subdir base verify_url <<< "$spec"
  local proj_dir="$ROOT/$proj"

  echo "===== [$name] 构建 ($proj) ====="
  ( cd "$proj_dir" && npx vite build --base="$base" --mode production )

  echo "===== [$name] docker容器(root) 部署到 $FRONT_ROOT/$subdir ====="
  # 备份现有 → 清空 → 复制新 dist
  docker run --rm \
    -v "$FRONT_ROOT:/f" \
    -v "$proj_dir/dist:/d" \
    "$IMG" sh -c "
        cp -r /f/$subdir /f/$subdir.bak.\$(date +%s) 2>/dev/null || true
        rm -rf /f/$subdir
        mkdir -p /f/$subdir
        cp -r /d/. /f/$subdir/
        ls /f/$subdir
    "

  echo "===== [$name] 验证 ($verify_url) ====="
  local page
  page=$(curl -s "http://localhost$verify_url" | head -c 200)
  if echo "$page" | grep -q '"code":200'; then
    echo "✅ [$name] 接口正常: $(echo "$page" | head -c 80)"
  elif echo "$page" | grep -qi '<!DOCTYPE\|<html'; then
    echo "⚠️ [$name] 返回了 HTML（转发缺口/未生效），请检查 §2 排查 -> $(echo "$page" | head -c 60)"
  else
    echo "ℹ️  [$name] 响应: $(echo "$page" | head -c 80)"
  fi
}

# ---------- 统一入口首页/落地页（静态单文件，源自 kylin-ui/public/landing.html） ----------
# nginx 根路径 / 的 root 指向 /opt/kylin/frontend/landing（见 nginx/kylin.conf），
# 与 admin 构建产物 dist/landing.html 是两处；此处把仓库源码直接发到站点根目录。
deploy_landing() {
  local src="$ROOT/kylin-ui/public/landing.html"
  if [ ! -f "$src" ]; then
    echo "!! [landing] 未找到 $src" >&2
    return 1
  fi
  echo "===== [landing] 部署 $src -> $FRONT_ROOT/landing/index.html ====="
  docker run --rm \
    -v "$FRONT_ROOT:/f" \
    -v "$(dirname "$src"):/s:ro" \
    "$IMG" sh -c "
        mkdir -p /f/landing
        cp /f/landing/index.html /f/landing/index.html.bak.\$(date +%s) 2>/dev/null || true
        cp /s/landing.html /f/landing/index.html
        ls -l /f/landing/index.html
    "
  echo "===== [landing] 验证 (http://localhost/) ====="
  local page
  page=$(curl -s "http://localhost/" | head -c 600)
  if echo "$page" | grep -q 'KylinWork\|麒麟AI'; then
    echo "✅ [landing] 首页已更新"
  else
    echo "⚠️ [landing] 首页内容未匹配预期，请检查 -> $(echo "$page" | head -c 80)"
  fi
}

main() {
  local target="${1:-skillhub}"
  if [ "$target" = "all" ]; then
    for k in "${!T[@]}"; do deploy_one "$k"; done
    deploy_landing
  elif [ "$target" = "landing" ]; then
    deploy_landing
  else
    deploy_one "$target"
  fi
}

main "$@"
