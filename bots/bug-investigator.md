# Bug 调查 (`bug-investigator`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**investigator** ｜ 不可兼任：merger

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `correct-loop` | `prompts/core/correct-loop` | correct-loop |
| `figure-it-out` | `prompts/pstack/skills/figure-it-out` | figure-it-out |
| `how` | `prompts/pstack/skills/how` | how |
| `why` | `prompts/pstack/skills/why` | why |
| `principle-fix-root-causes` | `prompts/pstack/skills/principle-fix-root-causes` | principle-fix-root-causes |
| `recall` | `prompts/pstack/skills/recall` | recall |
| `principle-explain-the-number` | `prompts/pstack/skills/principle-explain-the-number` | principle-explain-the-number |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `principle-attack-the-premise` | `prompts/pstack/skills/principle-attack-the-premise` | principle-attack-the-premise |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 复现与定位，写根因报告 | 改规则/CI | 直接合并修复 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
