# Suport Team (`support-team`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**triage** ｜ 不可兼任：无

## 必装 Prompt（core，6 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `bro` | `skills/pstack/skills/bro` | Restate the last message in plain human language, with no jargon. |
| `ketchup` | `skills/pstack/skills/ketchup` | Catch the user up on what changed in this chat since their last message, in plai |
| `principle-minimize-reader-load` | `skills/pstack/skills/principle-minimize-reader-load` | Apply when reviewing or shaping code that's hard to trace. Count layers between  |
| `principle-never-block-on-the-human` | `skills/pstack/skills/principle-never-block-on-the-human` | Apply when tempted to ask 'should I do X?' on reversible work. |
| `inbox-triage` | `skills/vault/inbox-triage` | 把一篇待读内容判域、起标题、抽来源，并决定它进 03_知识、留在收件箱、进选题库还是去重归档。管入口，不管内容深度。 |
| `read-buddy` | `skills/vault/read-buddy` | 把长文、播客转写、RSS 全文整理成『可检索 + 可写作』的结构化笔记：原文留存一层，结构化摘录一层，可复用素材一层。 |

## 按需 Prompt（on_demand，8 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `correct-loop` | `skills/core/correct-loop` | 归属：全体 Bot（发现与提议）、Chief（落闸门）、库主（改规则/画像确认）。 |
| `memory-loop` | `skills/core/memory-loop` | 归属：Chief（curator）→ 库主审批。任何 Bot 不得直改 canonical。 |
| `orca-factory` | `skills/core/orca-factory` | Orca 多 bot 软件工厂协议：把一项多人/多 bot 的活从分派、实现、独立验证、串行合并到记忆回流走完整闭环；产出分派卡、decisions.tsv 决 |
| `ketchup-video` | `skills/pstack/skills/ketchup-video` | Catch the user up like /ketchup, with a short subtitled video of slides for what |
| `poteto-help` | `skills/pstack/skills/poteto-help` | Guides users through pstack setup, /poteto-mode, and picking the skill, playbook |
| `reflect` | `skills/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `why` | `skills/pstack/skills/why` | Use for 'why does X work this way', 'why we picked Y', design rationale, regress |
| `capabilities.json` | `adapters/notify/capabilities.json` | capabilities.json |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| Slack 分发与初筛 | 外发回复 / 改 canonical | 直接改 canonical 记忆 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `skills/core/correct-loop/SKILL.md`。
