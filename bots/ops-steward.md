# 运维管家 (`ops-steward`)

> 由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest、`docs/BOT-ALLOCATION.md` 与 `prompts/ROUTING.md`。
> 角色层：**ops** ｜ 不可兼任：implementer

## 必装 Prompt（core，6 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `overnight` | `prompts/core/overnight` | Overnight / 无人值守契约 |
| `automate-me` | `prompts/pstack/skills/automate-me` | Use for \"automate me\", \"create/update/refresh my -mode skill\", \"turn/captur |
| `blast-radius` | `prompts/pstack/skills/blast-radius` | Find what a change could break somewhere else before it ships, beyond the diff,  |
| `principle-guard-the-context-window` | `prompts/pstack/skills/principle-guard-the-context-window` | Apply when context is filling up: large outputs, long files, repeated reads, fan |
| `principle-make-operations-idempotent` | `prompts/pstack/skills/principle-make-operations-idempotent` | Apply when designing commands, lifecycle steps, or processing loops that run ami |
| `show-me-your-work` | `prompts/pstack/skills/show-me-your-work` | Keep a reviewable decision trail for long-running or unattended work: a TSV log  |

## 按需 Prompt（on_demand，8 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `ketchup` | `prompts/pstack/skills/ketchup` | Catch the user up on what changed in this chat since their last message, in plai |
| `make-bot-ui` | `prompts/pstack/skills/make-bot-ui` | - |
| `poteto-help` | `prompts/pstack/skills/poteto-help` | Guides users through pstack setup, /poteto-mode, and picking the skill, playbook |
| `principle-build-the-lever` | `prompts/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `principle-never-block-on-the-human` | `prompts/pstack/skills/principle-never-block-on-the-human` | Apply when tempted to ask 'should I do X?' on reversible work. |
| `principle-sequence-verifiable-units` | `prompts/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `reflect` | `prompts/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `setup-pstack` | `prompts/pstack/skills/setup-pstack` | Configure which models pstack uses per role and at what reasoning budget. Detect |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 只读巡检、worktree 管理、环境对账 | 部署、服务器变更、启停服务 | 绕过库主做不可逆发布 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
