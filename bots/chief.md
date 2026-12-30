# Chief (`chief`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**coordinator** ｜ 不可兼任：implementer, independent-verifier

## 必装 Prompt（core，20 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `SKILL.md` | `SKILL.md` | SKILL.md |
| `memory-loop` | `prompts/core/memory-loop` | 记忆回流（Memory Loop） |
| `orca-factory` | `prompts/core/orca-factory` | Orca 多 bot 软件工厂协议：把一项多人/多 bot 的活从分派、实现、独立验证、串行合并到记忆回流走完整闭环；产出分派卡、decisions.tsv 决 |
| `overnight` | `prompts/core/overnight` | Overnight / 无人值守契约 |
| `arena` | `prompts/pstack/skills/arena` | Spawn N parallel candidates at the same task, pick a base, graft the strongest p |
| `ketchup` | `prompts/pstack/skills/ketchup` | Catch the user up on what changed in this chat since their last message, in plai |
| `poteto-help` | `prompts/pstack/skills/poteto-help` | Guides users through pstack setup, /poteto-mode, and picking the skill, playbook |
| `poteto-mode` | `prompts/pstack/skills/poteto-mode` | poteto's agent style for concise, detailed responses, deliberate subagents, unsl |
| `principle-never-block-on-the-human` | `prompts/pstack/skills/principle-never-block-on-the-human` | Apply when tempted to ask 'should I do X?' on reversible work. |
| `principle-outcome-oriented-execution` | `prompts/pstack/skills/principle-outcome-oriented-execution` | Apply during planned rewrites and migrations with explicit phase boundaries. Con |
| `principle-separate-before-serializing-shared-state` | `prompts/pstack/skills/principle-separate-before-serializing-shared-state` | Apply when concurrent actors might write to the same file, branch, key, or state |
| `setup-pstack` | `prompts/pstack/skills/setup-pstack` | Configure which models pstack uses per role and at what reasoning budget. Detect |
| `show-me-your-work` | `prompts/pstack/skills/show-me-your-work` | Keep a reviewable decision trail for long-running or unattended work: a TSV log  |
| `reflect` | `prompts/upstream/brainmaxxing/reflect` | - |
| `inbox-triage` | `prompts/vault/inbox-triage` | 把一篇待读内容判域、起标题、抽来源，并决定它进 03_知识、留在收件箱、进选题库还是去重归档。管入口，不管内容深度。 |
| `orca-software-factory` | `prompts/vault/orca-software-factory` | Orca 多 bot 软件工厂协议：把一项多人/多 bot 的活从分派、实现、独立验证、串行合并到记忆回流走完整闭环；产出分派卡、decisions.tsv 决 |
| `policy.md` | `references/obsidian/policy.md` | policy.md |
| `guidance` | `references/obsidian/guidance` | 参考资产 / 规则 |
| `autonomy-loop` | `prompts/core/autonomy-loop` | 无人值守循环契约（Autonomy Loop） |
| `size-routing` | `prompts/core/size-routing` | Phase 0 · 复杂度分流（Size Routing） |

## 按需 Prompt（on_demand，29 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `bro` | `prompts/pstack/skills/bro` | Restate the last message in plain human language, with no jargon. |
| `ketchup-video` | `prompts/pstack/skills/ketchup-video` | Catch the user up like /ketchup, with a short subtitled video of slides for what |
| `make-bot-ui` | `prompts/pstack/skills/make-bot-ui` | - |
| `principle-build-the-lever` | `prompts/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `principle-encode-lessons-in-structure` | `prompts/pstack/skills/principle-encode-lessons-in-structure` | Apply when you catch yourself writing the same instruction a second time, or not |
| `principle-laziness-protocol` | `prompts/pstack/skills/principle-laziness-protocol` | Apply when refactoring, evaluating diff size, or tempted to add abstractions, la |
| `principle-sequence-verifiable-units` | `prompts/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `reflect` | `prompts/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `swarm` | `prompts/pstack/skills/swarm` | Fan out N parallel workers, drain them, and return one report. Use for /swarm, ' |
| `brain` | `prompts/upstream/brainmaxxing/brain` | - |
| `meditate` | `prompts/upstream/brainmaxxing/meditate` | - |
| `plan` | `prompts/upstream/brainmaxxing/plan` | - |
| `review` | `prompts/upstream/brainmaxxing/review` | - |
| `ruminate` | `prompts/upstream/brainmaxxing/ruminate` | - |
| `noodle` | `prompts/upstream/noodle/skills/noodle` | - |
| `schedule` | `prompts/upstream/noodle/skills/schedule` | Orders scheduler. Reads .noodle/mise.json, writes .noodle/orders-next.json. Sche |
| `README.md` | `adapters/README.md` | README.md |
| `capabilities.json` | `adapters/notify/capabilities.json` | capabilities.json |
| `sources.json` | `adapters/tasks/sources.json` | sources.json |
| `devflow.md` | `prompts/upstream/devflow/workflows/devflow.md` | devflow.md |
| `start-workflow.md` | `prompts/upstream/devflow/runtime/start-workflow.md` | start-workflow.md |
| `workflow-state-spec.md` | `prompts/upstream/devflow/runtime/workflow-state-spec.md` | workflow-state-spec.md |
| `leader.md` | `prompts/upstream/devflow/rules/leader.md` | leader.md |
| `devflow-leader.md` | `prompts/upstream/devflow/agents/devflow-leader.md` | devflow-leader.md |
| `global.md` | `prompts/upstream/devflow/rules/global.md` | global.md |
| `devflow.defaults.yaml` | `prompts/upstream/devflow/assets/devflow.defaults.yaml` | devflow.defaults.yaml |
| `workflow-state-template.json` | `prompts/upstream/devflow/assets/workflow-state-template.json` | workflow-state-template.json |
| `sub-developer-prompt.md` | `prompts/upstream/devflow/assets/sub-developer-prompt.md` | sub-developer-prompt.md |
| `knowledge-distillation` | `prompts/upstream/devflow/skills/knowledge-distillation` | 通用知识沉淀能力 - 提供从项目交付过程中提炼可复用经验、教训和模式的标准化方法论，包括信息收集、精简提炼、结构化输出。不绑定任何特定工作流或存储方式。当用户说 |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 只读检查 / 分派与串行合并 / 写 signals | 合并主分支 / 改 rule/画像/canonical / 改自动化 prompt | 亲自实现 / 判独立验证 / git push / 对外发布 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
