# Chief (`chief`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**coordinator** ｜ 不可兼任：implementer, independent-verifier

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `SKILL.md` | `SKILL.md` | 必读协议 |
| `orca-factory` | `prompts/core/orca-factory` | orca-factory |
| `memory-loop` | `prompts/core/memory-loop` | memory-loop |
| `overnight` | `prompts/core/overnight` | overnight |
| `poteto-mode` | `prompts/pstack/skills/poteto-mode` | poteto-mode |
| `principle-separate-before-serializing-shared-state` | `prompts/pstack/skills/principle-separate-before-serializing-shared-state` | principle-separate-before-serializing-shared-state |
| `principle-never-block-on-the-human` | `prompts/pstack/skills/principle-never-block-on-the-human` | principle-never-block-on-the-human |
| `principle-outcome-oriented-execution` | `prompts/pstack/skills/principle-outcome-oriented-execution` | principle-outcome-oriented-execution |
| `show-me-your-work` | `prompts/pstack/skills/show-me-your-work` | show-me-your-work |
| `orca-software-factory` | `prompts/vault/orca-software-factory` | orca-software-factory |
| `inbox-triage` | `prompts/vault/inbox-triage` | inbox-triage |
| `reflect` | `prompts/upstream/brainmaxxing/reflect` | reflect |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `swarm` | `prompts/pstack/skills/swarm` | swarm |
| `principle-encode-lessons-in-structure` | `prompts/pstack/skills/principle-encode-lessons-in-structure` | principle-encode-lessons-in-structure |
| `schedule` | `prompts/upstream/noodle/schedule` | schedule |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 只读检查 / 分派与串行合并 / 写 signals | 合并主分支 / 改 rule/画像/canonical / 改自动化 prompt | 亲自实现 / 判独立验证 / git push / 对外发布 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
