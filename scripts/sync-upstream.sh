#!/usr/bin/env bash
# sync-upstream.sh — 刷新 vendored 上游 Prompt（pstack / poteto 仓库）
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PSTACK_VERSION="${PSTACK_VERSION:-0.15.51}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "=== pstack v$PSTACK_VERSION ==="
CACHE="$HOME/.claude/plugins/cache/cursor-plugins/pstack/$PSTACK_VERSION"
if [[ -d "$CACHE/skills" ]]; then
  rsync -a --delete "$CACHE/skills/" "$ROOT/prompts/pstack/skills/"
  rsync -a --delete "$CACHE/agents/" "$ROOT/prompts/pstack/agents/"
  rsync -a --delete "$CACHE/docs/" "$ROOT/prompts/pstack/docs/"
  cp "$CACHE/.claude-plugin/plugin.json" "$ROOT/prompts/pstack/plugin.json"
else
  echo "未找到本地 pstack 缓存，请先运行: claude plugin install pstack@cursor-plugins" >&2
  exit 1
fi

echo "=== poteto/noodle skills ==="
git clone --depth 1 -q https://github.com/poteto/noodle.git "$TMP/noodle"
rsync -a --delete "$TMP/noodle/.agents/skills/noodle/" "$ROOT/prompts/upstream/noodle/noodle-skill/"
rsync -a --delete "$TMP/noodle/.agents/skills/schedule/" "$ROOT/prompts/upstream/noodle/schedule/"
rsync -a --delete "$TMP/noodle/.agents/skills/execute/" "$ROOT/prompts/upstream/noodle/execute/"
rsync -a --delete "$TMP/noodle/defaults/adapters/" "$ROOT/prompts/upstream/noodle/adapters/"

echo "=== poteto/brainmaxxing skills ==="
git clone --depth 1 -q https://github.com/poteto/brainmaxxing.git "$TMP/brainmaxxing"
for s in reflect ruminate meditate plan review brain tdd unslop no-comments; do
  [[ -d "$TMP/brainmaxxing/.agents/skills/$s" ]] && rsync -a --delete "$TMP/brainmaxxing/.agents/skills/$s/" "$ROOT/prompts/upstream/brainmaxxing/$s/"
done

echo "=== 校验 ==="
"$ROOT/scripts/verify-repo.sh"
