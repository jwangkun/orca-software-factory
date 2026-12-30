#!/usr/bin/env bash
# install-prompts.sh — 按 bots/manifest.json 把 Prompt 包安装到本机 Orca Bot / Claude Code skills
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOTS_DIR="${ORCA_BOTS_DIR:-$HOME/.orca/bots}"
CLAUDE_SKILLS_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
CHECK_ONLY=0
ONLY_BOT=""

usage() {
  cat <<'EOF'
用法: ./scripts/install-prompts.sh [--check] [--bot <bot-id>]
  --check   只打印将要复制的条目，不写盘
  --bot     只安装指定 bot_id（见 bots/manifest.json）
环境变量:
  ORCA_BOTS_DIR       默认 ~/.orca/bots
  CLAUDE_SKILLS_DIR   默认 ~/.claude/skills
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check) CHECK_ONLY=1; shift ;;
    --bot) ONLY_BOT="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown arg: $1" >&2; usage; exit 2 ;;
  esac
done

command -v jq >/dev/null || { echo "需要 jq" >&2; exit 1; }
MANIFEST="$ROOT/bots/manifest.json"
[[ -f "$MANIFEST" ]] || { echo "找不到 $MANIFEST" >&2; exit 1; }

BOT_IDS=$(jq -r '.bots | keys[]' "$MANIFEST")
if [[ -n "$ONLY_BOT" ]]; then
  echo "$BOT_IDS" | grep -qx "$ONLY_BOT" || { echo "未知 bot-id: $ONLY_BOT" >&2; exit 2; }
  BOT_IDS="$ONLY_BOT"
fi

# Bot 目录名映射（来自本机 orca bot list / ~/.orca/bots）
declare -A BOT_PATHS=(
  [chief]=chief
  [fullstack-engineer]=fullstack
  [test-verifier]=test-verifier
  [pr-reviewer]=pull-request-review
  [bug-investigator]=bug-investigation
  [architect]=architect
  [pm-design]=pm-design
  [ops-steward]=bot
  [content-officer]=bot-3
  [ai-opportunity]=slack
  [support-team]=bot-2
)

copy_item() {
  local src="$1" dst="$2"
  [[ -e "$src" ]] || { echo "缺失 Prompt: $src" >&2; return 1; }
  if [[ "$CHECK_ONLY" -eq 1 ]]; then echo "  [check] $src -> $dst"; return 0; fi
  mkdir -p "$(dirname "$dst")"
  if [[ -d "$src" ]]; then
    rm -rf "$dst"
    cp -R "$src" "$dst"
  else
    cp "$src" "$dst"
  fi
  echo "  [ok] $dst"
}

for bot in $BOT_IDS; do
  name=$(jq -r --arg b "$bot" '.bots[$b].orca_name' "$MANIFEST")
  bot_dir="${BOT_PATHS[$bot]:-$bot}"
  target="$BOTS_DIR/$bot_dir/prompts"
  echo "=== $name ($bot) -> $target ==="
  mkdir -p "$target"
  # 写分配卡与清单
  copy_item "$ROOT/bots/$bot.md" "$target/ALLOCATION.md"
  if [[ "$CHECK_ONLY" -eq 0 ]]; then
    jq --arg b "$bot" '{bot:$b, orca_name:.bots[$b].orca_name, core:.bots[$b].core, on_demand:.bots[$b].on_demand, permissions:{auto:.bots[$b].auto,confirm:.bots[$b].confirm,forbidden:.bots[$b].forbidden}}' "$MANIFEST" > "$target/manifest.json"
  fi
  while IFS= read -r item; do
    [[ -z "$item" ]] && continue
    rel="${item#prompts/}"
    copy_item "$ROOT/$item" "$target/$rel"
  done < <(jq -r --arg b "$bot" '.bots[$b].core[], .bots[$b].on_demand[]' "$MANIFEST")
  if [[ "$CHECK_ONLY" -eq 0 ]]; then
    cp "$ROOT/prompts/INDEX.md" "$target/INDEX.md"
  fi
done

echo "=== 主协议 -> $CLAUDE_SKILLS_DIR/orca-software-factory ==="
copy_item "$ROOT/SKILL.md" "$CLAUDE_SKILLS_DIR/orca-software-factory/SKILL.md"
copy_item "$ROOT/templates" "$CLAUDE_SKILLS_DIR/orca-software-factory/templates"
copy_item "$ROOT/prompts/core" "$CLAUDE_SKILLS_DIR/orca-software-factory/prompts/core"

echo "完成。$( [[ $CHECK_ONLY -eq 1 ]] && echo '（仅检查，未写盘）' || echo '（已写入）' )"
