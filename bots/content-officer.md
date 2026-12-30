# 内容创作官 (`content-officer`)

> 由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest、`docs/BOT-ALLOCATION.md` 与 `prompts/ROUTING.md`。
> 角色层：**content** ｜ 不可兼任：无

## 必装 Prompt（core，9 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `arena` | `prompts/pstack/skills/arena` | Spawn N parallel candidates at the same task, pick a base, graft the strongest p |
| `no-prose` | `prompts/pstack/skills/no-prose` | Audit unstructured agent-facing prose, replace enforceable rules with code, type |
| `principle-minimize-reader-load` | `prompts/pstack/skills/principle-minimize-reader-load` | Apply when reviewing or shaping code that's hard to trace. Count layers between  |
| `principle-subtract-before-you-add` | `prompts/pstack/skills/principle-subtract-before-you-add` | Apply when sequencing an addition, refactor, or rewrite. Remove dead code, redun |
| `reflect` | `prompts/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `technical-writing` | `prompts/pstack/skills/technical-writing` | Layered technical-writing standard: Diátaxis structure, Google developer style s |
| `unslop` | `prompts/pstack/skills/unslop` | Cut AI tells from any writing. |
| `creator-buddy` | `prompts/vault/creator-buddy` | 从阅读笔记和爆款样本里出选题，用四项打分判断主推/储备/不写，并产出可直接开写的选题卡。管『写什么』，不管『怎么写完』。 |
| `模板` | `references/obsidian/模板` | Orca 原生协议/提示词 |

## 按需 Prompt（on_demand，7 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `bro` | `prompts/pstack/skills/bro` | Restate the last message in plain human language, with no jargon. |
| `in-your-own-words` | `prompts/pstack/skills/in-your-own-words` | Restate in your own words what you think the user's goals are and what problem t |
| `ketchup` | `prompts/pstack/skills/ketchup` | Catch the user up on what changed in this chat since their last message, in plai |
| `ketchup-video` | `prompts/pstack/skills/ketchup-video` | Catch the user up like /ketchup, with a short subtitled video of slides for what |
| `principle-build-the-lever` | `prompts/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `principle-sequence-verifiable-units` | `prompts/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `plan` | `prompts/upstream/brainmaxxing/plan` | - |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 选题、草稿、数据复盘 | 对外发布 | 绕过库主直接发布 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
