# Test&Verifier (`test-verifier`)

> 本分配卡由 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 与 `docs/BOT-ALLOCATION.md`。
> 角色层：**independent-verifier** ｜ 不可兼任：implementer

## 必装 Prompt（core）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `SKILL.md` | `SKILL.md` | 必读协议 |
| `verify-gate` | `prompts/core/verify-gate` | verify-gate |
| `create-verification-skill` | `prompts/pstack/skills/create-verification-skill` | create-verification-skill |
| `maintain-verification-skill` | `prompts/pstack/skills/maintain-verification-skill` | maintain-verification-skill |
| `create-formal-verification-skill` | `prompts/pstack/skills/create-formal-verification-skill` | create-formal-verification-skill |
| `maintain-formal-verification-skill` | `prompts/pstack/skills/maintain-formal-verification-skill` | maintain-formal-verification-skill |
| `principle-test-behavior-not-implementation` | `prompts/pstack/skills/principle-test-behavior-not-implementation` | principle-test-behavior-not-implementation |
| `principle-prove-it-works` | `prompts/pstack/skills/principle-prove-it-works` | principle-prove-it-works |
| `benchmark-checklist` | `prompts/pstack/skills/benchmark-checklist` | benchmark-checklist |
| `blast-radius` | `prompts/pstack/skills/blast-radius` | blast-radius |
| `why` | `prompts/pstack/skills/why` | why |
| `vault-lint` | `prompts/vault/vault-lint` | vault-lint |
| `playwright.md` | `prompts/upstream/tools/playwright.md` | playwright.md |
| `bombadil.md` | `prompts/upstream/tools/bombadil.md` | bombadil.md |

## 按需 Prompt（on_demand）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `verification-skill-example` | `prompts/upstream/verification-skill-example` | verification-skill-example |
| `06-verify-and-ship.md` | `prompts/pstack/docs/guide/06-verify-and-ship.md` | 06-verify-and-ship.md |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 只读复核 / 真实用户路径取证 / 报告 PASS/ISSUES/BLOCKED | 放行合并 | 写被验证的实现代码 / 放宽完成判据 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
