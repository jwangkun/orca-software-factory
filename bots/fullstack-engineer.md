# FullStack 工程师 (`fullstack-engineer`)

> 由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest、`docs/BOT-ALLOCATION.md` 与 `prompts/ROUTING.md`。
> 角色层：**implementer** ｜ 不可兼任：independent-verifier

## 必装 Prompt（core，18 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `SKILL.md` | `SKILL.md` | Orca 原生协议/提示词 |
| `correct-loop` | `prompts/core/correct-loop` | Orca 原生协议/提示词 |
| `orca-factory` | `prompts/core/orca-factory` | Orca 多 bot 软件工厂协议：把一项多人/多 bot 的活从分派、实现、独立验证、串行合并到记忆回流走完整闭环；产出分派卡、decisions.tsv 决 |
| `correct` | `prompts/pstack/skills/correct` | Find the mistakes agents keep repeating in this repo and make each one impossibl |
| `how` | `prompts/pstack/skills/how` | Use for \"how does X work\", code walkthroughs before changing something, and pl |
| `no-comments` | `prompts/pstack/skills/no-comments` | Spawn Comment Sicko, fix accepted findings, and offer encodings for claimed cons |
| `principle-build-the-lever` | `prompts/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `principle-fix-root-causes` | `prompts/pstack/skills/principle-fix-root-causes` | Apply when debugging. Trace each symptom back to the first place the system went |
| `principle-laziness-protocol` | `prompts/pstack/skills/principle-laziness-protocol` | Apply when refactoring, evaluating diff size, or tempted to add abstractions, la |
| `principle-make-operations-idempotent` | `prompts/pstack/skills/principle-make-operations-idempotent` | Apply when designing commands, lifecycle steps, or processing loops that run ami |
| `principle-prove-it-works` | `prompts/pstack/skills/principle-prove-it-works` | Apply after completing a task, before declaring done. Verify against the real ar |
| `principle-sequence-verifiable-units` | `prompts/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `principle-subtract-before-you-add` | `prompts/pstack/skills/principle-subtract-before-you-add` | Apply when sequencing an addition, refactor, or rewrite. Remove dead code, redun |
| `principle-type-system-discipline` | `prompts/pstack/skills/principle-type-system-discipline` | Apply when designing types, reviewing a function signature, or writing code in a |
| `tdd` | `prompts/pstack/skills/tdd` | Use only when the user explicitly asks for TDD, a failing test, or a regression  |
| `typescript-best-practices` | `prompts/pstack/skills/typescript-best-practices` | TypeScript best practices. Use when reading or editing any .ts or .tsx file. |
| `how` | `prompts/upstream/how` | Explain how something works in this codebase by exploring code and producing a c |
| `execute` | `prompts/upstream/noodle/execute` | - |

## 按需 Prompt（on_demand，11 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `arena` | `prompts/pstack/skills/arena` | Spawn N parallel candidates at the same task, pick a base, graft the strongest p |
| `figure-it-out` | `prompts/pstack/skills/figure-it-out` | Design an auditable playbook when no narrower one fits: a large migration, an am |
| `make-bot-ui` | `prompts/pstack/skills/make-bot-ui` | - |
| `principle-migrate-callers-then-delete-legacy-apis` | `prompts/pstack/skills/principle-migrate-callers-then-delete-legacy-apis` | Apply when introducing a new internal API while old callers still exist. Migrate |
| `recall` | `prompts/pstack/skills/recall` | Reconstruct your recent working context from your own chat history, live state,  |
| `reframe` | `prompts/pstack/skills/reframe` | Teach the expert words for what the operator is building, borrow words from neig |
| `statechart` | `prompts/pstack/skills/statechart` | Check a TLA+ model with TLC or a Lean 4 proof and draw it as Mermaid. Report sho |
| `why` | `prompts/pstack/skills/why` | Use for 'why does X work this way', 'why we picked Y', design rationale, regress |
| `plan` | `prompts/upstream/brainmaxxing/plan` | - |
| `reflect` | `prompts/upstream/brainmaxxing/reflect` | - |
| `playwright.md` | `prompts/upstream/tools/playwright.md` | Orca 原生协议/提示词 |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 独立 worktree 写入 / 跑测试与本地验证脚本 | 合并主分支 / 改规则/CI 闸门 / 动生产配置 | 判自己写的代码通过 / git push / 对外发布 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
