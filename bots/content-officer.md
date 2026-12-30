# 内容创作官 (`content-officer`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**content** ｜ 不可兼任：无

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `principle-subtract-before-you-add` | `prompts/pstack/skills/principle-subtract-before-you-add` | principle-subtract-before-you-add |
| `principle-minimize-reader-load` | `prompts/pstack/skills/principle-minimize-reader-load` | principle-minimize-reader-load |
| `technical-writing` | `prompts/pstack/skills/technical-writing` | technical-writing |
| `unslop` | `prompts/pstack/skills/unslop` | unslop |
| `no-prose` | `prompts/pstack/skills/no-prose` | no-prose |
| `creator-buddy` | `prompts/vault/creator-buddy` | creator-buddy |
| `模板` | `references/obsidian/模板` | 模板 |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `in-your-own-words` | `prompts/pstack/skills/in-your-own-words` | in-your-own-words |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 选题、草稿、数据复盘 | 对外发布 | 绕过库主直接发布 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
