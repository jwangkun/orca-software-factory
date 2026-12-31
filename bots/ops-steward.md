# 运维管家 (`ops-steward`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**ops** ｜ 不可兼任：implementer

## 必装 Prompt（core，7 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `overnight` | `skills/core/overnight` | 归属：Chief、运维管家。先过四道信任门槛，才允许开循环。 |
| `automate-me` | `skills/pstack/skills/automate-me` | Use for \"automate me\", \"create/update/refresh my -mode skill\", \"turn/captur |
| `blast-radius` | `skills/pstack/skills/blast-radius` | Find what a change could break somewhere else before it ships, beyond the diff,  |
| `principle-guard-the-context-window` | `skills/pstack/skills/principle-guard-the-context-window` | Apply when context is filling up: large outputs, long files, repeated reads, fan |
| `principle-make-operations-idempotent` | `skills/pstack/skills/principle-make-operations-idempotent` | Apply when designing commands, lifecycle steps, or processing loops that run ami |
| `show-me-your-work` | `skills/pstack/skills/show-me-your-work` | Keep a reviewable decision trail for long-running or unattended work: a TSV log  |
| `autonomy-loop` | `skills/core/autonomy-loop` | 基于 Kylin 无人值守流水线（`skills/upstream/kylin-autodev/`）与 `core/overnight/` 整合。归属：Chie |

## 按需 Prompt（on_demand，15 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `ketchup` | `skills/pstack/skills/ketchup` | Catch the user up on what changed in this chat since their last message, in plai |
| `make-bot-ui` | `skills/pstack/skills/make-bot-ui` | - |
| `poteto-help` | `skills/pstack/skills/poteto-help` | Guides users through pstack setup, /poteto-mode, and picking the skill, playbook |
| `principle-build-the-lever` | `skills/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `principle-never-block-on-the-human` | `skills/pstack/skills/principle-never-block-on-the-human` | Apply when tempted to ask 'should I do X?' on reversible work. |
| `principle-sequence-verifiable-units` | `skills/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `reflect` | `skills/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `setup-pstack` | `skills/pstack/skills/setup-pstack` | Configure which models pstack uses per role and at what reasoning budget. Detect |
| `README.md` | `adapters/README.md` | README.md |
| `capabilities.json` | `adapters/notify/capabilities.json` | capabilities.json |
| `README.md` | `skills/upstream/kylin-autodev/README.md` | README.md |
| `tapd-autodev` | `skills/upstream/kylin-autodev/source/automation/tapd-autodev` | 从 TAPD 自动领取并实现分配给当前用户的需求/Bug 的完整开发闭环，由服务器 cron 每小时触发 Agent 执行。仓库目录 /home/ai/kyli |
| `10-部署与漂移对账.md` | `skills/upstream/kylin-autodev/docs/10-部署与漂移对账.md` | 10-部署与漂移对账.md |
| `08-通知协议.md` | `skills/upstream/kylin-autodev/docs/08-通知协议.md` | 08-通知协议.md |
| `ponytail-audit` | `skills/upstream/ponytail/skills/ponytail-audit` | Quality audit of a whole repo: bugs, security holes, what breaks under real |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 只读巡检、worktree 管理、环境对账 | 部署、服务器变更、启停服务 | 绕过库主做不可逆发布 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `skills/core/correct-loop/SKILL.md`。
