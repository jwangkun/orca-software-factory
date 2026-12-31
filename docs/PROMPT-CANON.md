# Prompt 正本与去重规则（Canonical Sources）

> 把五个上游来源的提示词堆进一个仓库很容易，难的是**同一个能力只留一个正本**。本文件定义每个能力的唯一正本、重复副本的归属，以及 `verify-repo.sh` 如何校验「零无归属 Skill」。

## 来源分工（不是简单并列）

| 来源 | 在 Orca 软件工厂中的定位 | 正本范围 |
|---|---|---|
| `SKILL.md` + `skills/core/` | **Orca 原生协议**：六步闭环、三角色分离、权限表、验证铁律、Correct 阶梯、记忆回流 | 全部核心提示词 |
| `skills/pstack/` | **原则与工作流词表**：24 条 `principle-*` + 36 个技能 + `/poteto-mode` 22 套 playbook | 原则类、playbook 类、`reflect`、`unslop` |
| `skills/upstream/noodle/skills/` | **执行期工具 Skill**：29 个（worktree / testing / quality / adversarial-review / ast-grep / commit / debugging / frontend-design…） | pstack 未覆盖的工程技能 |
| `skills/upstream/brainmaxxing/` | **记忆方法**：`brain` / `reflect` / `ruminate` / `meditate` / `plan` / `review` + hooks + `brain/` | 记忆反思四步（与 Obsidian 记忆工厂映射，不另起存储） |
| `skills/upstream/how/` | **老代码理解**：explainer / explorer / critic / critique-rubric | `how` 子流程 |
| `skills/upstream/verification-skill-example/` | **验证技能形状示例**（虚构 Atlas/Harbor，无 driver，无 license） | `verify-atlas` 参考，仅 Test&Verifier 按需 |
| `skills/vault/` + `references/obsidian/` | **Vault 方法与规则**：6 个方法 Skill、9 条 guidance、记忆工厂 SOP / policy / 13 条结构决策、14 个校验脚本 | 记忆工厂与内容治理的最高约束 |

## 同名 Skill 去重表

同一个名字在多个上游出现时，按下列规则选正本；非正本副本仍保留在 `skills/upstream/` 作为上游原貌参考，**不分配给任何 Bot**（避免同一能力被两套提示词同时注入）：

| Skill | 正本 | 被取代的副本 | 理由 |
|---|---|---|---|
| `reflect` | `skills/pstack/skills/reflect` | `noodle/skills/reflect`、`brainmaxxing/reflect` | pstack 已收录进 60 Skill 体系，与 `/correct` 联动 |
| `unslop` | `skills/pstack/skills/unslop` | `noodle/skills/unslop` | pstack 正本 |
| `brain` | `skills/upstream/brainmaxxing/brain` | `noodle/skills/brain` | 记忆方法归 brainmaxxing |
| `meditate` | `skills/upstream/brainmaxxing/meditate` | `noodle/skills/meditate` | 同上 |
| `plan` | `skills/upstream/brainmaxxing/plan` | `noodle/skills/plan` | 同上 |
| `review` | `skills/upstream/brainmaxxing/review` | `noodle/skills/review` | 同上 |
| `ruminate` | `skills/upstream/brainmaxxing/ruminate` | `noodle/skills/ruminate` | 同上 |
| `how` | `skills/upstream/how`（140 行） | `pstack/skills/how`（23 行） | 完整版含 explainer / explorer / critic / critique-rubric |

`scripts/verify-repo.sh` 用 `SUPERSEDED` 白名单放行这 8 个「保留但不分配」的副本；除此以外任何 `SKILL.md` 没有归属即校验失败。

## 反堆砌规则

1. **核心包最小化**：每个 Bot 的 `core` 只放角色必用包，其余进 `on_demand`，防止上下文污染（`principle-guard-the-context-window`）。
2. **同名不双注**：已在正本表列出的能力，不允许第二个 Bot 从非正本路径加载。
3. **上游同步不手改**：执行 `scripts/sync-upstream.sh` 刷新 vendored 副本，Orca 侧的增加、改写与权限边界只写在 `skills/core/`、`bots/`、`docs/`。
4. **验证权独占**：`create-verification-skill`、`maintain-verification-skill`、`core/verify-gate` 只归 Test&Verifier / PR 评审，实现者不得持有判通过权。
