# FullStack 工程师 (`fullstack-engineer`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**implementer** ｜ 不可兼任：independent-verifier

## 必装 Prompt（core，20 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `SKILL.md` | `SKILL.md` | SKILL.md |
| `correct-loop` | `skills/core/correct-loop` | 归属：全体 Bot（发现与提议）、Chief（落闸门）、库主（改规则/画像确认）。 |
| `orca-factory` | `skills/core/orca-factory` | Orca 多 bot 软件工厂协议：把一项多人/多 bot 的活从分派、实现、独立验证、串行合并到记忆回流走完整闭环；产出分派卡、decisions.tsv 决 |
| `correct` | `skills/pstack/skills/correct` | Find the mistakes agents keep repeating in this repo and make each one impossibl |
| `how` | `skills/pstack/skills/how` | Use for \"how does X work\", code walkthroughs before changing something, and pl |
| `no-comments` | `skills/pstack/skills/no-comments` | Spawn Comment Sicko, fix accepted findings, and offer encodings for claimed cons |
| `principle-build-the-lever` | `skills/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `principle-fix-root-causes` | `skills/pstack/skills/principle-fix-root-causes` | Apply when debugging. Trace each symptom back to the first place the system went |
| `principle-laziness-protocol` | `skills/pstack/skills/principle-laziness-protocol` | Apply when refactoring, evaluating diff size, or tempted to add abstractions, la |
| `principle-make-operations-idempotent` | `skills/pstack/skills/principle-make-operations-idempotent` | Apply when designing commands, lifecycle steps, or processing loops that run ami |
| `principle-prove-it-works` | `skills/pstack/skills/principle-prove-it-works` | Apply after completing a task, before declaring done. Verify against the real ar |
| `principle-sequence-verifiable-units` | `skills/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `principle-subtract-before-you-add` | `skills/pstack/skills/principle-subtract-before-you-add` | Apply when sequencing an addition, refactor, or rewrite. Remove dead code, redun |
| `principle-type-system-discipline` | `skills/pstack/skills/principle-type-system-discipline` | Apply when designing types, reviewing a function signature, or writing code in a |
| `tdd` | `skills/pstack/skills/tdd` | Use only when the user explicitly asks for TDD, a failing test, or a regression  |
| `typescript-best-practices` | `skills/pstack/skills/typescript-best-practices` | TypeScript best practices. Use when reading or editing any .ts or .tsx file. |
| `how` | `skills/upstream/how` | Explain how something works in this codebase by exploring code and producing a c |
| `execute` | `skills/upstream/noodle/skills/execute` | - |
| `size-routing` | `skills/core/size-routing` | 归属：Chief（判定与路由）、FullStack 工程师（执行与溢出上报）、Test&Verifier（按档位验证）。 |
| `ponytail` | `skills/upstream/ponytail/skills/ponytail` | Lazy senior dev mode: the smallest change that fully solves the task, and a |

## 按需 Prompt（on_demand，36 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `arena` | `skills/pstack/skills/arena` | Spawn N parallel candidates at the same task, pick a base, graft the strongest p |
| `figure-it-out` | `skills/pstack/skills/figure-it-out` | Design an auditable playbook when no narrower one fits: a large migration, an am |
| `make-bot-ui` | `skills/pstack/skills/make-bot-ui` | - |
| `principle-migrate-callers-then-delete-legacy-apis` | `skills/pstack/skills/principle-migrate-callers-then-delete-legacy-apis` | Apply when introducing a new internal API while old callers still exist. Migrate |
| `recall` | `skills/pstack/skills/recall` | Reconstruct your recent working context from your own chat history, live state,  |
| `reframe` | `skills/pstack/skills/reframe` | Teach the expert words for what the operator is building, borrow words from neig |
| `statechart` | `skills/pstack/skills/statechart` | Check a TLA+ model with TLC or a Lean 4 proof and draw it as Mermaid. Report sho |
| `why` | `skills/pstack/skills/why` | Use for 'why does X work this way', 'why we picked Y', design rationale, regress |
| `plan` | `skills/upstream/brainmaxxing/plan` | - |
| `reflect` | `skills/upstream/brainmaxxing/reflect` | - |
| `ast-grep` | `skills/upstream/noodle/skills/ast-grep` | - |
| `codex` | `skills/upstream/noodle/skills/codex` | - |
| `commit` | `skills/upstream/noodle/skills/commit` | Create conventional commit messages. Use when the user says "commit this", "save |
| `debugging` | `skills/upstream/noodle/skills/debugging` | - |
| `find-skills` | `skills/upstream/noodle/skills/find-skills` | - |
| `go-best-practices` | `skills/upstream/noodle/skills/go-best-practices` | Production Go patterns — lifecycle, concurrency, config, testing, CI. Use when |
| `react-best-practices` | `skills/upstream/noodle/skills/react-best-practices` | - |
| `skill-creator` | `skills/upstream/noodle/skills/skill-creator` | - |
| `todo` | `skills/upstream/noodle/skills/todo` | - |
| `ts-best-practices` | `skills/upstream/noodle/skills/ts-best-practices` | TypeScript type safety guidelines for writing maximally type-safe code. Apply th |
| `worktree` | `skills/upstream/noodle/skills/worktree` | - |
| `testing` | `skills/upstream/noodle/skills/testing` | Test-driven development workflow for Noodle. Use when testing changes, writing |
| `frontend-design` | `skills/upstream/noodle/skills/frontend-design` | Create distinctive, production-grade frontend interfaces with high design qualit |
| `interaction-design` | `skills/upstream/noodle/skills/interaction-design` | Design and implement microinteractions, motion design, transitions, and user fee |
| `make-interfaces-feel-better` | `skills/upstream/noodle/skills/make-interfaces-feel-better` | Design engineering principles for making interfaces feel polished. Use when buil |
| `unslop` | `skills/pstack/skills/unslop` | Cut AI tells from any writing. |
| `devflow-developer.md` | `skills/upstream/devflow/agents/devflow-developer.md` | devflow-developer.md |
| `devflow-solo-developer.md` | `skills/upstream/devflow/agents/devflow-solo-developer.md` | devflow-solo-developer.md |
| `developer.md` | `skills/upstream/devflow/rules/developer.md` | developer.md |
| `global.md` | `skills/upstream/devflow/rules/global.md` | global.md |
| `devflow.defaults.yaml` | `skills/upstream/devflow/assets/devflow.defaults.yaml` | devflow.defaults.yaml |
| `workflow-state-template.json` | `skills/upstream/devflow/assets/workflow-state-template.json` | workflow-state-template.json |
| `sub-developer-prompt.md` | `skills/upstream/devflow/assets/sub-developer-prompt.md` | sub-developer-prompt.md |
| `writing-plans` | `skills/upstream/devflow/skills/writing-plans` | Use when you have a spec or requirements for a multi-step task, before touching  |
| `ponytail-debt` | `skills/upstream/ponytail/skills/ponytail-debt` | List every `shortcut:` comment (and older `ponytail:` ones) as a debt ledger. On |
| `ponytail-help` | `skills/upstream/ponytail/skills/ponytail-help` | Quick reference for ponytail levels, skills and commands. One-shot display. |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 独立 worktree 写入 / 跑测试与本地验证脚本 | 合并主分支 / 改规则/CI 闸门 / 动生产配置 | 判自己写的代码通过 / git push / 对外发布 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `skills/core/correct-loop/SKILL.md`。
