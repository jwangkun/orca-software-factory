#!/usr/bin/env bash
# verify-repo.sh — 校验 Prompt 基础设施完整性
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
ERR=0
say() { printf '%-6s %s\n' "$1" "$2"; }
fail() { say FAIL "$1"; ERR=$((ERR+1)); }

# 1. manifest 引用的每个 prompt 路径都存在
while IFS= read -r p; do
  [[ -z "$p" ]] && continue
  [[ -e "$p" ]] || fail "manifest 引用不存在: $p"
done < <(jq -r '.bots[].core[], .bots[].on_demand[]' bots/manifest.json)

# 2. 每个 bot 有分配卡
while IFS= read -r b; do
  [[ -f "bots/$b.md" ]] || fail "缺少分配卡: bots/$b.md"
done < <(jq -r '.bots | keys[]' bots/manifest.json)

# 3. 独立验证者规则
for p in prompts/core/verify-gate; do
  for b in test-verifier pr-reviewer; do
    jq -e --arg b "$b" --arg p "$p" '.bots[$b].core | index($p) != null' bots/manifest.json >/dev/null \
      || fail "独立验证者 $b 缺少 $p"
  done
done
for p in prompts/pstack/skills/create-verification-skill prompts/pstack/skills/maintain-verification-skill; do
  jq -e --arg b test-verifier --arg p "$p" '.bots[$b].core | index($p) != null' bots/manifest.json >/dev/null \
    || fail "Test&Verifier 缺少 $p"
done
jq -e '.bots["fullstack-engineer"].core | index("prompts/pstack/skills/create-verification-skill") == null' bots/manifest.json >/dev/null \
  || fail "实现者不应持有验证判据 Prompt"

# 4. pstack 60 skills 齐全 + 所有 Skill 都必须分配给至少一个 Bot
COUNT=$(find prompts/pstack/skills -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')
[[ "$COUNT" -eq 60 ]] || fail "pstack skills 应为 60，实为 $COUNT"
while IFS= read -r sk; do
  dir="$(dirname "$sk")"
  jq -e --arg p "$dir" '.bots | to_entries | any((.value.core + .value.on_demand) | index($p) != null)' bots/manifest.json >/dev/null \
    || fail "Skill 未分配给任何 Bot: $dir"
done < <(find prompts -name SKILL.md -not -path 'prompts/pstack/docs/*')

# 5. Obsidian 三篇笔记齐全
for n in 软件工厂专区.md poteto软件工厂可复现手册.md poteto软件工厂网传说法核查表.md; do
  [[ -f "references/obsidian/notes/$n" ]] || fail "缺少 Obsidian 笔记: $n"
done

# 6. 关键文档与脚本
for f in README.md SKILL.md docs/PROMPT-ARCHITECTURE.md docs/BOT-ALLOCATION.md docs/INTEGRATION-PLAN.md docs/UPSTREAM-REPOS.md prompts/INDEX.md scripts/install-prompts.sh scripts/sync-upstream.sh; do
  [[ -f "$f" ]] || fail "缺少文件: $f"
done

# 7. 隐私扫描：禁止常见密钥形态
if grep -rEl 'ghp_[A-Za-z0-9]{36}|sk-[A-Za-z0-9]{32,}|-----BEGIN (RSA |EC )?PRIVATE KEY-----' \
    --exclude-dir=.git --exclude='*.out' --exclude='*.lean' . >/tmp/osf-secret-hits 2>/dev/null; then
  fail "疑似密钥，见 /tmp/osf-secret-hits"
fi

# 8. 可执行位
for s in scripts/*.sh; do
  [[ -x "$s" ]] || fail "不可执行: $s"
done

say OK "pstack skills=$COUNT, bots=$(jq '.bots|length' bots/manifest.json), prompts=$(find prompts -type f|wc -l|tr -d ' '), vault=$(find references/obsidian -type f|wc -l|tr -d ' ')"
if [[ "$ERR" -gt 0 ]]; then echo "总错误: $ERR" >&2; exit 1; fi
