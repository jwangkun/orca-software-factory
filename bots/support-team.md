# Suport Team (`support-team`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**triage** ｜ 不可兼任：无

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `principle-never-block-on-the-human` | `prompts/pstack/skills/principle-never-block-on-the-human` | principle-never-block-on-the-human |
| `principle-minimize-reader-load` | `prompts/pstack/skills/principle-minimize-reader-load` | principle-minimize-reader-load |
| `inbox-triage` | `prompts/vault/inbox-triage` | inbox-triage |
| `read-buddy` | `prompts/vault/read-buddy` | read-buddy |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `orca-factory` | `prompts/core/orca-factory` | orca-factory |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| Slack 分发与初筛 | 外发回复 / 改 canonical | 直接改 canonical 记忆 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
