#!/usr/bin/env bash
# verify-repo.sh — 校验 Skill 基础设施完整性、正本去重与权限分离
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
ERR=0
say() { printf '%-6s %s\n' "$1" "$2"; }
fail() { say FAIL "$1"; ERR=$((ERR+1)); }

# 已判定正本、保留为上游原貌参考但不分配给任何 Bot 的副本（见 docs/PROMPT-CANON.md）
SUPERSEDED=(
  "skills/upstream/noodle/skills/reflect"
  "skills/upstream/noodle/skills/unslop"
  "skills/upstream/noodle/skills/brain"
  "skills/upstream/noodle/skills/meditate"
  "skills/upstream/noodle/skills/plan"
  "skills/upstream/noodle/skills/review"
  "skills/upstream/noodle/skills/ruminate"
  "skills/pstack/skills/how"
)
is_superseded() {
  local p="$1" s
  for s in "${SUPERSEDED[@]}"; do [[ "$p" == "$s" ]] && return 0; done
  return 1
}

# 1. manifest 引用的每个 prompt 路径都存在
while IFS= read -r p; do
  [[ -z "$p" ]] && continue
  [[ -e "$p" ]] || fail "manifest 引用不存在: $p"
done < <(jq -r '.bots[].core[], .bots[].on_demand[]' bots/manifest.json)

# 2. 每个 bot 有分配卡；开源仓库不得包含已下线的两个角色
while IFS= read -r b; do
  [[ -f "bots/$b.md" ]] || fail "缺少分配卡: bots/$b.md"
done < <(jq -r '.bots | keys[]' bots/manifest.json)
for b in content-officer ai-opportunity; do
  jq -e --arg b "$b" '.bots[$b] == null' bots/manifest.json >/dev/null || fail "开源仓库不应包含角色: $b"
  [[ ! -f "bots/$b.md" ]] || fail "开源仓库不应包含分配卡: bots/$b.md"
done

# 3. 独立验证者规则
for p in skills/core/verify-gate; do
  for b in test-verifier pr-reviewer; do
    jq -e --arg b "$b" --arg p "$p" '.bots[$b].core | index($p) != null' bots/manifest.json >/dev/null \
      || fail "独立验证者 $b 缺少 $p"
  done
done
for p in skills/pstack/skills/create-verification-skill skills/pstack/skills/maintain-verification-skill; do
  jq -e --arg b test-verifier --arg p "$p" '.bots[$b].core | index($p) != null' bots/manifest.json >/dev/null \
    || fail "Test&Verifier 缺少 $p"
done
jq -e '.bots["fullstack-engineer"].core | index("skills/pstack/skills/create-verification-skill") == null' bots/manifest.json >/dev/null \
  || fail "实现者不应持有验证判据 Prompt"

# 4. 上游 Skill 数量齐全
COUNT=$(find skills/pstack/skills -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')
[[ "$COUNT" -eq 60 ]] || fail "pstack skills 应为 60，实为 $COUNT"
NCOUNT=$(find skills/upstream/noodle/skills -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')
[[ "$NCOUNT" -eq 29 ]] || fail "noodle skills 应为 29，实为 $NCOUNT"
PCOUNT=$(find skills/upstream/ponytail/skills -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')
[[ "$PCOUNT" -eq 7 ]] || fail "ponytail skills 应为 7，实为 $PCOUNT"
TCOUNT=$(find skills/upstream/tools -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')
[[ "$TCOUNT" -eq 2 ]] || fail "验证工具 Skill 应为 2，实为 $TCOUNT"

# 5. 所有 Skill / 提示词包都必须有归属（正本去重表除外）
while IFS= read -r sk; do
  dir="$(dirname "$sk")"
  is_superseded "$dir" && continue
  jq -e --arg p "$dir" '.bots | to_entries | any((.value.core + .value.on_demand) | index($p) != null)' bots/manifest.json >/dev/null \
    || fail "Skill 未分配给任何 Bot: $dir"
done < <(find skills -name SKILL.md -not -path 'skills/pstack/docs/*')

# 6. Obsidian 三篇笔记、适配器与核心文档齐全
for n in 软件工厂专区.md poteto软件工厂可复现手册.md poteto软件工厂网传说法核查表.md; do
  [[ -f "references/obsidian/notes/$n" ]] || fail "缺少 Obsidian 笔记: $n"
done
for f in README.md SKILL.md LICENSE \
         docs/PROMPT-ARCHITECTURE.md docs/PROMPT-CANON.md docs/INTEGRATION-MAP.md \
         docs/BOT-ALLOCATION.md docs/INTEGRATION-PLAN.md docs/UPSTREAM-REPOS.md \
         adapters/README.md \
         skills/INDEX.md skills/ROUTING.md \
         skills/pstack/LICENSE skills/pstack/README.md \
         skills/core/autonomy-loop/SKILL.md \
         skills/upstream/devflow/workflows/devflow.md \
         skills/upstream/kylin-autodev/source/automation/tapd-autodev/SKILL.md \
         adapters/README.md adapters/notify/capabilities.json adapters/tasks/sources.json \
         templates/dispatch-card.md templates/briefing.md templates/bot-creation-prompt.md \
         scripts/install-skills.sh scripts/sync-upstream.sh scripts/generate-routing.py; do
  [[ -f "$f" ]] || fail "缺少文件: $f"
done
# 所有适配器脚本语法检查
for s in adapters/*/*.sh adapters/lib/*.sh; do
  bash -n "$s" || fail "脚本语法错误: $s"
done

# 7. 隐私扫描：常见密钥形态 + 个人姓名残留
if grep -rEl 'ghp_[A-Za-z0-9]{36}|sk-[A-Za-z0-9]{32,}|-----BEGIN (RSA |EC )?PRIVATE KEY-----' \
    --exclude-dir=.git --exclude='*.out' --exclude='*.lean' . >/tmp/osf-secret-hits 2>/dev/null; then
  fail "疑似密钥，见 /tmp/osf-secret-hits"
fi
if grep -rl '王昆' --exclude-dir=.git --exclude=verify-repo.sh . >/tmp/osf-name-hits 2>/dev/null; then
  fail "疑似个人姓名残留，见 /tmp/osf-name-hits"
fi

# 8. 可执行位
for s in scripts/*.sh; do
  [[ -x "$s" ]] || fail "不可执行: $s"
done

say OK "pstack=$COUNT noodle=$NCOUNT ponytail=$PCOUNT tools=$TCOUNT bots=$(jq '.bots|length' bots/manifest.json) skills=$(find skills -type f|wc -l|tr -d ' ') vault=$(find references/obsidian -type f|wc -l|tr -d ' ') superseded=${#SUPERSEDED[@]}"
if [[ "$ERR" -gt 0 ]]; then echo "总错误: $ERR" >&2; exit 1; fi
