# PR 评审 (`pr-reviewer`)

> 由 `scripts/generate-routing.py` 从 `bots/manifest.json` 生成，勿手改；改分配先改 manifest 再重跑生成器。
> 角色层：**independent-verifier-2** ｜ 不可兼任：implementer

## 必装 Prompt（core，7 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `verify-gate` | `skills/core/verify-gate` | 归属：Test&Verifier / PR 评审。任何时候都不得由写这段代码的人判通过。 |
| `in-your-own-words` | `skills/pstack/skills/in-your-own-words` | Restate in your own words what you think the user's goals are and what problem t |
| `interrogate` | `skills/pstack/skills/interrogate` | Use for \"interrogate\", \"adversarial review\", \"multi-model review\", \"chall |
| `principle-boundary-discipline` | `skills/pstack/skills/principle-boundary-discipline` | Apply when wiring validation, error handling, or framework adapters. Concentrate |
| `principle-minimize-reader-load` | `skills/pstack/skills/principle-minimize-reader-load` | Apply when reviewing or shaping code that's hard to trace. Count layers between  |
| `principle-model-the-domain` | `skills/pstack/skills/principle-model-the-domain` | Apply when writing stateful logic, or when code branches a lot or repeats a shap |
| `sharpen` | `skills/pstack/skills/sharpen` | Make a task deeper, not bigger, then rewrite the prompt. Use for /sharpen. |

## 按需 Prompt（on_demand，13 项）

| Prompt | 路径 | 何时用 |
| --- | --- | --- |
| `principle-attack-the-premise` | `skills/pstack/skills/principle-attack-the-premise` | Apply when two or more fixes that share one premise have failed the same gate. W |
| `principle-build-the-lever` | `skills/pstack/skills/principle-build-the-lever` | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses,  |
| `principle-laziness-protocol` | `skills/pstack/skills/principle-laziness-protocol` | Apply when refactoring, evaluating diff size, or tempted to add abstractions, la |
| `principle-sequence-verifiable-units` | `skills/pstack/skills/principle-sequence-verifiable-units` | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how  |
| `reflect` | `skills/pstack/skills/reflect` | Mine the active transcript for durable learnings and route each to a concrete ed |
| `devflow-code-reviewer.md` | `skills/upstream/devflow/agents/devflow-code-reviewer.md` | devflow-code-reviewer.md |
| `code-review.md` | `skills/upstream/devflow/rules/code-review.md` | code-review.md |
| `global.md` | `skills/upstream/devflow/rules/global.md` | global.md |
| `devflow.defaults.yaml` | `skills/upstream/devflow/assets/devflow.defaults.yaml` | devflow.defaults.yaml |
| `workflow-state-template.json` | `skills/upstream/devflow/assets/workflow-state-template.json` | workflow-state-template.json |
| `sub-developer-prompt.md` | `skills/upstream/devflow/assets/sub-developer-prompt.md` | sub-developer-prompt.md |
| `ponytail-review` | `skills/upstream/ponytail/skills/ponytail-review` | Quality review of a change: is the logic right, is it safe, does it hold |
| `playwright` | `skills/upstream/tools/playwright` | 驱动真实浏览器执行用户路径并留下截图、录屏、响应体与日志证据；用于 Orca 的 verify-<app> 独立验证环节，禁止用编译通过或 mock 结果替代。 |

## 权限边界

| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| 只读评审与风险清单 | 合并主分支 | 实现代码 / 绕过独立验证 |

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。绿 CI 不自动授权合并；同一类纠正第二次出现走 `skills/core/correct-loop/SKILL.md`。
