# Test&Verifier (`test-verifier`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**independent-verifier** ｜ 不可兼任：implementer

## 必装 Prompt（core，18 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `SKILL.md` | `SKILL.md` | SKILL.md |
| `verify-gate` | `skills/core/verify-gate` | 归属：Test&Verifier / PR 评审。任何时候都不得由写这段代码的人判通过。 |
| `benchmark-checklist` | `skills/pstack/skills/benchmark-checklist` | Vet a perf measurement (limiter, tuning, limits, errors, repeatability, relevanc |
| `blast-radius` | `skills/pstack/skills/blast-radius` | Find what a change could break somewhere else before it ships, beyond the diff,  |
| `create-formal-verification-skill` | `skills/pstack/skills/create-formal-verification-skill` | Generate a project-local skill that formally verifies the code where a bug costs |
| `create-verification-skill` | `skills/pstack/skills/create-verification-skill` | Generate a project-local verification skill that drives your app the way a user  |
| `maintain-formal-verification-skill` | `skills/pstack/skills/maintain-formal-verification-skill` | Bring a project's formal verification back in line with the code after the code  |
| `maintain-verification-skill` | `skills/pstack/skills/maintain-verification-skill` | Periodic pass that keeps a project's verification skill and feature map honest:  |
| `principle-prove-it-works` | `skills/pstack/skills/principle-prove-it-works` | Apply after completing a task, before declaring done. Verify against the real ar |
| `principle-sequence-verifiable-units` | `skills/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `principle-test-behavior-not-implementation` | `skills/pstack/skills/principle-test-behavior-not-implementation` | Apply when you write, change, or keep a test. Assert what the code's users can o |
| `why` | `skills/pstack/skills/why` | Use for 'why does X work this way', 'why we picked Y', design rationale, regress |
| `vault-lint` | `skills/vault/vault-lint` | 知识库体检：先跑 kb_lint.py 拿机器结论，再补脚本不查的三项（矛盾、敏感信息、存量域错放），最后收敛成本周该修的 5 件。 |
| `adversarial-review` | `skills/upstream/noodle/skills/adversarial-review` | - |
| `quality` | `skills/upstream/noodle/skills/quality` | Post-cook quality gate. Reviews completed cook work for correctness, scope disci |
| `testing` | `skills/upstream/noodle/skills/testing` | Test-driven development workflow for Noodle. Use when testing changes, writing |
| `size-routing` | `skills/core/size-routing` | 归属：Chief（判定与路由）、FullStack 工程师（执行与溢出上报）、Test&Verifier（按档位验证）。 |
| `ponytail-review` | `skills/upstream/ponytail/skills/ponytail-review` | Quality review of a change: is the logic right, is it safe, does it hold |

## 按需 Prompt（on_demand，17 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `06-verify-and-ship.md` | `skills/pstack/docs/guide/06-verify-and-ship.md` | 06-verify-and-ship.md |
| `arena` | `skills/pstack/skills/arena` | Spawn N parallel candidates at the same task, pick a base, graft the strongest p |
| `principle-build-the-lever` | `skills/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `reflect` | `skills/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `reflect` | `skills/upstream/brainmaxxing/reflect` | - |
| `review` | `skills/upstream/brainmaxxing/review` | - |
| `verification-skill-example` | `skills/upstream/verification-skill-example` | 参考资产 / 规则 |
| `verify-atlas` | `skills/upstream/verification-skill-example/.cursor/skills/verify-atlas` | Drive the Atlas workspace UI in a running Harbor Labs desktop build via CDP. Use |
| `devflow-test-engineer.md` | `skills/upstream/devflow/agents/devflow-test-engineer.md` | devflow-test-engineer.md |
| `tester.md` | `skills/upstream/devflow/rules/tester.md` | tester.md |
| `global.md` | `skills/upstream/devflow/rules/global.md` | global.md |
| `devflow.defaults.yaml` | `skills/upstream/devflow/assets/devflow.defaults.yaml` | devflow.defaults.yaml |
| `workflow-state-template.json` | `skills/upstream/devflow/assets/workflow-state-template.json` | workflow-state-template.json |
| `sub-developer-prompt.md` | `skills/upstream/devflow/assets/sub-developer-prompt.md` | sub-developer-prompt.md |
| `agent-observability` | `skills/upstream/devflow/skills/agent-observability` | Add or maintain CodeBuddy hook observability for projects that need local metric |
| `playwright` | `skills/upstream/tools/playwright` | 驱动真实浏览器执行用户路径并留下截图、录屏、响应体与日志证据；用于 Orca 的 verify-<app> 独立验证环节，禁止用编译通过或 mock 结果替代。 |
| `bombadil` | `skills/upstream/tools/bombadil` | 对 Web UI / 终端 UI 做属性测试（property-based testing），用大量生成输入验证不变量；与 Playwright 的用户路径取证 |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 只读复核 / 真实用户路径取证 / 报告 PASS/ISSUES/BLOCKED | 放行合并 | 写被验证的实现代码 / 放宽完成判据 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `skills/core/correct-loop/SKILL.md`。
