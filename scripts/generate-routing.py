#!/usr/bin/env python3
"""Generate prompts/ROUTING.md, prompts/INDEX.md and bots/*.md from bots/manifest.json.

Single source of truth: bots/manifest.json. Run after editing the manifest.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = json.load(open(os.path.join(ROOT, 'bots/manifest.json')))

SUPERSEDED = {
    'prompts/upstream/noodle/skills/reflect': 'pstack/skills/reflect',
    'prompts/upstream/noodle/skills/unslop': 'pstack/skills/unslop',
    'prompts/upstream/noodle/skills/brain': 'upstream/brainmaxxing/brain',
    'prompts/upstream/noodle/skills/meditate': 'upstream/brainmaxxing/meditate',
    'prompts/upstream/noodle/skills/plan': 'upstream/brainmaxxing/plan',
    'prompts/upstream/noodle/skills/review': 'upstream/brainmaxxing/review',
    'prompts/upstream/noodle/skills/ruminate': 'upstream/brainmaxxing/ruminate',
}

def skill_dirs():
    out = []
    for base in ['prompts/pstack/skills', 'prompts/vault', 'prompts/upstream/noodle/skills',
                 'prompts/upstream/brainmaxxing', 'prompts/upstream/how', 'prompts/upstream/devflow']:
        d = os.path.join(ROOT, base)
        if not os.path.isdir(d):
            continue
        # devflow skills live at skills/<name>/SKILL.md
        walk_root = d
        if base.endswith('devflow'):
            walk_root = os.path.join(d, 'skills')
        for x in sorted(os.listdir(walk_root)) if os.path.isdir(walk_root) else []:
            p = base + ('/skills/' if base.endswith('devflow') else '/') + x
            if os.path.isfile(os.path.join(ROOT, p, 'SKILL.md')):
                out.append(p)
    # core prompt packs
    for d in sorted(os.listdir(os.path.join(ROOT, 'prompts/core'))):
        out.append('prompts/core/' + d)
    # explicit references assigned in manifest
    for b, d in M['bots'].items():
        for p in d['core'] + d['on_demand']:
            if not p.startswith('prompts/core/') and not p.startswith('prompts/pstack/skills/') \
                    and not p.startswith('prompts/vault/') and not p.startswith('prompts/upstream/noodle/skills/') \
                    and not p.startswith('prompts/upstream/brainmaxxing/') and not p.startswith('prompts/upstream/how/') \
                    and not p.startswith('prompts/upstream/devflow/') \
                    and p not in out:
                out.append(p)
    return sorted(set(out))

def desc(p):
    for fn in ('SKILL.md', 'PROMPT.md'):
        f = os.path.join(ROOT, p, fn)
        if os.path.isfile(f):
            t = open(f, encoding='utf-8').read(1400)
            mt = re.search(r'^description:\s*["\'>]?\s*(.+?)(?:\n|$)', t, re.M)
            if mt:
                return mt.group(1).strip(' "\'>').replace('|', '/')[:110]
            if fn == 'PROMPT.md':
                return t.split('\n')[0].lstrip('# ').strip()[:100] or os.path.basename(p)
            return os.path.basename(p)
    if os.path.isfile(os.path.join(ROOT, p)):
        return os.path.basename(p)
    return '参考资产 / 规则'

def assigned():
    out = {}
    for b, d in M['bots'].items():
        for p in d['core'] + d['on_demand']:
            out.setdefault(p, []).append(b)
    return out

def owner(p, asg):
    if p in SUPERSEDED:
        return f'不分配（正本：`{SUPERSEDED[p]}`）'
    if p not in asg:
        return '—'
    names = [M['bots'][b]['orca_name'] for b in asg[p]]
    mode = '核心' if any(p in M['bots'][b]['core'] for b in asg[p]) else '按需'
    return f"{', '.join(names)}（{mode}）"

def gen_routing():
    skills = skill_dirs()
    asg = assigned()
    lines = ["""# Prompt → Bot 全量路由表

> 本仓库 **每一个 Skill / 提示词包都有明确归属**：分配给至少一个 Bot，或按 `docs/PROMPT-CANON.md` 标注为正本去重后的「不分配参考副本」。
> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成；`scripts/verify-repo.sh` 强制校验零遗漏。
> 「核心」= 该角色默认加载；「按需」= 已安装到该 Bot 的 `prompts/` 目录，命中触发条件时使用。

## 全量分配对照

| Skill / 提示词包 | 归属 Bot（加载方式） | 用途 |
| --- | --- | --- |
"""]
    for p in skills:
        lines.append(f'| `{p}` | {owner(p, asg)} | {desc(p)} |')
    sup = sum(1 for p in skills if p in SUPERSEDED)
    lines.append(f"""
## 统计

- 条目总数：**{len(skills)}**
- 已分配给 {len(M['bots'])} 个 Bot：**{sum(1 for p in skills if p in asg)}**
- 正本去重后的参考副本（不分配）：**{sup}**
- 无归属：**{sum(1 for p in skills if p not in asg and p not in SUPERSEDED)}**
- 每 Bot 核心包数：""" + '、'.join(f"{M['bots'][b]['orca_name']} {len(M['bots'][b]['core'])}" for b in M['bots']) + """

## 安装位置

```bash
./scripts/install-prompts.sh --check    # 预演
./scripts/install-prompts.sh            # 全量安装到 ~/.orca/bots/<dir>/prompts/
./scripts/verify-repo.sh                # 校验零遗漏、正本去重、独立验证者分离
```
""")
    open(os.path.join(ROOT, 'prompts/ROUTING.md'), 'w').write('\n'.join(lines))
    return skills, asg

def gen_cards():
    def rows(items):
        return '\n'.join(f'| `{os.path.basename(p.rstrip("/"))}` | `{p}` | {desc(p)[:80]} |' for p in items) or '| — | — | — |'
    for b, d in M['bots'].items():
        open(os.path.join(ROOT, f'bots/{b}.md'), 'w').write(f"""# {d['orca_name']} (`{b}`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**{d['layer']}** ｜ 不可兼任：{', '.join(d['cannot_also_be']) or '无'}

## 必装 Prompt（core，{len(d['core'])} 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
{rows(d['core'])}

## 按需 Prompt（on_demand，{len(d['on_demand'])} 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
{rows(d['on_demand'])}

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| {' / '.join(d['auto'])} | {' / '.join(d['confirm'])} | {' / '.join(d['forbidden'])} |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
""")

def gen_index():
    idx = ["""# Prompt 总目录

> 全部提示词资产的逐项索引。角色分配见 `docs/BOT-ALLOCATION.md`，**全量归属路由表**见 `prompts/ROUTING.md`，正本去重规则见 `docs/PROMPT-CANON.md`，机器可读清单见 `bots/manifest.json`。

## 统计

| 分区 | 说明 | 来源 / 许可 |
| --- | --- | --- |
| `core/` | Orca 原生：主协议、复杂度分流、验证铁律、Correct 阶梯、记忆回流、夜班契约、无人值守循环 | 本仓库，MIT |
| `pstack/` | 60 Skill（24 原则 + 36 技能）+ 2 subagent + 10 篇 Guide + README + MIT LICENSE | `cursor/plugins/pstack` v0.15.51，MIT，Lauren Tan |
| `upstream/noodle/` | 29 个执行期 Skill、4 adapters、hooks、文档 | `poteto/noodle` v0.1.5，MIT |
| `upstream/brainmaxxing/` | 6 个记忆 Skill、2 hooks、起始 `brain/` | `poteto/brainmaxxing`，MIT |
| `upstream/how/` | 老代码解释 Skill + 4 reference prompt | `poteto/how`，MIT |
| `upstream/verification-skill-example/` | `verify-atlas` 形状示例（虚构、无 license） | `poteto/verification-skill-example` |
| `upstream/devflow/` | DevFlow 多智能体规则包：7 角色、12 命令、9 规则、5 技能、2 checklist、runtime 规程 | Kylin 文档包，库主自有 |
| `upstream/kylin-autodev/` | Kylin 无人值守自动研发参考：8 阶段 SKILL、12 篇专题、脱敏脚本、部署漂移 | Kylin 文档包，库主自有 |
| `vault/` | Obsidian 知识库 5 个方法 Skill | 本机 vault，库主自有 |

## pstack 60 Skill（24 原则 + 36 技能）

### 24 条原则
"""]
    pdir = os.path.join(ROOT, 'prompts/pstack/skills')
    for p in sorted(x for x in os.listdir(pdir) if x.startswith('principle-')):
        idx.append(f'- [`{p}`](pstack/skills/{p}/SKILL.md)')
    idx.append('\n### 36 个技能\n')
    for p in sorted(x for x in os.listdir(pdir) if not x.startswith('principle-')):
        idx.append(f'- [`{p}`](pstack/skills/{p}/SKILL.md)')
    idx.append('\n## upstream/noodle 29 个执行期 Skill\n')
    for p in sorted(os.listdir(os.path.join(ROOT, 'prompts/upstream/noodle/skills'))):
        idx.append(f'- [`{p}`](upstream/noodle/skills/{p}/SKILL.md)')
    idx.append('\n## 其它 Prompt 资产\n')
    for base in ['prompts/core', 'prompts/upstream/devflow', 'prompts/upstream/brainmaxxing',
                 'prompts/upstream/how', 'prompts/upstream/kylin-autodev', 'prompts/upstream/verification-skill-example',
                 'prompts/vault']:
        d = os.path.join(ROOT, base)
        for root, dirs, files in os.walk(d):
            if base == 'prompts/upstream/devflow' and ('/skills/' in root):
                continue
            for f in sorted(files):
                if f.endswith('.md') and f not in ('INDEX.md', 'ROUTING.md'):
                    idx.append('- `' + os.path.relpath(os.path.join(root, f), ROOT) + '`')
    idx.append('\n## Obsidian 笔记与方法资产\n')
    for root, dirs, files in os.walk(os.path.join(ROOT, 'references/obsidian')):
        for f in sorted(files):
            idx.append('- `' + os.path.relpath(os.path.join(root, f), ROOT) + '`')
    open(os.path.join(ROOT, 'prompts/INDEX.md'), 'w').write('\n'.join(idx) + '\n')

if __name__ == '__main__':
    skills, asg = gen_routing()
    gen_cards()
    gen_index()
    unowned = [p for p in skills if p not in asg and p not in SUPERSEDED]
    print(f'routing: {len(skills)} items, assigned {sum(1 for p in skills if p in asg)}, '
          f'superseded {sum(1 for p in skills if p in SUPERSEDED)}, unowned {len(unowned)}')
    if unowned:
        print('UNOWNED:', *unowned, sep='\n  ')
        sys.exit(1)
