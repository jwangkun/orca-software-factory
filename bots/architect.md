# Architect (`architect`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**design** ｜ 不可兼任：implementer

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `architect` | `prompts/pstack/skills/architect` | architect |
| `principle-foundational-thinking` | `prompts/pstack/skills/principle-foundational-thinking` | principle-foundational-thinking |
| `principle-redesign-from-first-principles` | `prompts/pstack/skills/principle-redesign-from-first-principles` | principle-redesign-from-first-principles |
| `principle-exhaust-the-design-space` | `prompts/pstack/skills/principle-exhaust-the-design-space` | principle-exhaust-the-design-space |
| `principle-attack-the-premise` | `prompts/pstack/skills/principle-attack-the-premise` | principle-attack-the-premise |
| `principle-boundary-discipline` | `prompts/pstack/skills/principle-boundary-discipline` | principle-boundary-discipline |
| `statechart` | `prompts/pstack/skills/statechart` | statechart |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `principle-model-the-domain` | `prompts/pstack/skills/principle-model-the-domain` | principle-model-the-domain |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 方案评审与边界判断 | 架构级不可逆改动 | 直接接实现任务 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
