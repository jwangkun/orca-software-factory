# AI 商机情报 (`ai-opportunity`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**intel** ｜ 不可兼任：无

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `principle-explain-the-number` | `prompts/pstack/skills/principle-explain-the-number` | principle-explain-the-number |
| `principle-experience-first` | `prompts/pstack/skills/principle-experience-first` | principle-experience-first |
| `in-your-own-words` | `prompts/pstack/skills/in-your-own-words` | in-your-own-words |
| `unslop` | `prompts/pstack/skills/unslop` | unslop |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| — | — | — |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 搜集与整理日报 | 对外分发 | 发送未经确认的外部链接 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
