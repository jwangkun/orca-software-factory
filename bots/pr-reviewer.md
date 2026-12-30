# PR 评审 (`pr-reviewer`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**independent-verifier-2** ｜ 不可兼任：implementer

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `verify-gate` | `prompts/core/verify-gate` | verify-gate |
| `principle-model-the-domain` | `prompts/pstack/skills/principle-model-the-domain` | principle-model-the-domain |
| `principle-boundary-discipline` | `prompts/pstack/skills/principle-boundary-discipline` | principle-boundary-discipline |
| `principle-minimize-reader-load` | `prompts/pstack/skills/principle-minimize-reader-load` | principle-minimize-reader-load |
| `interrogate` | `prompts/pstack/skills/interrogate` | interrogate |
| `in-your-own-words` | `prompts/pstack/skills/in-your-own-words` | in-your-own-words |
| `sharpen` | `prompts/pstack/skills/sharpen` | sharpen |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `principle-attack-the-premise` | `prompts/pstack/skills/principle-attack-the-premise` | principle-attack-the-premise |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 只读评审与风险清单 | 合并主分支 | 实现代码 / 绕过独立验证 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
