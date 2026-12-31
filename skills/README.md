# Skill 库（按 Bot 分配）

本目录是仓库的 **Skill 正本库**，共 122 个 `SKILL.md` 标准技能包（另加根目录主协议 `SKILL.md`）。所有目录均符合 Agent Skills 约定（`SKILL.md` + YAML `name` / `description` frontmatter），可被 Claude Code、Cursor、Orca Bot 直接加载。

## 目录

| 分区 | 内容 |
|---|---|
| `core/` | 6 个 Orca 原生控制包（复杂度分流、验证铁律、Correct 阶梯、记忆回流、夜班契约、无人值守循环）；主协议在根目录 `SKILL.md` |
| `pstack/skills/` | **60 个基础 Skill**：24 条工程原则 + 36 个可执行技能；附 2 个 subagent、10 篇 Guide、MIT LICENSE |
| `upstream/noodle/skills/` | 29 个执行期 Skill（调度、执行、验收与工程辅助） |
| `upstream/devflow/` | 多智能体规则包：7 角色、12 命令、9 规则、5 技能、状态机与检查单 |
| `upstream/kylin-autodev/` | 无人值守自动研发参考：8 阶段规程、12 篇专题、脱敏脚本 |
| `upstream/brainmaxxing/`、`upstream/how/`、`upstream/verification-skill-example/` | 记忆方法、老代码解释、验证技能形状示例 |
| `upstream/ponytail/skills/` | **7 个技能**：最懒资深开发规则集（lite/full/ultra）、任务转 PR、循环评审、仓库审计、债务台账、收益展示、帮助（MIT） |
| `upstream/tools/` | 2 个可选验证工具卡：Playwright（真用户路径驱动与录屏取证）、Bombadil（UI 属性测试） |
| `vault/` | 知识库方法 Skill |

## 怎么分配

`bots/manifest.json` 是**唯一分配清单**：每个 Bot 有 `core`（默认加载）和 `on_demand`（已安装、命中触发时用）两栏。分配结果：

- 145 项资产中 **137 项已分配**（另 8 项为正本去重后的上游参考副本），每个 Bot 都有自己独有的 Skill 与共享 Skill，Chief 也一样。
- 137 项分配关系中 **92 项独有**（仅归属一个 Bot）、**53 项共享**（多角色共同遵循，如验证铁律、复杂度分流）。
- 独立验证权（`create-verification-skill`、`maintain-verification-skill`、`core/verify-gate`）只给 Test&Verifier / PR 评审，实现者不得持有。

| Bot | 总数 | core | 独有 | 核心职责独占示例 |
|---|---:|---:|---:|---|
| Chief | 49 | 18 | 21 | `poteto-mode`、记忆回流、审批策略、无人值守调度 |
| FullStack 工程师 | 55 | 19 | 27 | `tdd`、`correct`、`ponytail`、`devflow-developer` |
| Test&Verifier | 35 | 18 | 16 | `create-verification-skill`、`ponytail-review`、`adversarial-review` |
| Architect | 25 | 9 | 8 | `tech-design`、`brainstorming`、架构与设计原则 |
| PR 评审 | 20 | 7 | 5 | `code-review`、`interrogate`、`sharpen` |
| PM&Design | 17 | 7 | 6 | `analyze-requirement`、`design-buddy`、体验原则 |
| Bug 调查 | 15 | 7 | 1 | `oops`（回归与故障定位） |
| 运维管家 | 22 | 7 | 7 | 自动化部署、通知与漂移对账、录屏取证 |
| Suport Team | 14 | 6 | 1 | `read-buddy`（分发初筛） |

## 索引与安装

- 逐项说明：[`INDEX.md`](INDEX.md)（含 60 个基础 Skill 全清单）
- 全量归属表：[`ROUTING.md`](ROUTING.md)
- 分配规则与正本去重：`docs/BOT-ALLOCATION.md`、`docs/PROMPT-CANON.md`
- 安装到本机 Bot：`./scripts/install-skills.sh`（写入 `~/.orca/bots/<bot>/skills/`）
- 校验零无归属：`./scripts/verify-repo.sh`
