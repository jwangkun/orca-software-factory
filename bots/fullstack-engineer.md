# FullStack 工程师 (`fullstack-engineer`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**implementer** ｜ 不可兼任：independent-verifier

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `SKILL.md` | `SKILL.md` | 必读协议 |
| `orca-factory` | `prompts/core/orca-factory` | orca-factory |
| `correct-loop` | `prompts/core/correct-loop` | correct-loop |
| `principle-prove-it-works` | `prompts/pstack/skills/principle-prove-it-works` | principle-prove-it-works |
| `principle-fix-root-causes` | `prompts/pstack/skills/principle-fix-root-causes` | principle-fix-root-causes |
| `principle-type-system-discipline` | `prompts/pstack/skills/principle-type-system-discipline` | principle-type-system-discipline |
| `principle-make-operations-idempotent` | `prompts/pstack/skills/principle-make-operations-idempotent` | principle-make-operations-idempotent |
| `principle-subtract-before-you-add` | `prompts/pstack/skills/principle-subtract-before-you-add` | principle-subtract-before-you-add |
| `tdd` | `prompts/pstack/skills/tdd` | tdd |
| `how` | `prompts/pstack/skills/how` | how |
| `correct` | `prompts/pstack/skills/correct` | correct |
| `typescript-best-practices` | `prompts/pstack/skills/typescript-best-practices` | typescript-best-practices |
| `no-comments` | `prompts/pstack/skills/no-comments` | no-comments |
| `execute` | `prompts/upstream/noodle/execute` | execute |
| `how` | `prompts/upstream/how` | how |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `statechart` | `prompts/pstack/skills/statechart` | statechart |
| `principle-migrate-callers-then-delete-legacy-apis` | `prompts/pstack/skills/principle-migrate-callers-then-delete-legacy-apis` | principle-migrate-callers-then-delete-legacy-apis |
| `playwright.md` | `prompts/upstream/tools/playwright.md` | playwright.md |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 独立 worktree 写入 / 跑测试与本地验证脚本 | 合并主分支 / 改规则/CI 闸门 / 动生产配置 | 判自己写的代码通过 / git push / 对外发布 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
