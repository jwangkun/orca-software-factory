# Bot 分配表：建 Bot 时怎么发提示词

本表基于本机 `orca bot list` 的真实 11 个 Bot（`2026-12-30`）。每个 Bot 的 Prompt 包在 [`bots/`](../bots/)，机器可读版本在 [`bots/manifest.json`](../bots/manifest.json)。

## 分配原则

- **最小必要**：主 Agent 只加载本角色的核心 Skill + 3–6 个高频原则，不一次灌 60 个（防上下文污染，对应 `principle-guard-the-context-window`）。
- **职责绑定**：每个 `prompt_id` 必须有明确用途；`principle-*` 绑定在「何时触发」上，不堆叠。
- **验证者与实现者分离**：`create-verification-skill` / `maintain-verification-skill` / `prove-it-works` 只给独立验证角色。
- **记忆写入走提议**：只有 Chief（curator）可将 `signal → proposal` 写出，任何 Bot 不得直改 canonical。

## 11 个 Bot × Prompt 包

| Bot（真实名称） | 角色层 | 核心分配（相对 `prompts/`） | 不允许兼任 |
|---|---|---|---|
| **Chief** | 协调者 / 串行合并 / curator | `pstack/skills/poteto-mode`、`pstack/skills/principle-separate-before-serializing-shared-state`、`pstack/skills/principle-never-block-on-the-human`、`pstack/skills/principle-outcome-oriented-execution`、`pstack/skills/show-me-your-work`、`vault/orca-software-factory`、`vault/inbox-triage`、`upstream/brainmaxxing/reflect`、`core/orca-factory` | 不接实现、不判独立验证 |
| **FullStack 工程师** | 实现者（独立 worktree） | `pstack/skills/principle-prove-it-works`、`pstack/skills/principle-fix-root-causes`、`pstack/skills/principle-type-system-discipline`、`pstack/skills/principle-make-operations-idempotent`、`pstack/skills/principle-subtract-before-you-add`、`pstack/skills/tdd`、`pstack/skills/how`、`pstack/skills/correct`、`pstack/skills/typescript-best-practices`、`pstack/skills/no-comments`、`upstream/noodle/execute`、`upstream/how`、`core/orca-factory` | 不判自己写的代码通过 |
| **Test&Verifier** | 独立验证者（无降级） | `pstack/skills/create-verification-skill`、`pstack/skills/maintain-verification-skill`、`pstack/skills/create-formal-verification-skill`、`pstack/skills/maintain-formal-verification-skill`、`pstack/skills/principle-test-behavior-not-implementation`、`pstack/skills/principle-prove-it-works`、`pstack/skills/benchmark-checklist`、`pstack/skills/blast-radius`、`pstack/skills/why`、`vault/vault-lint`、`core/verify-gate` | 不写被验证的代码 |
| **PR 评审** | 独立复核（第二验证者） | `pstack/skills/principle-model-the-domain`、`pstack/skills/principle-boundary-discipline`、`pstack/skills/principle-minimize-reader-load`、`pstack/skills/interrogate`、`pstack/skills/in-your-own-words`、`pstack/skills/sharpen`、`core/verify-gate` | 不做实现 |
| **Bug 调查** | 复现与定位 | `pstack/skills/figure-it-out`、`pstack/skills/how`、`pstack/skills/why`、`pstack/skills/principle-fix-root-causes`、`pstack/skills/recall`、`pstack/skills/principle-explain-the-number`、`core/correct-loop` | 不直接合并修复 |
| **Architect** | 方案与边界判断 | `pstack/skills/architect`、`pstack/skills/principle-foundational-thinking`、`pstack/skills/principle-redesign-from-first-principles`、`pstack/skills/principle-exhaust-the-design-space`、`pstack/skills/principle-attack-the-premise`、`pstack/skills/principle-boundary-discipline`、`pstack/skills/statechart` | 不接实现 |
| **PM&Design** | 需求 → spec / PRD / UX | `pstack/skills/principle-experience-first`、`pstack/skills/principle-model-the-domain`、`pstack/skills/reframe`、`pstack/skills/teach`、`pstack/skills/no-prose`、`pstack/skills/technical-writing`、`vault/design-buddy` | 不定技术合并 |
| **运维管家** | 部署校验 / 服务器 / worktree | `pstack/skills/principle-make-operations-idempotent`、`pstack/skills/principle-guard-the-context-window`、`pstack/skills/automate-me`、`pstack/skills/blast-radius`、`pstack/skills/show-me-your-work`、`core/overnight` | 不绕过库主做不可逆发布 |
| **内容创作官** | 内容运营闭环 | `pstack/skills/principle-subtract-before-you-add`、`pstack/skills/principle-minimize-reader-load`、`pstack/skills/technical-writing`、`pstack/skills/unslop`、`pstack/skills/no-prose`、`vault/creator-buddy`、`references/obsidian/模板` | 对外发布需库主确认 |
| **AI 商机情报** | 每日情报日报 | `pstack/skills/principle-explain-the-number`、`pstack/skills/principle-experience-first`、`pstack/skills/in-your-own-words`、`pstack/skills/unslop` | 不外发未经确认的链接 |
| **Suport Team** | Slack 分发与初筛 | `pstack/skills/principle-never-block-on-the-human`、`pstack/skills/principle-minimize-reader-load`、`vault/inbox-triage`、`vault/read-buddy` | 不直接改 canonical |

上表列出各角色**核心必装包**；全部 60 个 pstack Skill 连同 vault 方法 Skill、poteto 上游 Skill 与 Orca 核心包共 **81 项**，已逐一分配到对应 Bot 的 `core` 或 `on_demand`，并由 `scripts/install-prompts.sh` 实际安装到 `~/.orca/bots/<dir>/prompts/`。逐项归属、加载方式与用途见 [`prompts/ROUTING.md`](../prompts/ROUTING.md)；`scripts/verify-repo.sh` 强制校验「零无归属 Skill」。按需包不默认注入主上下文，命中触发条件时由该 Bot 自行加载，避免上下文污染。

## 新建 Bot 时的标准流程（必做）

1. **确定角色**：在 `docs/ARCHITECTURE.md` §4 角色矩阵中定位，明确「协调者 / 实现者 / 独立验证者 / 其他」及不可兼任项。
2. **挑 Prompt 包**：照抄上表对应行的 `prompt_ids`；若为新角色，先写 `bots/<new-bot>.md` 与 `bots/manifest.json` 条目，再走下一步。
3. **生成创建命令**：用 `templates/bot-creation-prompt.md` 填 `--purpose / --watches / --does / --reports`，并在 `--purpose` 末尾附 `prompt-pack: <bot-id>`。
4. **向库主提议，不自行创建**：

```bash
orca bot create --offer \
  --name '<Bot 名>' \
  --purpose '<职责一句话> ｜ prompt-pack: <bot-id>' \
  --watches '<输入信号>' \
  --does '<动作边界>' \
  --reports '<产出与证据>'
```

5. **库主点「Create bot」后安装 Prompt**：

```bash
./scripts/install-prompts.sh --bot <bot-id> --check
./scripts/install-prompts.sh --bot <bot-id>
```

6. **验收**：`orca bot list` 能看到新 Bot；`~/.orca/bots/<dir>/prompts/INDEX.md` 列出已分配 Prompt；独立验证者与实现者不是同一个 Bot；`scripts/verify-repo.sh` 0 错误。

## 分配的最小可运行集（没有完整 11 个 Bot 时）

只要三个分离角色即可开工：**协调者（Chief 或发起人）+ 实现者（FullStack 或一次性 worker）+ 独立验证者（Test&Verifier 或只读验证 worker）**。独立验证者无降级。对应最小 Prompt 包：`core/orca-factory`、`pstack/skills/poteto-mode`、`pstack/skills/create-verification-skill`、`pstack/skills/principle-prove-it-works`、`core/verify-gate`。
