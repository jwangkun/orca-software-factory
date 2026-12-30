# 运维管家 (`ops-steward`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**ops** ｜ 不可兼任：implementer

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `overnight` | `prompts/core/overnight` | overnight |
| `principle-make-operations-idempotent` | `prompts/pstack/skills/principle-make-operations-idempotent` | principle-make-operations-idempotent |
| `principle-guard-the-context-window` | `prompts/pstack/skills/principle-guard-the-context-window` | principle-guard-the-context-window |
| `automate-me` | `prompts/pstack/skills/automate-me` | automate-me |
| `blast-radius` | `prompts/pstack/skills/blast-radius` | blast-radius |
| `show-me-your-work` | `prompts/pstack/skills/show-me-your-work` | show-me-your-work |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `principle-never-block-on-the-human` | `prompts/pstack/skills/principle-never-block-on-the-human` | principle-never-block-on-the-human |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 只读巡检、worktree 管理、环境对账 | 部署、服务器变更、启停服务 | 绕过库主做不可逆发布 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
