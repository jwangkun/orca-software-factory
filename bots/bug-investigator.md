# Bug 调查 (`bug-investigator`)

> 由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest、`docs/BOT-ALLOCATION.md` 与 `prompts/ROUTING.md`。
> 角色层：**investigator** ｜ 不可兼任：merger

## 必装 Prompt（core，7 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `correct-loop` | `prompts/core/correct-loop` | Correct 阶梯：把重复纠正固化成结构 |
| `figure-it-out` | `prompts/pstack/skills/figure-it-out` | Design an auditable playbook when no narrower one fits: a large migration, an am |
| `how` | `prompts/pstack/skills/how` | Use for \"how does X work\", code walkthroughs before changing something, and pl |
| `principle-explain-the-number` | `prompts/pstack/skills/principle-explain-the-number` | Apply before you measure, and before you trust, report, or act on a number you m |
| `principle-fix-root-causes` | `prompts/pstack/skills/principle-fix-root-causes` | Apply when debugging. Trace each symptom back to the first place the system went |
| `recall` | `prompts/pstack/skills/recall` | Reconstruct your recent working context from your own chat history, live state,  |
| `why` | `prompts/pstack/skills/why` | Use for 'why does X work this way', 'why we picked Y', design rationale, regress |

## 按需 Prompt（on_demand，8 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `bro` | `prompts/pstack/skills/bro` | Restate the last message in plain human language, with no jargon. |
| `ketchup` | `prompts/pstack/skills/ketchup` | Catch the user up on what changed in this chat since their last message, in plai |
| `principle-attack-the-premise` | `prompts/pstack/skills/principle-attack-the-premise` | Apply when two or more fixes that share one premise have failed the same gate. W |
| `principle-laziness-protocol` | `prompts/pstack/skills/principle-laziness-protocol` | Apply when refactoring, evaluating diff size, or tempted to add abstractions, la |
| `principle-sequence-verifiable-units` | `prompts/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `reflect` | `prompts/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `oops` | `prompts/upstream/noodle/skills/oops` | Infrastructure fix for broken builds, failed tests, stale state, and environment |
| `debugging` | `prompts/upstream/noodle/skills/debugging` | - |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 复现与定位，写根因报告 | 改规则/CI | 直接合并修复 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
