# Architect (`architect`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**design** ｜ 不可兼任：implementer

## 必装 Prompt（core，9 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `architect` | `skills/pstack/skills/architect` | Sketch types, signatures, and module structure before code, then stay in the loo |
| `principle-attack-the-premise` | `skills/pstack/skills/principle-attack-the-premise` | Apply when two or more fixes that share one premise have failed the same gate. W |
| `principle-boundary-discipline` | `skills/pstack/skills/principle-boundary-discipline` | Apply when wiring validation, error handling, or framework adapters. Concentrate |
| `principle-build-the-lever` | `skills/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `principle-exhaust-the-design-space` | `skills/pstack/skills/principle-exhaust-the-design-space` | Apply when facing a novel UI interaction or architectural decision with no prece |
| `principle-foundational-thinking` | `skills/pstack/skills/principle-foundational-thinking` | Apply before writing logic: choosing core types and data structures, sequencing  |
| `principle-laziness-protocol` | `skills/pstack/skills/principle-laziness-protocol` | Apply when refactoring, evaluating diff size, or tempted to add abstractions, la |
| `principle-redesign-from-first-principles` | `skills/pstack/skills/principle-redesign-from-first-principles` | Apply when integrating a new requirement into an existing design. |
| `statechart` | `skills/pstack/skills/statechart` | Check a TLA+ model with TLC or a Lean 4 proof and draw it as Mermaid. Report sho |

## 按需 Prompt（on_demand，16 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `arena` | `skills/pstack/skills/arena` | Spawn N parallel candidates at the same task, pick a base, graft the strongest p |
| `principle-explain-the-number` | `skills/pstack/skills/principle-explain-the-number` | Apply before you measure, and before you trust, report, or act on a number you m |
| `principle-model-the-domain` | `skills/pstack/skills/principle-model-the-domain` | Apply when writing stateful logic, or when code branches a lot or repeats a shap |
| `principle-sequence-verifiable-units` | `skills/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `reflect` | `skills/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `refine` | `skills/upstream/noodle/skills/refine` | - |
| `devflow-architect.md` | `skills/upstream/devflow/agents/devflow-architect.md` | devflow-architect.md |
| `architect.md` | `skills/upstream/devflow/rules/architect.md` | architect.md |
| `global.md` | `skills/upstream/devflow/rules/global.md` | global.md |
| `devflow.defaults.yaml` | `skills/upstream/devflow/assets/devflow.defaults.yaml` | devflow.defaults.yaml |
| `workflow-state-template.json` | `skills/upstream/devflow/assets/workflow-state-template.json` | workflow-state-template.json |
| `sub-developer-prompt.md` | `skills/upstream/devflow/assets/sub-developer-prompt.md` | sub-developer-prompt.md |
| `brainstorming` | `skills/upstream/devflow/skills/brainstorming` | You MUST use this before any creative work - creating features, building compone |
| `tech-design` | `skills/upstream/devflow/skills/tech-design` | 通用技术方案撰写技能。根据需求输入（需求分析报告或口头描述）自动生成结构完整的技术方案 Markdown 文档。当用户说"帮我写技术方案"、"出一个技术设计文档 |
| `size-routing` | `skills/core/size-routing` | 归属：Chief（判定与路由）、FullStack 工程师（执行与溢出上报）、Test&Verifier（按档位验证）。 |
| `ponytail` | `skills/upstream/ponytail/skills/ponytail` | Lazy senior dev mode: the smallest change that fully solves the task, and a |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 方案评审与边界判断 | 架构级不可逆改动 | 直接接实现任务 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `skills/core/correct-loop/SKILL.md`。
