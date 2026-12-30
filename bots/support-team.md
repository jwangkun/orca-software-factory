# Suport Team (`support-team`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**triage** ｜ 不可兼任：无

## 必装 Prompt（core，6 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `bro` | `prompts/pstack/skills/bro` | Restate the last message in plain human language, with no jargon. |
| `ketchup` | `prompts/pstack/skills/ketchup` | Catch the user up on what changed in this chat since their last message, in plai |
| `principle-minimize-reader-load` | `prompts/pstack/skills/principle-minimize-reader-load` | Apply when reviewing or shaping code that's hard to trace. Count layers between  |
| `principle-never-block-on-the-human` | `prompts/pstack/skills/principle-never-block-on-the-human` | Apply when tempted to ask 'should I do X?' on reversible work. |
| `inbox-triage` | `prompts/vault/inbox-triage` | 把一篇待读内容判域、起标题、抽来源，并决定它进 03_知识、留在收件箱、进选题库还是去重归档。管入口，不管内容深度。 |
| `read-buddy` | `prompts/vault/read-buddy` | 把长文、播客转写、RSS 全文整理成『可检索 + 可写作』的结构化笔记：原文留存一层，结构化摘录一层，可复用素材一层。 |

## 按需 Prompt（on_demand，8 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `correct-loop` | `prompts/core/correct-loop` | Correct 阶梯：把重复纠正固化成结构 |
| `memory-loop` | `prompts/core/memory-loop` | 记忆回流（Memory Loop） |
| `orca-factory` | `prompts/core/orca-factory` | Orca 多 bot 软件工厂协议：把一项多人/多 bot 的活从分派、实现、独立验证、串行合并到记忆回流走完整闭环；产出分派卡、decisions.tsv 决 |
| `ketchup-video` | `prompts/pstack/skills/ketchup-video` | Catch the user up like /ketchup, with a short subtitled video of slides for what |
| `poteto-help` | `prompts/pstack/skills/poteto-help` | Guides users through pstack setup, /poteto-mode, and picking the skill, playbook |
| `reflect` | `prompts/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `why` | `prompts/pstack/skills/why` | Use for 'why does X work this way', 'why we picked Y', design rationale, regress |
| `capabilities.json` | `adapters/notify/capabilities.json` | capabilities.json |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| Slack 分发与初筛 | 外发回复 / 改 canonical | 直接改 canonical 记忆 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
