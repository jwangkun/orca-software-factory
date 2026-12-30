# PM&Design (`pm-design`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**product** ｜ 不可兼任：merger

## 必装 Prompt（core，7 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `no-prose` | `prompts/pstack/skills/no-prose` | Audit unstructured agent-facing prose, replace enforceable rules with code, type |
| `principle-experience-first` | `prompts/pstack/skills/principle-experience-first` | Apply when product, UX, or feature-scope tradeoffs come up. Choose user delight  |
| `principle-model-the-domain` | `prompts/pstack/skills/principle-model-the-domain` | Apply when writing stateful logic, or when code branches a lot or repeats a shap |
| `reframe` | `prompts/pstack/skills/reframe` | Teach the expert words for what the operator is building, borrow words from neig |
| `teach` | `prompts/pstack/skills/teach` | Explain a body of work plainly so a person actually understands it. Runs the `ho |
| `technical-writing` | `prompts/pstack/skills/technical-writing` | Layered technical-writing standard: Diátaxis structure, Google developer style s |
| `design-buddy` | `prompts/vault/design-buddy` | 给封面、配图、图表定尺寸、图型、字号与配色，出图后归档到素材库并做可读性验收。管『图能不能用』，不管『图好不好看』。 |

## 按需 Prompt（on_demand，10 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `arena` | `prompts/pstack/skills/arena` | Spawn N parallel candidates at the same task, pick a base, graft the strongest p |
| `principle-build-the-lever` | `prompts/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `principle-minimize-reader-load` | `prompts/pstack/skills/principle-minimize-reader-load` | Apply when reviewing or shaping code that's hard to trace. Count layers between  |
| `principle-sequence-verifiable-units` | `prompts/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `reflect` | `prompts/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `refine` | `prompts/upstream/noodle/skills/refine` | - |
| `frontend-design` | `prompts/upstream/noodle/skills/frontend-design` | Create distinctive, production-grade frontend interfaces with high design qualit |
| `interaction-design` | `prompts/upstream/noodle/skills/interaction-design` | Design and implement microinteractions, motion design, transitions, and user fee |
| `analyze-requirement.md` | `prompts/upstream/devflow/commands/analyze-requirement.md` | analyze-requirement.md |
| `size-routing` | `prompts/core/size-routing` | Phase 0 · 复杂度分流（Size Routing） |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 产出 spec / PRD / UX 决策 | 对外发布 | 定技术合并 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
