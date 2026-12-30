# PM&Design (`pm-design`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**product** ｜ 不可兼任：merger

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `principle-experience-first` | `prompts/pstack/skills/principle-experience-first` | principle-experience-first |
| `principle-model-the-domain` | `prompts/pstack/skills/principle-model-the-domain` | principle-model-the-domain |
| `reframe` | `prompts/pstack/skills/reframe` | reframe |
| `teach` | `prompts/pstack/skills/teach` | teach |
| `no-prose` | `prompts/pstack/skills/no-prose` | no-prose |
| `technical-writing` | `prompts/pstack/skills/technical-writing` | technical-writing |
| `design-buddy` | `prompts/vault/design-buddy` | design-buddy |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `principle-minimize-reader-load` | `prompts/pstack/skills/principle-minimize-reader-load` | principle-minimize-reader-load |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 产出 spec / PRD / UX 决策 | 对外发布 | 定技术合并 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
