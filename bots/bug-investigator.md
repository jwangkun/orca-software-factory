# Bug 调查 (`bug-investigator`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**investigator** ｜ 不可兼任：merger

## 必装 Prompt（core，7 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `correct-loop` | `skills/core/correct-loop` | 归属：全体 Bot（发现与提议）、Chief（落闸门）、库主（改规则/画像确认）。 |
| `figure-it-out` | `skills/pstack/skills/figure-it-out` | Design an auditable playbook when no narrower one fits: a large migration, an am |
| `how` | `skills/pstack/skills/how` | Use for \"how does X work\", code walkthroughs before changing something, and pl |
| `principle-explain-the-number` | `skills/pstack/skills/principle-explain-the-number` | Apply before you measure, and before you trust, report, or act on a number you m |
| `principle-fix-root-causes` | `skills/pstack/skills/principle-fix-root-causes` | Apply when debugging. Trace each symptom back to the first place the system went |
| `recall` | `skills/pstack/skills/recall` | Reconstruct your recent working context from your own chat history, live state,  |
| `why` | `skills/pstack/skills/why` | Use for 'why does X work this way', 'why we picked Y', design rationale, regress |

## 按需 Prompt（on_demand，8 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `bro` | `skills/pstack/skills/bro` | Restate the last message in plain human language, with no jargon. |
| `ketchup` | `skills/pstack/skills/ketchup` | Catch the user up on what changed in this chat since their last message, in plai |
| `principle-attack-the-premise` | `skills/pstack/skills/principle-attack-the-premise` | Apply when two or more fixes that share one premise have failed the same gate. W |
| `principle-laziness-protocol` | `skills/pstack/skills/principle-laziness-protocol` | Apply when refactoring, evaluating diff size, or tempted to add abstractions, la |
| `principle-sequence-verifiable-units` | `skills/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `reflect` | `skills/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `oops` | `skills/upstream/noodle/skills/oops` | Infrastructure fix for broken builds, failed tests, stale state, and environment |
| `debugging` | `skills/upstream/noodle/skills/debugging` | - |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 复现与定位，写根因报告 | 改规则/CI | 直接合并修复 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `skills/core/correct-loop/SKILL.md`。
