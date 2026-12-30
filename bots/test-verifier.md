# Test&Verifier (`test-verifier`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**independent-verifier** ｜ 不可兼任：implementer

## 必装 Prompt（core，17 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `SKILL.md` | `SKILL.md` | SKILL.md |
| `verify-gate` | `prompts/core/verify-gate` | 验证铁律（Verify Gate） |
| `benchmark-checklist` | `prompts/pstack/skills/benchmark-checklist` | Vet a perf measurement (limiter, tuning, limits, errors, repeatability, relevanc |
| `blast-radius` | `prompts/pstack/skills/blast-radius` | Find what a change could break somewhere else before it ships, beyond the diff,  |
| `create-formal-verification-skill` | `prompts/pstack/skills/create-formal-verification-skill` | Generate a project-local skill that formally verifies the code where a bug costs |
| `create-verification-skill` | `prompts/pstack/skills/create-verification-skill` | Generate a project-local verification skill that drives your app the way a user  |
| `maintain-formal-verification-skill` | `prompts/pstack/skills/maintain-formal-verification-skill` | Bring a project's formal verification back in line with the code after the code  |
| `maintain-verification-skill` | `prompts/pstack/skills/maintain-verification-skill` | Periodic pass that keeps a project's verification skill and feature map honest:  |
| `principle-prove-it-works` | `prompts/pstack/skills/principle-prove-it-works` | Apply after completing a task, before declaring done. Verify against the real ar |
| `principle-sequence-verifiable-units` | `prompts/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `principle-test-behavior-not-implementation` | `prompts/pstack/skills/principle-test-behavior-not-implementation` | Apply when you write, change, or keep a test. Assert what the code's users can o |
| `why` | `prompts/pstack/skills/why` | Use for 'why does X work this way', 'why we picked Y', design rationale, regress |
| `vault-lint` | `prompts/vault/vault-lint` | 知识库体检：先跑 kb_lint.py 拿机器结论，再补脚本不查的三项（矛盾、敏感信息、存量域错放），最后收敛成本周该修的 5 件。 |
| `adversarial-review` | `prompts/upstream/noodle/skills/adversarial-review` | - |
| `quality` | `prompts/upstream/noodle/skills/quality` | Post-cook quality gate. Reviews completed cook work for correctness, scope disci |
| `testing` | `prompts/upstream/noodle/skills/testing` | Test-driven development workflow for Noodle. Use when testing changes, writing |
| `size-routing` | `prompts/core/size-routing` | Phase 0 · 复杂度分流（Size Routing） |

## 按需 Prompt（on_demand，15 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `06-verify-and-ship.md` | `prompts/pstack/docs/guide/06-verify-and-ship.md` | 06-verify-and-ship.md |
| `arena` | `prompts/pstack/skills/arena` | Spawn N parallel candidates at the same task, pick a base, graft the strongest p |
| `principle-build-the-lever` | `prompts/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `reflect` | `prompts/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `reflect` | `prompts/upstream/brainmaxxing/reflect` | - |
| `review` | `prompts/upstream/brainmaxxing/review` | - |
| `verification-skill-example` | `prompts/upstream/verification-skill-example` | 参考资产 / 规则 |
| `verify-atlas` | `prompts/upstream/verification-skill-example/.cursor/skills/verify-atlas` | Drive the Atlas workspace UI in a running Harbor Labs desktop build via CDP. Use |
| `devflow-test-engineer.md` | `prompts/upstream/devflow/agents/devflow-test-engineer.md` | devflow-test-engineer.md |
| `tester.md` | `prompts/upstream/devflow/rules/tester.md` | tester.md |
| `global.md` | `prompts/upstream/devflow/rules/global.md` | global.md |
| `devflow.defaults.yaml` | `prompts/upstream/devflow/assets/devflow.defaults.yaml` | devflow.defaults.yaml |
| `workflow-state-template.json` | `prompts/upstream/devflow/assets/workflow-state-template.json` | workflow-state-template.json |
| `sub-developer-prompt.md` | `prompts/upstream/devflow/assets/sub-developer-prompt.md` | sub-developer-prompt.md |
| `agent-observability` | `prompts/upstream/devflow/skills/agent-observability` | Add or maintain CodeBuddy hook observability for projects that need local metric |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 只读复核 / 真实用户路径取证 / 报告 PASS/ISSUES/BLOCKED | 放行合并 | 写被验证的实现代码 / 放宽完成判据 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `prompts/core/correct-loop/PROMPT.md`。
