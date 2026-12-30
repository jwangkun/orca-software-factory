# Prompt 架构：把提示词当作基础设施

本仓库不只放协议文档，而是把**所有提示词作为可安装、可分配、可审计的基础设施**来组织。任何 Bot 被创建或改造时，先从 `bots/manifest.json` 领取自己的 Prompt 包，再按 `scripts/install-prompts.sh` 落盘；不允许凭记忆手写一份「差不多」的 SOUL。

## 五层 Prompt 栈

| 层 | 目录 | 内容 | 谁持有 | 来源 / 许可 |
|---|---|---|---|---|
| L0 协议层 | `SKILL.md`、`prompts/core/` | Orca 软件工厂主协议、分派卡、验证铁律、决策轨迹、Correct 阶梯、记忆回流、夜班契约 | Chief 与全体 Bot | 本仓库，MIT |
| L1 原则与工作流层 | `prompts/pstack/skills/` | 60 个 Skill = 24 条 `principle-*` + 36 个技能；含 22 套 playbook 入口 `/poteto-mode` | 按角色分配（见 `docs/BOT-ALLOCATION.md`、`prompts/ROUTING.md`、`docs/PROMPT-CANON.md`） | `cursor/plugins/pstack` v0.15.51，MIT，作者 Lauren Tan |
| L2 工具与验证层 | `prompts/upstream/`、`prompts/pstack/docs/` | noodle 调度/执行、brainmaxxing 记忆、poteto/how、verification-skill-example、Playwright / Bombadil 用法、pstack 官方 Guide 10 篇 | Test&Verifier / FullStack / Chief | `poteto/*`、`antithesishq/bombadil`、`microsoft/playwright`，各自原许可见 `prompts/INDEX.md` |
| L3 Vault 方法层 | `prompts/vault/`、`references/obsidian/` | Obsidian 知识库 6 个 Skill、规则、记忆工厂 SOP、模板、14 个 lint/index/bootstrap 脚本、3 篇软件工厂笔记 | curator / content / executor / owner 四类分发角色 | 本机 Obsidian vault，库主自有 |
| L4 Bot 分配层 | `bots/`、`templates/bot-creation-prompt.md` | 9 个开源 Orca Bot 的 Prompt 分配清单 + 建 Bot 时的 SOUL/AGENTS 拼装模板 | 建 Bot 的人或 Chief | 本仓库，MIT |

## 三条铁律

1. **不复制不核对**：上游 Prompt 一律带来源 URL、版本、许可写入 `prompts/INDEX.md`；更新走 `scripts/sync-upstream.sh`，不手改 vendored 副本。
2. **建 Bot 必分配**：创建新 Bot 时，`orca bot create --offer` 的职责描述必须附带 `bots/manifest.json` 中对应角色的 `prompt_ids`，并在创建后由 `scripts/install-prompts.sh` 把 Prompt 包落到该 Bot 目录。没有分配清单的 Bot 视为未完成创建。
3. **独立验证者不得由实现者兼任**：`prove-it-works`、`create-verification-skill`、`maintain-verification-skill` 只分配给 Test&Verifier / PR 评审；FullStack 工程师可以执行验证脚本，但不能判通过。

## 与 poteto 原始组合的差异（为什么要重构）

原始网传七步是四个独立仓库（noodle → pstack → verification skill → brainmaxxing）串起来的链；本机已有一套更完整的 Orca 多 Bot 体系与 Obsidian 记忆工厂。因此本仓库按 Orca 的组合重新编排：

| 原流程部件 | Orca 原生对应 | 本仓库落点 |
|---|---|---|
| noodle scheduler（不写代码的调度者） | Chief + `orca orchestration worker-start/send` + automations | `SKILL.md` Step 0–2、`bots/chief.md`、`prompts/upstream/noodle/`（仅作机制参考与可选运行层，不是必装） |
| 专职 Builder / Reviewer / Recorder | Chief / FullStack 工程师 / Test&Verifier / PR 评审 / Bug 调查 / Architect / PM&Design / 运维管家 | `bots/*.md` 11 份分配卡 |
| pstack 60 Skill + 24 原则 | 同一套 60 Skill 全量 vendored，按角色分配而非全员加载 | `prompts/pstack/skills/`、`docs/BOT-ALLOCATION.md` |
| verification skill「无证不合」 | `verify-<app>` + 特性地图 + 真用户路径证据 + 独立复核 | `templates/verify-app-index.md`、`prompts/pstack/skills/create-verification-skill/`、`docs/ARCHITECTURE.md` §3 |
| brainmaxxing 记忆 | Obsidian 记忆工厂 `signal → proposal → review → canonical` + bootstrap 分发 | `references/obsidian/`、`prompts/upstream/brainmaxxing/`（作方法与对照） |
| 夜班循环 | tender-master Linear 无人值守 + tapd-autodev | `prompts/core/overnight/`、`docs/INTEGRATION-PLAN.md` |

## 安装到本机

```bash
# 1. 查看分配矩阵
cat docs/BOT-ALLOCATION.md

# 2. 把 Prompt 包安装到现有 Bot / Claude Code skills
./scripts/install-prompts.sh --check          # 只打印将要写什么
./scripts/install-prompts.sh                  # 实际写入 ~/.orca/bots/<bot>/prompts/ 与 ~/.claude/skills/

# 3. 校验仓库完整性（所有 manifest 引用、SKILL.md 数量、链接）
./scripts/verify-repo.sh
```

## 隐私边界

`references/obsidian/` 只收**结构、规则、方法、脚本与软件工厂三篇笔记**，不收个人画像（`00_底座/画像/`）、个人上下文（`00_底座/上下文/`）、事实卡（含账号与职业信息）和原始 `bootstrap-*.md` 成品。发布到公开仓库前，`scripts/verify-repo.sh` 会扫描明显的密钥与个人敏感 token 形态。
