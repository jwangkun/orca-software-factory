#!/usr/bin/env bash
# 服务器端一键安装（在服务器上执行，可重复执行/幂等）：
#   cd /home/ai/kylin/automation/tapd-autodev && bash setup-server.sh
# 完成：1) 装 tapd CLI(Linux,~/.local/bin 免 sudo) 2) TAPD 认证 3) 绑定工作区 4) 校验连通 5) 写入每小时 cron
set -euo pipefail

REPO=/home/ai/kylin
SKILL_DIR="$REPO/automation/tapd-autodev"
BIN_DIR="$HOME/.local/bin"
WORKSPACE_ID=67742289
ACCESS_TOKEN=<TAPD_ACCESS_TOKEN>

echo "==> 1/6 检查目录"
[ -d "$REPO" ] || { echo "仓库不存在: $REPO（先 git clone / git pull）"; exit 1; }
[ -d "$SKILL_DIR" ] || { echo "skill 目录不存在: $SKILL_DIR（先 git pull origin main）"; exit 1; }

echo "==> 2/6 安装 tapd CLI（Linux）"
mkdir -p "$BIN_DIR"
OS=linux
ARCH=$(uname -m | sed 's/x86_64/amd64/;s/aarch64/arm64/')
VER=1.0.0
if ! command -v tapd >/dev/null 2>&1; then
  # 将 <owner> 替换为实际仓库所有者或团队内部镜像地址
  curl -sSLo /tmp/tapd.tar.gz "https://github.com/<owner>/tapd-ai-cli/releases/download/v${VER}/tapd_${VER}_${OS}_${ARCH}.tar.gz"
  tar xzf /tmp/tapd.tar.gz -C /tmp tapd
  install -m 0755 /tmp/tapd "$BIN_DIR/tapd"
  rm -f /tmp/tapd /tmp/tapd.tar.gz
fi
if ! grep -q "$BIN_DIR" "$HOME/.bashrc" 2>/dev/null; then
  echo "export PATH=\"$BIN_DIR:\$PATH\"" >>"$HOME/.bashrc"
fi
export PATH="$BIN_DIR:$PATH"
command -v tapd && tapd --version || true

echo "==> 3/6 配置 TAPD 认证（~/.tapd.json，600）"
umask 077
cat >"$HOME/.tapd.json" <<EOF
{"access_token":"$ACCESS_TOKEN"}
EOF
chmod 600 "$HOME/.tapd.json"

echo "==> 4/6 绑定工作区（$REPO/.tapd.json）"
cat >"$REPO/.tapd.json" <<EOF
{"workspace_id":"$WORKSPACE_ID"}
EOF
chmod 600 "$REPO/.tapd.json"

echo "==> 5/6 校验连通"
tapd workspace info >/dev/null
echo "工作区 OK: 67742289 麒麟AI"

echo "==> 6/6 安装 git 钩子 + 写入 cron"
chmod +x "$SKILL_DIR/run-autodev.sh" "$SKILL_DIR/scripts/notify.sh" \
  "$REPO/scripts/deploy-drift.sh" "$REPO/.githooks/post-merge" 2>/dev/null || true

# 部署漂移钩子：main 更新（merge/pull）后自动重建/重发漂移模块
git -C "$REPO" config core.hooksPath .githooks

# 每小时自动开发 + 每 10 分钟部署漂移兜底对账（不依赖 TAPD 是否有待办）
CRON_AUTODEV="0 * * * * $SKILL_DIR/run-autodev.sh >> /home/ai/.tapd-autodev/logs/cron.log 2>&1"
CRON_DRIFT="*/10 * * * * $REPO/scripts/deploy-drift.sh --apply >> /home/ai/.tapd-autodev/logs/deploy-drift-cron.log 2>&1"
( crontab -l 2>/dev/null | grep -v "run-autodev.sh" | grep -v "deploy-drift.sh" ; echo "$CRON_AUTODEV" ; echo "$CRON_DRIFT" ) | crontab -
echo "crontab: $(crontab -l | grep -E 'run-autodev|deploy-drift')"

echo ""
echo "======================================================"
echo "安装完成 ✅"
echo "  tapd CLI:  $(command -v tapd)"
echo "  认证:      ~/.tapd.json（已写入）"
echo "  工作区:    $REPO/.tapd.json（67742289 麒麟AI）"
echo "  定时任务:  每小时整点 $SKILL_DIR/run-autodev.sh"
echo "             每 10 分钟 $REPO/scripts/deploy-drift.sh --apply（部署漂移兜底）"
echo "  git 钩子:  core.hooksPath=.githooks（main 更新后自动部署漂移）"
echo "  日志:      /home/ai/.tapd-autodev/logs/"
echo ""
echo "手工先跑一轮：  $SKILL_DIR/run-autodev.sh"
echo "看日志：        tail -f /home/ai/.tapd-autodev/logs/run_*.log"
echo "======================================================"
