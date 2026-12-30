# Prompt 总目录

> 全部提示词资产的逐项索引。角色分配见 `docs/BOT-ALLOCATION.md`，**全量归属路由表**见 `prompts/ROUTING.md`，正本去重规则见 `docs/PROMPT-CANON.md`，机器可读清单见 `bots/manifest.json`。

## 统计

| 分区 | 说明 | 来源 / 许可 |
| --- | --- | --- |
| `core/` | Orca 原生：主协议、验证铁律、Correct 阶梯、记忆回流、夜班契约、无人值守循环 | 本仓库，MIT |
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

## upstream/noodle 29 个执行期 Skill

- [`adversarial-review`](upstream/noodle/skills/adversarial-review/SKILL.md)
- [`ast-grep`](upstream/noodle/skills/ast-grep/SKILL.md)
- [`brain`](upstream/noodle/skills/brain/SKILL.md)
- [`codex`](upstream/noodle/skills/codex/SKILL.md)
- [`commit`](upstream/noodle/skills/commit/SKILL.md)
- [`debugging`](upstream/noodle/skills/debugging/SKILL.md)
- [`execute`](upstream/noodle/skills/execute/SKILL.md)
- [`find-skills`](upstream/noodle/skills/find-skills/SKILL.md)
- [`frontend-design`](upstream/noodle/skills/frontend-design/SKILL.md)
- [`go-best-practices`](upstream/noodle/skills/go-best-practices/SKILL.md)
- [`interaction-design`](upstream/noodle/skills/interaction-design/SKILL.md)
- [`make-interfaces-feel-better`](upstream/noodle/skills/make-interfaces-feel-better/SKILL.md)
- [`meditate`](upstream/noodle/skills/meditate/SKILL.md)
- [`noodle`](upstream/noodle/skills/noodle/SKILL.md)
- [`oops`](upstream/noodle/skills/oops/SKILL.md)
- [`plan`](upstream/noodle/skills/plan/SKILL.md)
- [`quality`](upstream/noodle/skills/quality/SKILL.md)
- [`react-best-practices`](upstream/noodle/skills/react-best-practices/SKILL.md)
- [`refine`](upstream/noodle/skills/refine/SKILL.md)
- [`reflect`](upstream/noodle/skills/reflect/SKILL.md)
- [`review`](upstream/noodle/skills/review/SKILL.md)
- [`ruminate`](upstream/noodle/skills/ruminate/SKILL.md)
- [`schedule`](upstream/noodle/skills/schedule/SKILL.md)
- [`skill-creator`](upstream/noodle/skills/skill-creator/SKILL.md)
- [`testing`](upstream/noodle/skills/testing/SKILL.md)
- [`todo`](upstream/noodle/skills/todo/SKILL.md)
- [`ts-best-practices`](upstream/noodle/skills/ts-best-practices/SKILL.md)
- [`unslop`](upstream/noodle/skills/unslop/SKILL.md)
- [`worktree`](upstream/noodle/skills/worktree/SKILL.md)

## 其它 Prompt 资产

- `prompts/core/verify-gate/PROMPT.md`
- `prompts/core/verify-gate/verify-app-index.md`
- `prompts/core/memory-loop/PROMPT.md`
- `prompts/core/autonomy-loop/PROMPT.md`
- `prompts/core/orca-factory/SKILL.md`
- `prompts/core/orca-factory/dispatch-card.md`
- `prompts/core/overnight/PROMPT.md`
- `prompts/core/correct-loop/PROMPT.md`
- `prompts/upstream/devflow/README.md`
- `prompts/upstream/devflow/checklists/gate-code-review.md`
- `prompts/upstream/devflow/checklists/gate-task-03.md`
- `prompts/upstream/devflow/runtime/start-workflow.md`
- `prompts/upstream/devflow/runtime/workflow-state-spec.md`
- `prompts/upstream/devflow/workflows/devflow.md`
- `prompts/upstream/devflow/agents/devflow-architect.md`
- `prompts/upstream/devflow/agents/devflow-code-reviewer.md`
- `prompts/upstream/devflow/agents/devflow-developer.md`
- `prompts/upstream/devflow/agents/devflow-knowledge-engineer.md`
- `prompts/upstream/devflow/agents/devflow-leader.md`
- `prompts/upstream/devflow/agents/devflow-solo-developer.md`
- `prompts/upstream/devflow/agents/devflow-test-engineer.md`
- `prompts/upstream/devflow/docs/devflow-handbook.md`
- `prompts/upstream/devflow/rules/architect.md`
- `prompts/upstream/devflow/rules/code-review.md`
- `prompts/upstream/devflow/rules/developer.md`
- `prompts/upstream/devflow/rules/global.md`
- `prompts/upstream/devflow/rules/knowledge-engineer.md`
- `prompts/upstream/devflow/rules/lang-golang.md`
- `prompts/upstream/devflow/rules/leader.md`
- `prompts/upstream/devflow/rules/sql-standard.md`
- `prompts/upstream/devflow/rules/tester.md`
- `prompts/upstream/devflow/commands/abort-devflow.md`
- `prompts/upstream/devflow/commands/analyze-requirement.md`
- `prompts/upstream/devflow/commands/design-solution.md`
- `prompts/upstream/devflow/commands/develop-code.md`
- `prompts/upstream/devflow/commands/distill-knowledge.md`
- `prompts/upstream/devflow/commands/git-commit.md`
- `prompts/upstream/devflow/commands/git-prepare.md`
- `prompts/upstream/devflow/commands/resume-devflow.md`
- `prompts/upstream/devflow/commands/review-code.md`
- `prompts/upstream/devflow/commands/run-tests.md`
- `prompts/upstream/devflow/commands/start-devflow.md`
- `prompts/upstream/devflow/commands/status-devflow.md`
- `prompts/upstream/devflow/assets/sub-developer-prompt.md`
- `prompts/upstream/brainmaxxing/CLAUDE.md`
- `prompts/upstream/brainmaxxing/README.md`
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
- `prompts/upstream/how/README.md`
- `prompts/upstream/how/SKILL.md`
- `prompts/upstream/how/references/critic-prompt.md`
- `prompts/upstream/how/references/critique-rubric.md`
- `prompts/upstream/how/references/explainer-prompt.md`
- `prompts/upstream/how/references/explorer-prompt.md`
- `prompts/upstream/kylin-autodev/README.md`
- `prompts/upstream/kylin-autodev/source/automation/tapd-autodev/README.md`
- `prompts/upstream/kylin-autodev/source/automation/tapd-autodev/SKILL.md`
- `prompts/upstream/kylin-autodev/source/automation/tapd-autodev/briefing-example.md`
- `prompts/upstream/kylin-autodev/docs/01-自动化系统完整分析.md`
- `prompts/upstream/kylin-autodev/docs/02-定时任务清单.md`
- `prompts/upstream/kylin-autodev/docs/03-CLI清单.md`
- `prompts/upstream/kylin-autodev/docs/04-任务获取.md`
- `prompts/upstream/kylin-autodev/docs/05-下载安装.md`
- `prompts/upstream/kylin-autodev/docs/06-任务开发工作流.md`
- `prompts/upstream/kylin-autodev/docs/07-异常处理.md`
- `prompts/upstream/kylin-autodev/docs/08-通知协议.md`
- `prompts/upstream/kylin-autodev/docs/09-TAPD-CLI参考.md`
- `prompts/upstream/kylin-autodev/docs/10-部署与漂移对账.md`
- `prompts/upstream/kylin-autodev/docs/11-主代理治理.md`
- `prompts/upstream/kylin-autodev/docs/12-项目背景与协作闭环.md`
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

## Obsidian 笔记与方法资产

- `references/obsidian/AGENTS.md`
- `references/obsidian/_SOP.md`
- `references/obsidian/policy.md`
- `references/obsidian/guidance/GUID-不编造-数字须有证据.md`
- `references/obsidian/guidance/GUID-合规脱敏红线.md`
- `references/obsidian/guidance/GUID-对外发布先库主确认.md`
- `references/obsidian/guidance/GUID-拿不准留待分类.md`
- `references/obsidian/guidance/GUID-结论先行-清单化.md`
- `references/obsidian/guidance/GUID-能逆不删-先证据.md`
- `references/obsidian/guidance/GUID-规则画像改动需库主确认.md`
- `references/obsidian/guidance/GUID-记忆写入走提议.md`
- `references/obsidian/guidance/GUID-链接用短名-零死链.md`
- `references/obsidian/signals/SIG-2026-12-30-observation-pstack-24-原则与-60-技能未与-Orca-体系整合.md`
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
- `references/obsidian/decisions/DEC-2026-10-21-01-六层八目录结构.md`
- `references/obsidian/decisions/DEC-2026-10-21-02-去重只归档不删除.md`
- `references/obsidian/decisions/DEC-2026-10-21-03-收件箱低置信度不硬分类.md`
- `references/obsidian/decisions/DEC-2026-10-21-04-知识笔记七字段frontmatter.md`
- `references/obsidian/decisions/DEC-2026-10-21-05-Agent不git提交-规则画像需人确认.md`
- `references/obsidian/decisions/DEC-2026-10-21-09-13域不精简-预留域保持空.md`
- `references/obsidian/decisions/DEC-2026-10-21-10-补frontmatter只干跑.md`
- `references/obsidian/decisions/DEC-2026-12-25-01-v2.0四平面映射六层基因不变.md`
- `references/obsidian/decisions/DEC-2026-12-25-02-记忆工厂落位00_底座-与旧三件并存.md`
- `references/obsidian/decisions/DEC-2026-12-25-03-行动账本落位05_运转.md`
- `references/obsidian/decisions/DEC-2026-12-25-04-真库v2迁移-备份先行-垃圾清理3项.md`
- `references/obsidian/decisions/DEC-2026-12-25-05-死链修复-去括号留文字.md`
- `references/obsidian/decisions/DEC-2026-12-25-06-v2迁移不动obsidian配置.md`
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
- `references/obsidian/rules/v2-词表与枚举.md`
- `references/obsidian/rules/仓库规则.md`
- `references/obsidian/rules/分类规则.md`
- `references/obsidian/rules/命名与元数据规范.md`
- `references/obsidian/rules/目录职责.md`
- `references/obsidian/rules/知识库编译规范.md`
- `references/obsidian/rules/行动账本规范.md`
- `references/obsidian/rules/记忆工厂协议.md`
