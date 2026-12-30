# AI 商机情报 (`ai-opportunity`)

> 由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest、`docs/BOT-ALLOCATION.md` 与 `prompts/ROUTING.md`。
> 角色层：**intel** ｜ 不可兼任：无

## 必装 Prompt（core，4 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `in-your-own-words` | `prompts/pstack/skills/in-your-own-words` | Restate in your own words what you think the user's goals are and what problem t |
| `principle-experience-first` | `prompts/pstack/skills/principle-experience-first` | Apply when product, UX, or feature-scope tradeoffs come up. Choose user delight  |
| `principle-explain-the-number` | `prompts/pstack/skills/principle-explain-the-number` | Apply before you measure, and before you trust, report, or act on a number you m |
| `unslop` | `prompts/pstack/skills/unslop` | Cut AI tells from any writing. |

## 按需 Prompt（on_demand，4 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `bro` | `prompts/pstack/skills/bro` | Restate the last message in plain human language, with no jargon. |
| `ketchup` | `prompts/pstack/skills/ketchup` | Catch the user up on what changed in this chat since their last message, in plai |
| `reflect` | `prompts/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `technical-writing` | `prompts/pstack/skills/technical-writing` | Layered technical-writing standard: Diátaxis structure, Google developer style s |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 搜集与整理日报 | 对外分发 | 发送未经确认的外部链接 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
