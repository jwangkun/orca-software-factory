# Architect (`architect`)

> 由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest、`docs/BOT-ALLOCATION.md` 与 `prompts/ROUTING.md`。
> 角色层：**design** ｜ 不可兼任：implementer

## 必装 Prompt（core，9 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `architect` | `prompts/pstack/skills/architect` | Sketch types, signatures, and module structure before code, then stay in the loo |
| `principle-attack-the-premise` | `prompts/pstack/skills/principle-attack-the-premise` | Apply when two or more fixes that share one premise have failed the same gate. W |
| `principle-boundary-discipline` | `prompts/pstack/skills/principle-boundary-discipline` | Apply when wiring validation, error handling, or framework adapters. Concentrate |
| `principle-build-the-lever` | `prompts/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `principle-exhaust-the-design-space` | `prompts/pstack/skills/principle-exhaust-the-design-space` | Apply when facing a novel UI interaction or architectural decision with no prece |
| `principle-foundational-thinking` | `prompts/pstack/skills/principle-foundational-thinking` | Apply before writing logic: choosing core types and data structures, sequencing  |
| `principle-laziness-protocol` | `prompts/pstack/skills/principle-laziness-protocol` | Apply when refactoring, evaluating diff size, or tempted to add abstractions, la |
| `principle-redesign-from-first-principles` | `prompts/pstack/skills/principle-redesign-from-first-principles` | Apply when integrating a new requirement into an existing design. |
| `statechart` | `prompts/pstack/skills/statechart` | Check a TLA+ model with TLC or a Lean 4 proof and draw it as Mermaid. Report sho |

## 按需 Prompt（on_demand，6 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `arena` | `prompts/pstack/skills/arena` | Spawn N parallel candidates at the same task, pick a base, graft the strongest p |
| `principle-explain-the-number` | `prompts/pstack/skills/principle-explain-the-number` | Apply before you measure, and before you trust, report, or act on a number you m |
| `principle-model-the-domain` | `prompts/pstack/skills/principle-model-the-domain` | Apply when writing stateful logic, or when code branches a lot or repeats a shap |
| `principle-sequence-verifiable-units` | `prompts/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `reflect` | `prompts/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `refine` | `prompts/upstream/noodle/skills/refine` | - |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 方案评审与边界判断 | 架构级不可逆改动 | 直接接实现任务 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
