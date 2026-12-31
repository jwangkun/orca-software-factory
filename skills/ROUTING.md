# Prompt → Bot 全量路由表

> 本仓库 **每一个 Skill / 提示词包都有明确归属**：分配给至少一个 Bot，或按 `docs/PROMPT-CANON.md` 标注为正本去重后的「不分配参考副本」。
> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成；`scripts/verify-repo.sh` 强制校验零遗漏。
> 「核心」= 该角色默认加载；「按需」= 已安装到该 Bot 的 `skills/` 目录，命中触发条件时使用。

## 全量分配对照

| Skill / 提示词包 | 归属 Bot（加载方式） | 用途 |
| --- | --- | --- |

| `SKILL.md` | Chief, FullStack 工程师, Test&Verifier, Suport Team（核心） | SKILL.md |
| `adapters/README.md` | Chief, 运维管家（按需） | README.md |
| `adapters/notify/capabilities.json` | Chief, 运维管家, Suport Team（按需） | capabilities.json |
| `adapters/tasks/sources.json` | Chief（按需） | sources.json |
| `references/obsidian/guidance` | Chief（核心） | 参考资产 / 规则 |
| `references/obsidian/policy.md` | Chief（核心） | policy.md |
| `skills/core/autonomy-loop` | Chief, 运维管家（核心） | 基于 Kylin 无人值守流水线（`skills/upstream/kylin-autodev/`）与 `core/overnight/` 整合。归属：Chief、运维管家。 |
| `skills/core/correct-loop` | FullStack 工程师, Bug 调查, Suport Team（核心） | 归属：全体 Bot（发现与提议）、Chief（落闸门）、库主（改规则/画像确认）。 |
| `skills/core/memory-loop` | Chief, Suport Team（核心） | 归属：Chief（curator）→ 库主审批。任何 Bot 不得直改 canonical。 |
| `skills/core/overnight` | Chief, 运维管家（核心） | 归属：Chief、运维管家。先过四道信任门槛，才允许开循环。 |
| `skills/core/size-routing` | Chief, FullStack 工程师, Test&Verifier, Architect, PM&Design（核心） | 归属：Chief（判定与路由）、FullStack 工程师（执行与溢出上报）、Test&Verifier（按档位验证）。 |
| `skills/core/verify-gate` | Test&Verifier, PR 评审（核心） | 归属：Test&Verifier / PR 评审。任何时候都不得由写这段代码的人判通过。 |
| `skills/pstack/docs/guide/06-verify-and-ship.md` | Test&Verifier（按需） | 06-verify-and-ship.md |
| `skills/pstack/skills/architect` | Architect（核心） | Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills i |
| `skills/pstack/skills/arena` | Chief, FullStack 工程师, Test&Verifier, Architect, PM&Design（核心） | Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Us |
| `skills/pstack/skills/automate-me` | 运维管家（核心） | Use for \"automate me\", \"create/update/refresh my -mode skill\", \"turn/capture my preferences or working st |
| `skills/pstack/skills/benchmark-checklist` | Test&Verifier（核心） | Vet a perf measurement (limiter, tuning, limits, errors, repeatability, relevance, and whether the work happen |
| `skills/pstack/skills/blast-radius` | Test&Verifier, 运维管家（核心） | Find what a change could break somewhere else before it ships, beyond the diff, and prove the one fact it's sa |
| `skills/pstack/skills/bro` | Chief, Bug 调查, Suport Team（核心） | Restate the last message in plain human language, with no jargon. |
| `skills/pstack/skills/correct` | FullStack 工程师（核心） | Find the mistakes agents keep repeating in this repo and make each one impossible. Try architecture first, the |
| `skills/pstack/skills/create-formal-verification-skill` | Test&Verifier（核心） | Generate a project-local skill that formally verifies the code where a bug costs the most and tests reach the  |
| `skills/pstack/skills/create-verification-skill` | Test&Verifier（核心） | Generate a project-local verification skill that drives your app the way a user does — any language, framework |
| `skills/pstack/skills/figure-it-out` | FullStack 工程师, Bug 调查（核心） | Design an auditable playbook when no narrower one fits: a large migration, an ambitious multi-part change, or  |
| `skills/pstack/skills/how` | 不分配（正本：`upstream/how`） | Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering |
| `skills/pstack/skills/in-your-own-words` | PR 评审（核心） | Restate in your own words what you think the user's goals are and what problem they're trying to solve. Use fo |
| `skills/pstack/skills/interrogate` | PR 评审（核心） | Use for \"interrogate\", \"adversarial review\", \"multi-model review\", \"challenge this\", \"stress test thi |
| `skills/pstack/skills/ketchup` | Chief, Bug 调查, 运维管家, Suport Team（核心） | Catch the user up on what changed in this chat since their last message, in plain words and small visuals. Lis |
| `skills/pstack/skills/ketchup-video` | Chief, Suport Team（按需） | Catch the user up like /ketchup, with a short subtitled video of slides for what happened and the waiting call |
| `skills/pstack/skills/maintain-formal-verification-skill` | Test&Verifier（核心） | Bring a project's formal verification back in line with the code after the code changes: find the commits that |
| `skills/pstack/skills/maintain-verification-skill` | Test&Verifier（核心） | Periodic pass that keeps a project's verification skill and feature map honest: parallel source readers per fe |
| `skills/pstack/skills/make-bot-ui` | Chief, FullStack 工程师, 运维管家（按需） | - |
| `skills/pstack/skills/no-comments` | FullStack 工程师（核心） | Spawn Comment Sicko, fix accepted findings, and offer encodings for claimed constraints. |
| `skills/pstack/skills/no-prose` | PM&Design（核心） | Audit unstructured agent-facing prose, replace enforceable rules with code, types, lints, and tests, and prune |
| `skills/pstack/skills/poteto-help` | Chief, 运维管家, Suport Team（核心） | Guides users through pstack setup, /poteto-mode, and picking the skill, playbook, or principle for a task. Typ |
| `skills/pstack/skills/poteto-mode` | Chief（核心） | poteto's agent style for concise, detailed responses, deliberate subagents, unslopped prose, simple code, and  |
| `skills/pstack/skills/principle-attack-the-premise` | PR 评审, Bug 调查, Architect（核心） | Apply when two or more fixes that share one premise have failed the same gate. Write the premise down and test |
| `skills/pstack/skills/principle-boundary-discipline` | PR 评审, Architect（核心） | Apply when wiring validation, error handling, or framework adapters. Concentrate guards at system boundaries ( |
| `skills/pstack/skills/principle-build-the-lever` | Chief, FullStack 工程师, Test&Verifier, PR 评审, Architect, PM&Design, 运维管家（核心） | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks. Build the tool that do |
| `skills/pstack/skills/principle-encode-lessons-in-structure` | Chief（按需） | Apply when you catch yourself writing the same instruction a second time, or notice a recurring correction. En |
| `skills/pstack/skills/principle-exhaust-the-design-space` | Architect（核心） | Apply when facing a novel UI interaction or architectural decision with no precedent in the codebase. Build 2- |
| `skills/pstack/skills/principle-experience-first` | PM&Design（核心） | Apply when product, UX, or feature-scope tradeoffs come up. Choose user delight over implementation convenienc |
| `skills/pstack/skills/principle-explain-the-number` | Bug 调查, Architect（核心） | Apply before you measure, and before you trust, report, or act on a number you measured: a speedup, a regressi |
| `skills/pstack/skills/principle-fix-root-causes` | FullStack 工程师, Bug 调查（核心） | Apply when debugging. Trace each symptom back to the first place the system went wrong and fix it there. A gua |
| `skills/pstack/skills/principle-foundational-thinking` | Architect（核心） | Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, aski |
| `skills/pstack/skills/principle-guard-the-context-window` | 运维管家（核心） | Apply when context is filling up: large outputs, long files, repeated reads, fan-out planning. Route bulk to s |
| `skills/pstack/skills/principle-laziness-protocol` | Chief, FullStack 工程师, PR 评审, Bug 调查, Architect（核心） | Apply when refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal threading. Bia |
| `skills/pstack/skills/principle-make-operations-idempotent` | FullStack 工程师, 运维管家（核心） | Apply when designing commands, lifecycle steps, or processing loops that run amid crashes, restarts, and retri |
| `skills/pstack/skills/principle-migrate-callers-then-delete-legacy-apis` | FullStack 工程师（按需） | Apply when introducing a new internal API while old callers still exist. Migrate callers and delete the old AP |
| `skills/pstack/skills/principle-minimize-reader-load` | PR 评审, PM&Design, Suport Team（核心） | Apply when reviewing or shaping code that's hard to trace. Count layers between question and answer, and hidde |
| `skills/pstack/skills/principle-model-the-domain` | PR 评审, Architect, PM&Design（核心） | Apply when writing stateful logic, or when code branches a lot or repeats a shape assumption across files. |
| `skills/pstack/skills/principle-never-block-on-the-human` | Chief, 运维管家, Suport Team（核心） | Apply when tempted to ask 'should I do X?' on reversible work. |
| `skills/pstack/skills/principle-outcome-oriented-execution` | Chief（核心） | Apply during planned rewrites and migrations with explicit phase boundaries. Converge on the target architectu |
| `skills/pstack/skills/principle-prove-it-works` | FullStack 工程师, Test&Verifier（核心） | Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read  |
| `skills/pstack/skills/principle-redesign-from-first-principles` | Architect（核心） | Apply when integrating a new requirement into an existing design. |
| `skills/pstack/skills/principle-separate-before-serializing-shared-state` | Chief（核心） | Apply when concurrent actors might write to the same file, branch, key, or state object. Eliminate the sharing |
| `skills/pstack/skills/principle-sequence-verifiable-units` | Chief, FullStack 工程师, Test&Verifier, PR 评审, Bug 调查, Architect, PM&Design, 运维管家（核心） | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs. Bre |
| `skills/pstack/skills/principle-subtract-before-you-add` | FullStack 工程师（核心） | Apply when sequencing an addition, refactor, or rewrite. Remove dead code, redundant validators, and stub refe |
| `skills/pstack/skills/principle-test-behavior-not-implementation` | Test&Verifier（核心） | Apply when you write, change, or keep a test. Assert what the code's users can observe, so that the test fails |
| `skills/pstack/skills/principle-type-system-discipline` | FullStack 工程师（核心） | Apply when designing types, reviewing a function signature, or writing code in any statically-typed language.  |
| `skills/pstack/skills/recall` | FullStack 工程师, Bug 调查（核心） | Reconstruct your recent working context from your own chat history, live state, and the shared record (user re |
| `skills/pstack/skills/reflect` | Chief, Test&Verifier, PR 评审, Bug 调查, Architect, PM&Design, 运维管家, Suport Team（按需） | Mine the active transcript for durable learnings and route each to a concrete edit on an existing skill. Use w |
| `skills/pstack/skills/reframe` | FullStack 工程师, PM&Design（核心） | Teach the expert words for what the operator is building, borrow words from neighboring fields that solved the |
| `skills/pstack/skills/setup-pstack` | Chief, 运维管家（核心） | Configure which models pstack uses per role and at what reasoning budget. Detects your available models and wr |
| `skills/pstack/skills/sharpen` | PR 评审（核心） | Make a task deeper, not bigger, then rewrite the prompt. Use for /sharpen. |
| `skills/pstack/skills/show-me-your-work` | Chief, 运维管家（核心） | Keep a reviewable decision trail for long-running or unattended work: a TSV log with one row per decision (wha |
| `skills/pstack/skills/statechart` | FullStack 工程师, Architect（核心） | Check a TLA+ model with TLC or a Lean 4 proof and draw it as Mermaid. Report shortest bug paths for TLA+, and  |
| `skills/pstack/skills/swarm` | Chief（按需） | Fan out N parallel workers, drain them, and return one report. Use for /swarm, 'swarm this', or parallel cover |
| `skills/pstack/skills/tdd` | FullStack 工程师（核心） | Use only when the user explicitly asks for TDD, a failing test, or a regression test, OR when the bug has an o |
| `skills/pstack/skills/teach` | PM&Design（核心） | Explain a body of work plainly so a person actually understands it. Runs the `how` and `why` skills and weaves |
| `skills/pstack/skills/technical-writing` | PM&Design（核心） | Layered technical-writing standard: Diátaxis structure, Google developer style sentences, STE instruction rule |
| `skills/pstack/skills/typescript-best-practices` | FullStack 工程师（核心） | TypeScript best practices. Use when reading or editing any .ts or .tsx file. |
| `skills/pstack/skills/unslop` | FullStack 工程师（按需） | Cut AI tells from any writing. |
| `skills/pstack/skills/why` | FullStack 工程师, Test&Verifier, Bug 调查, Suport Team（核心） | Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-bac |
| `skills/upstream/brainmaxxing/brain` | Chief（按需） | - |
| `skills/upstream/brainmaxxing/meditate` | Chief（按需） | - |
| `skills/upstream/brainmaxxing/plan` | Chief, FullStack 工程师（按需） | - |
| `skills/upstream/brainmaxxing/reflect` | Chief, FullStack 工程师, Test&Verifier（核心） | - |
| `skills/upstream/brainmaxxing/review` | Chief, Test&Verifier（按需） | - |
| `skills/upstream/brainmaxxing/ruminate` | Chief（按需） | - |
| `skills/upstream/devflow/skills/agent-observability` | Test&Verifier（按需） | Add or maintain CodeBuddy hook observability for projects that need local metrics for tool latency, transcript |
| `skills/upstream/devflow/skills/brainstorming` | Architect（按需） | You MUST use this before any creative work - creating features, building components, adding functionality, or  |
| `skills/upstream/devflow/skills/knowledge-distillation` | Chief（按需） | 通用知识沉淀能力 - 提供从项目交付过程中提炼可复用经验、教训和模式的标准化方法论，包括信息收集、精简提炼、结构化输出。不绑定任何特定工作流或存储方式。当用户说"帮我做知识沉淀"、"总结一下这次需求的经验"、"记录一下踩 |
| `skills/upstream/devflow/skills/tech-design` | Architect（按需） | 通用技术方案撰写技能。根据需求输入（需求分析报告或口头描述）自动生成结构完整的技术方案 Markdown 文档。当用户说"帮我写技术方案"、"出一个技术设计文档"、"写一份 design doc"、"给这个需求出方案"时 |
| `skills/upstream/devflow/skills/writing-plans` | FullStack 工程师（按需） | Use when you have a spec or requirements for a multi-step task, before touching code |
| `skills/upstream/how` | FullStack 工程师（核心） | Explain how something works in this codebase by exploring code and producing a clear architectural explanation |
| `skills/upstream/kylin-autodev/README.md` | 运维管家（按需） | README.md |
| `skills/upstream/kylin-autodev/docs/08-通知协议.md` | 运维管家（按需） | 08-通知协议.md |
| `skills/upstream/kylin-autodev/docs/10-部署与漂移对账.md` | 运维管家（按需） | 10-部署与漂移对账.md |
| `skills/upstream/kylin-autodev/source/automation/tapd-autodev` | 运维管家（按需） | 从 TAPD 自动领取并实现分配给当前用户的需求/Bug 的完整开发闭环，由服务器 cron 每小时触发 Agent 执行。仓库目录 /home/ai/kylin，skill 目录 automation/tapd-aut |
| `skills/upstream/noodle/skills/adversarial-review` | Test&Verifier（核心） | - |
| `skills/upstream/noodle/skills/ast-grep` | FullStack 工程师（按需） | - |
| `skills/upstream/noodle/skills/brain` | 不分配（正本：`upstream/brainmaxxing/brain`） | - |
| `skills/upstream/noodle/skills/codex` | FullStack 工程师（按需） | - |
| `skills/upstream/noodle/skills/commit` | FullStack 工程师（按需） | Create conventional commit messages. Use when the user says "commit this", "save changes", |
| `skills/upstream/noodle/skills/debugging` | FullStack 工程师, Bug 调查（按需） | - |
| `skills/upstream/noodle/skills/execute` | FullStack 工程师（核心） | - |
| `skills/upstream/noodle/skills/find-skills` | FullStack 工程师（按需） | - |
| `skills/upstream/noodle/skills/frontend-design` | FullStack 工程师, PM&Design（按需） | Create distinctive, production-grade frontend interfaces with high design quality. Use this skill when the use |
| `skills/upstream/noodle/skills/go-best-practices` | FullStack 工程师（按需） | Production Go patterns — lifecycle, concurrency, config, testing, CI. Use when |
| `skills/upstream/noodle/skills/interaction-design` | FullStack 工程师, PM&Design（按需） | Design and implement microinteractions, motion design, transitions, and user feedback |
| `skills/upstream/noodle/skills/make-interfaces-feel-better` | FullStack 工程师（按需） | Design engineering principles for making interfaces feel polished. Use when building UI components, reviewing  |
| `skills/upstream/noodle/skills/meditate` | 不分配（正本：`upstream/brainmaxxing/meditate`） | - |
| `skills/upstream/noodle/skills/noodle` | Chief（按需） | - |
| `skills/upstream/noodle/skills/oops` | Bug 调查（按需） | Infrastructure fix for broken builds, failed tests, stale state, and environment drift. Covers both user-proje |
| `skills/upstream/noodle/skills/plan` | 不分配（正本：`upstream/brainmaxxing/plan`） | - |
| `skills/upstream/noodle/skills/quality` | Test&Verifier（核心） | Post-cook quality gate. Reviews completed cook work for correctness, scope discipline, and principle complianc |
| `skills/upstream/noodle/skills/react-best-practices` | FullStack 工程师（按需） | - |
| `skills/upstream/noodle/skills/refine` | Architect, PM&Design（按需） | - |
| `skills/upstream/noodle/skills/reflect` | 不分配（正本：`pstack/skills/reflect`） | - |
| `skills/upstream/noodle/skills/review` | 不分配（正本：`upstream/brainmaxxing/review`） | - |
| `skills/upstream/noodle/skills/ruminate` | 不分配（正本：`upstream/brainmaxxing/ruminate`） | - |
| `skills/upstream/noodle/skills/schedule` | Chief（按需） | Orders scheduler. Reads .noodle/mise.json, writes .noodle/orders-next.json. Schedules work orders based on bac |
| `skills/upstream/noodle/skills/skill-creator` | FullStack 工程师（按需） | - |
| `skills/upstream/noodle/skills/testing` | FullStack 工程师, Test&Verifier（核心） | Test-driven development workflow for Noodle. Use when testing changes, writing |
| `skills/upstream/noodle/skills/todo` | FullStack 工程师（按需） | - |
| `skills/upstream/noodle/skills/ts-best-practices` | FullStack 工程师（按需） | TypeScript type safety guidelines for writing maximally type-safe code. Apply these patterns |
| `skills/upstream/noodle/skills/unslop` | 不分配（正本：`pstack/skills/unslop`） | - |
| `skills/upstream/noodle/skills/worktree` | FullStack 工程师（按需） | - |
| `skills/upstream/ponytail/skills/ponytail` | FullStack 工程师, Architect（核心） | Lazy senior dev mode: the smallest change that fully solves the task, and a |
| `skills/upstream/ponytail/skills/ponytail-audit` | 运维管家（按需） | Quality audit of a whole repo: bugs, security holes, what breaks under real |
| `skills/upstream/ponytail/skills/ponytail-debt` | FullStack 工程师（按需） | List every `shortcut:` comment (and older `ponytail:` ones) as a debt ledger. One-shot report, |
| `skills/upstream/ponytail/skills/ponytail-gain` | Chief（按需） | Show ponytail's measured savings (code, cost, speed) from the benchmark. |
| `skills/upstream/ponytail/skills/ponytail-help` | FullStack 工程师（按需） | Quick reference for ponytail levels, skills and commands. One-shot display. |
| `skills/upstream/ponytail/skills/ponytail-review` | Test&Verifier, PR 评审（核心） | Quality review of a change: is the logic right, is it safe, does it hold |
| `skills/upstream/ponytail/skills/ponytail-task-to-pr` | Chief（按需） | Turns a task into a GitHub PR, then reviews and fixes it until nothing is |
| `skills/upstream/tools/bombadil` | Test&Verifier（按需） | 对 Web UI / 终端 UI 做属性测试（property-based testing），用大量生成输入验证不变量；与 Playwright 的用户路径取证互补。不是「破坏性测试」。归属 Test&Verifier  |
| `skills/upstream/tools/playwright` | Test&Verifier, PR 评审（按需） | 驱动真实浏览器执行用户路径并留下截图、录屏、响应体与日志证据；用于 Orca 的 verify-<app> 独立验证环节，禁止用编译通过或 mock 结果替代。依赖本机 Playwright CLI 与 Chromium |
| `skills/upstream/verification-skill-example` | Test&Verifier（按需） | 参考资产 / 规则 |
| `skills/upstream/verification-skill-example/.cursor/skills/verify-atlas` | Test&Verifier（按需） | Drive the Atlas workspace UI in a running Harbor Labs desktop build via CDP. Use for screenshots, clicks, send |
| `skills/vault/design-buddy` | PM&Design（核心） | 给封面、配图、图表定尺寸、图型、字号与配色，出图后归档到素材库并做可读性验收。管『图能不能用』，不管『图好不好看』。 |
| `skills/vault/inbox-triage` | Chief, Suport Team（核心） | 把一篇待读内容判域、起标题、抽来源，并决定它进 03_知识、留在收件箱、进选题库还是去重归档。管入口，不管内容深度。 |
| `skills/vault/read-buddy` | Suport Team（核心） | 把长文、播客转写、RSS 全文整理成『可检索 + 可写作』的结构化笔记：原文留存一层，结构化摘录一层，可复用素材一层。 |
| `skills/vault/vault-lint` | Test&Verifier（核心） | 知识库体检：先跑 kb_lint.py 拿机器结论，再补脚本不查的三项（矛盾、敏感信息、存量域错放），最后收敛成本周该修的 5 件。 |

## 统计

- 条目总数：**133**
- 已分配给 9 个 Bot：**126**
- 正本去重后的参考副本（不分配）：**8**
- 无归属：**0**
- 每 Bot 核心包数：Chief 18、FullStack 工程师 19、Test&Verifier 18、PR 评审 7、Bug 调查 7、Architect 9、PM&Design 7、运维管家 7、Suport Team 6

## 安装位置

```bash
./scripts/install-skills.sh --check    # 预演
./scripts/install-skills.sh            # 全量安装到 ~/.orca/bots/<dir>/skills/
./scripts/verify-repo.sh                # 校验零遗漏、正本去重、独立验证者分离
```
