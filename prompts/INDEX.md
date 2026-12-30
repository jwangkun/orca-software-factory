# Prompt 总目录

> 本仓库全部提示词资产的索引。安装方式见 `scripts/install-prompts.sh`，角色分配见 `docs/BOT-ALLOCATION.md`，**81 项全量归属表**见 `prompts/ROUTING.md`，机器可读清单见 `bots/manifest.json`。

## 统计

| 分区 | 说明 | 来源 / 许可 |
| --- | --- | --- |
| `core/` | Orca 原生协议、验证铁律、Correct 阶梯、记忆回流、夜班契约 | 本仓库，MIT |
| `pstack/skills/` | 60 个 Skill（24 原则 + 36 技能）+ 2 个 subagent + 10 篇官方 Guide | `cursor/plugins/pstack` v0.15.51，MIT，Lauren Tan |
| `upstream/noodle/` | 调度/执行 Skill、4 个 backlog adapter、配置样例 | `poteto/noodle` v0.1.5，MIT |
| `upstream/brainmaxxing/` | 6 个记忆 Skill、2 个 hook、起始 `brain/` | `poteto/brainmaxxing`，MIT |
| `upstream/how/` | 老代码解释 Skill | `poteto/how`，MIT |
| `upstream/verification-skill-example/` | 验证技能形状示例（虚构数据，无 license） | `poteto/verification-skill-example` |
| `upstream/tools/` | Playwright / Bombadil 在 Orca 中的用法卡 | 本仓库，MIT |
| `vault/` | Obsidian 知识库 6 个 Skill | 本机 vault，库主自有 |

## pstack 60 Skill（24 原则 + 36 技能）

### 24 条原则

- [`principle-attack-the-premise`](pstack/skills/principle-attack-the-premise/SKILL.md)
- [`principle-boundary-discipline`](pstack/skills/principle-boundary-discipline/SKILL.md)
- [`principle-build-the-lever`](pstack/skills/principle-build-the-lever/SKILL.md)
- [`principle-encode-lessons-in-structure`](pstack/skills/principle-encode-lessons-in-structure/SKILL.md)
- [`principle-exhaust-the-design-space`](pstack/skills/principle-exhaust-the-design-space/SKILL.md)
- [`principle-experience-first`](pstack/skills/principle-experience-first/SKILL.md)
- [`principle-explain-the-number`](pstack/skills/principle-explain-the-number/SKILL.md)
- [`principle-fix-root-causes`](pstack/skills/principle-fix-root-causes/SKILL.md)
- [`principle-foundational-thinking`](pstack/skills/principle-foundational-thinking/SKILL.md)
- [`principle-guard-the-context-window`](pstack/skills/principle-guard-the-context-window/SKILL.md)
- [`principle-laziness-protocol`](pstack/skills/principle-laziness-protocol/SKILL.md)
- [`principle-make-operations-idempotent`](pstack/skills/principle-make-operations-idempotent/SKILL.md)
- [`principle-migrate-callers-then-delete-legacy-apis`](pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md)
- [`principle-minimize-reader-load`](pstack/skills/principle-minimize-reader-load/SKILL.md)
- [`principle-model-the-domain`](pstack/skills/principle-model-the-domain/SKILL.md)
- [`principle-never-block-on-the-human`](pstack/skills/principle-never-block-on-the-human/SKILL.md)
- [`principle-outcome-oriented-execution`](pstack/skills/principle-outcome-oriented-execution/SKILL.md)
- [`principle-prove-it-works`](pstack/skills/principle-prove-it-works/SKILL.md)
- [`principle-redesign-from-first-principles`](pstack/skills/principle-redesign-from-first-principles/SKILL.md)
- [`principle-separate-before-serializing-shared-state`](pstack/skills/principle-separate-before-serializing-shared-state/SKILL.md)
- [`principle-sequence-verifiable-units`](pstack/skills/principle-sequence-verifiable-units/SKILL.md)
- [`principle-subtract-before-you-add`](pstack/skills/principle-subtract-before-you-add/SKILL.md)
- [`principle-test-behavior-not-implementation`](pstack/skills/principle-test-behavior-not-implementation/SKILL.md)
- [`principle-type-system-discipline`](pstack/skills/principle-type-system-discipline/SKILL.md)

### 36 个技能

- [`architect`](pstack/skills/architect/SKILL.md)
- [`arena`](pstack/skills/arena/SKILL.md)
- [`automate-me`](pstack/skills/automate-me/SKILL.md)
- [`benchmark-checklist`](pstack/skills/benchmark-checklist/SKILL.md)
- [`blast-radius`](pstack/skills/blast-radius/SKILL.md)
- [`bro`](pstack/skills/bro/SKILL.md)
- [`correct`](pstack/skills/correct/SKILL.md)
- [`create-formal-verification-skill`](pstack/skills/create-formal-verification-skill/SKILL.md)
- [`create-verification-skill`](pstack/skills/create-verification-skill/SKILL.md)
- [`figure-it-out`](pstack/skills/figure-it-out/SKILL.md)
- [`how`](pstack/skills/how/SKILL.md)
- [`in-your-own-words`](pstack/skills/in-your-own-words/SKILL.md)
- [`interrogate`](pstack/skills/interrogate/SKILL.md)
- [`ketchup`](pstack/skills/ketchup/SKILL.md)
- [`ketchup-video`](pstack/skills/ketchup-video/SKILL.md)
- [`maintain-formal-verification-skill`](pstack/skills/maintain-formal-verification-skill/SKILL.md)
- [`maintain-verification-skill`](pstack/skills/maintain-verification-skill/SKILL.md)
- [`make-bot-ui`](pstack/skills/make-bot-ui/SKILL.md)
- [`no-comments`](pstack/skills/no-comments/SKILL.md)
- [`no-prose`](pstack/skills/no-prose/SKILL.md)
- [`poteto-help`](pstack/skills/poteto-help/SKILL.md)
- [`poteto-mode`](pstack/skills/poteto-mode/SKILL.md)
- [`recall`](pstack/skills/recall/SKILL.md)
- [`reflect`](pstack/skills/reflect/SKILL.md)
- [`reframe`](pstack/skills/reframe/SKILL.md)
- [`setup-pstack`](pstack/skills/setup-pstack/SKILL.md)
- [`sharpen`](pstack/skills/sharpen/SKILL.md)
- [`show-me-your-work`](pstack/skills/show-me-your-work/SKILL.md)
- [`statechart`](pstack/skills/statechart/SKILL.md)
- [`swarm`](pstack/skills/swarm/SKILL.md)
- [`tdd`](pstack/skills/tdd/SKILL.md)
- [`teach`](pstack/skills/teach/SKILL.md)
- [`technical-writing`](pstack/skills/technical-writing/SKILL.md)
- [`typescript-best-practices`](pstack/skills/typescript-best-practices/SKILL.md)
- [`unslop`](pstack/skills/unslop/SKILL.md)
- [`why`](pstack/skills/why/SKILL.md)

## 其它 Prompt 资产

- `prompts/core/verify-gate/PROMPT.md`
- `prompts/core/verify-gate/verify-app-index.md`
- `prompts/core/memory-loop/PROMPT.md`
- `prompts/core/orca-factory/SKILL.md`
- `prompts/core/orca-factory/dispatch-card.md`
- `prompts/core/overnight/PROMPT.md`
- `prompts/core/correct-loop/PROMPT.md`
- `prompts/pstack/agents/comment-sicko.md`
- `prompts/pstack/agents/poteto-agent.md`
- `prompts/pstack/docs/guide/01-setup.md`
- `prompts/pstack/docs/guide/02-poteto-mode.md`
- `prompts/pstack/docs/guide/03-understand.md`
- `prompts/pstack/docs/guide/04-design.md`
- `prompts/pstack/docs/guide/05-build-and-clean.md`
- `prompts/pstack/docs/guide/06-verify-and-ship.md`
- `prompts/pstack/docs/guide/07-overnight.md`
- `prompts/pstack/docs/guide/08-principles.md`
- `prompts/pstack/docs/guide/09-make-it-yours.md`
- `prompts/pstack/docs/guide/10-recipes-and-pitfalls.md`
- `prompts/pstack/docs/guide/README.md`
- `prompts/pstack/docs/harness/claude-code.md`
- `prompts/vault/creator-buddy/SKILL.md`
- `prompts/vault/inbox-triage/SKILL.md`
- `prompts/vault/orca-software-factory/README.md`
- `prompts/vault/orca-software-factory/SKILL.md`
- `prompts/vault/orca-software-factory/references/SKILL-protocol-v1.md`
- `prompts/vault/orca-software-factory/examples/首轮实跑-2026-12-30.md`
- `prompts/vault/orca-software-factory/templates/bootstrap-roles.md`
- `prompts/vault/orca-software-factory/templates/dispatch-card.md`
- `prompts/vault/orca-software-factory/templates/verify-app-index.md`
- `prompts/vault/read-buddy/SKILL.md`
- `prompts/vault/vault-lint/SKILL.md`
- `prompts/vault/design-buddy/SKILL.md`
- `prompts/upstream/tools/bombadil.md`
- `prompts/upstream/tools/playwright.md`
- `prompts/upstream/brainmaxxing/plan/SKILL.md`
- `prompts/upstream/brainmaxxing/reflect/SKILL.md`
- `prompts/upstream/brainmaxxing/meditate/SKILL.md`
- `prompts/upstream/brainmaxxing/meditate/references/agents.md`
- `prompts/upstream/brainmaxxing/review/SKILL.md`
- `prompts/upstream/brainmaxxing/ruminate/SKILL.md`
- `prompts/upstream/brainmaxxing/brain/SKILL.md`
- `prompts/upstream/brainmaxxing/brain/index.md`
- `prompts/upstream/brainmaxxing/brain/principles.md`
- `prompts/upstream/brainmaxxing/brain/plans/index.md`
- `prompts/upstream/brainmaxxing/brain/codebase/factory-loop-smoke-test.md`
- `prompts/upstream/brainmaxxing/brain/principles/boundary-discipline.md`
- `prompts/upstream/brainmaxxing/brain/principles/cost-aware-delegation.md`
- `prompts/upstream/brainmaxxing/brain/principles/encode-lessons-in-structure.md`
- `prompts/upstream/brainmaxxing/brain/principles/exhaust-the-design-space.md`
- `prompts/upstream/brainmaxxing/brain/principles/experience-first.md`
- `prompts/upstream/brainmaxxing/brain/principles/fix-root-causes.md`
- `prompts/upstream/brainmaxxing/brain/principles/foundational-thinking.md`
- `prompts/upstream/brainmaxxing/brain/principles/guard-the-context-window.md`
- `prompts/upstream/brainmaxxing/brain/principles/make-operations-idempotent.md`
- `prompts/upstream/brainmaxxing/brain/principles/migrate-callers-then-delete-legacy-apis.md`
- `prompts/upstream/brainmaxxing/brain/principles/never-block-on-the-human.md`
- `prompts/upstream/brainmaxxing/brain/principles/outcome-oriented-execution.md`
- `prompts/upstream/brainmaxxing/brain/principles/prove-it-works.md`
- `prompts/upstream/brainmaxxing/brain/principles/redesign-from-first-principles.md`
- `prompts/upstream/brainmaxxing/brain/principles/serialize-shared-state-mutations.md`
- `prompts/upstream/brainmaxxing/brain/principles/subtract-before-you-add.md`
- `prompts/upstream/how/SKILL.md`
- `prompts/upstream/how/references/critic-prompt.md`
- `prompts/upstream/how/references/critique-rubric.md`
- `prompts/upstream/how/references/explainer-prompt.md`
- `prompts/upstream/how/references/explorer-prompt.md`
- `prompts/upstream/verification-skill-example/README.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/SKILL.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/README.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/command-palette.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/extensions-catalog.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/file-browser.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/follow-ups.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/hosted-runtimes.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/left-rail.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/live-preview.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/live-replies.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/log-pane.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/multi-surface-journeys.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/new-session.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/odds-and-ends.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/overlays-and-links.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/preferences.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/project-brief.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/prompt-banners.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/prompt-box.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/remote-machines.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/review-requests.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/runbook.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/scheduled-jobs.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/session-menu.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/session-rows.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/shared-sessions.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/shell-pane.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/sign-in.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/split-view.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/toasts.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/transcript.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/unattended-runs.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/web-pane.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/working-tree.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/workspace-chrome.md`
- `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas/references/features/workspace-groups.md`
- `prompts/upstream/noodle/schedule/SKILL.md`
- `prompts/upstream/noodle/noodle-skill/SKILL.md`
- `prompts/upstream/noodle/noodle-skill/references/configuration.md`
- `prompts/upstream/noodle/noodle-skill/references/skill-authoring.md`
- `prompts/upstream/noodle/execute/SKILL.md`

## Obsidian 笔记与方法资产

- `references/obsidian/AGENTS.md`
- `references/obsidian/_SOP.md`
- `references/obsidian/分发/manifest.example.json`
- `references/obsidian/模板/T-事实.md`
- `references/obsidian/模板/T-信号.md`
- `references/obsidian/模板/T-内容卡.md`
- `references/obsidian/模板/T-决策.md`
- `references/obsidian/模板/T-审阅.md`
- `references/obsidian/模板/T-对话沉淀.md`
- `references/obsidian/模板/T-技能.md`
- `references/obsidian/模板/T-指导.md`
- `references/obsidian/模板/T-提议.md`
- `references/obsidian/模板/T-日报.md`
- `references/obsidian/模板/T-知识-实体.md`
- `references/obsidian/模板/T-知识-实测数据.md`
- `references/obsidian/模板/T-知识-对比.md`
- `references/obsidian/模板/T-知识-方法论.md`
- `references/obsidian/模板/T-知识-概念.md`
- `references/obsidian/模板/T-行动卡.md`
- `references/obsidian/模板/作品卡.md`
- `references/obsidian/模板/周复盘.md`
- `references/obsidian/模板/月复盘.md`
- `references/obsidian/模板/知识笔记.md`
- `references/obsidian/模板/选题卡.md`
- `references/obsidian/模板/阅读笔记.md`
- `references/obsidian/notes/poteto软件工厂可复现手册.md`
- `references/obsidian/notes/poteto软件工厂网传说法核查表.md`
- `references/obsidian/notes/软件工厂专区.md`
- `references/obsidian/scripts/README.md`
- `references/obsidian/scripts/build_bootstrap.py`
- `references/obsidian/scripts/check_refs.py`
- `references/obsidian/scripts/kb_deadlink_fix.py`
- `references/obsidian/scripts/kb_frontmatter.py`
- `references/obsidian/scripts/kb_index.py`
- `references/obsidian/scripts/kb_lint.py`
- `references/obsidian/scripts/kb_migrate.py`
- `references/obsidian/scripts/kb_migrate_v2.py`
- `references/obsidian/scripts/kb_reclassify.py`
- `references/obsidian/scripts/new_note.py`
- `references/obsidian/scripts/vault_lint.py`
- `references/obsidian/scripts/__pycache__/kb_index.cpython-314.pyc`
- `references/obsidian/scripts/__pycache__/kb_lint.cpython-314.pyc`
- `references/obsidian/rules/v2-词表与枚举.md`
- `references/obsidian/rules/仓库规则.md`
- `references/obsidian/rules/分类规则.md`
- `references/obsidian/rules/命名与元数据规范.md`
- `references/obsidian/rules/目录职责.md`
- `references/obsidian/rules/知识库编译规范.md`
- `references/obsidian/rules/行动账本规范.md`
- `references/obsidian/rules/记忆工厂协议.md`
