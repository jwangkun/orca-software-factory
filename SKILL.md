---
name: orca-software-factory
description: "Orca 企业级人机协作软件工厂协议：把多人与多 bot 的协作从分派、实现、独立验证、串行合并到记忆回流走完整闭环；产出分派卡、decisions.tsv 决策轨迹、验证证据与 signal/proposal。"
when_to_use: "用户说『派给团队做』『多 bot 并行』『无人值守跑完并合并』『把这次教训固化下来』，或一个任务要跨 FullStack 工程师 / Test&Verifier / Chief / 运维管家两个以上角色时"
---

# orca-software-factory · Orca 软件工厂协议

这套协议直接跑在现有 Orca 多 Bot 体系之上：不新增调度层、不新建 Bot、不改 Bot SOUL 与自动化 prompt；用 `orca orchestration worker-start/send` 做分派、已有 Bot 做角色、记忆工厂做长期固化。

定位是**企业级的人与 Agent 复杂交互系统**，同时覆盖三类协作：人与人（产品/架构/研发/测试/运维/业务方与审批人的分工与裁决）、人与 Agent（多人共用 Chief 单一编排面，按职责分流输入与审批）、多人与多 Agent（按复杂度分流角色、并行隔离执行、串行合并与审计）。不是单人指挥一群 Bot，也不是一个 Agent 单打独斗。

## 包内导航（可复用组合）

- 主协议：本文件 `SKILL.md`；包说明与快速上手：`README.md`
- 模板：`templates/bootstrap-roles.md`、`templates/dispatch-card.md`、`templates/decisions.tsv`、`templates/verify-app-index.md`、`templates/bot-creation-prompt.md`、`templates/bot-prompt-card.md`
- 首轮真跑样本：`examples/首轮实跑-2026-12-30.md`、`examples/decisions-首轮实跑.tsv`
- 协议原版快照：`references/SKILL-protocol-v1.md`
- Prompt 基础设施：`prompts/INDEX.md`（60 个 pstack Skill + 上游 poteto 提示词 + vault 方法 Skill + Orca 核心提示词）
- Bot 分配：`docs/BOT-ALLOCATION.md`、`bots/manifest.json`、`bots/*.md`；安装 `scripts/install-prompts.sh`，校验 `scripts/verify-repo.sh`
- 上游核查与整合方案：`docs/UPSTREAM-REPOS.md`、`docs/INTEGRATION-PLAN.md`、`docs/PROMPT-ARCHITECTURE.md`
- Obsidian 笔记：`references/obsidian/notes/`（3 篇）与 `references/obsidian/`（规则 / SOP / 模板 / 脚本）
- 适配器：`adapters/`（任务源 TAPD/GitHub/Jira/Linear/GitLab、代码仓 GitHub/GitLab/私有、通知通道与能力矩阵、部署漂移与证据落盘）
- 复杂度分流：`prompts/core/size-routing/PROMPT.md`（Phase 0 判 `small/medium/large`，按档位拉角色，solo 溢出回滚升级；小需求不拉重型角色，独立验证不降级）
- 无人值守循环：`prompts/core/autonomy-loop/PROMPT.md`、`adapters/lib/run-autodev.sh`、`templates/briefing.md`、`templates/deploy.spec.json`

适用边界：代码仓、自动化流程、知识库批量整理、跨 bot 交付。不适用：单 bot 一次能做完的小改、纯问答、需人工拍板的对外动作。

## 角色映射（用现有资产，不发明新实体）

| 环节 | 谁做 | 依据 |
| --- | --- | --- |
| 调度 / 分派 / 串行合并 | Chief | SOUL.md「Chief of a multi-bot system」；`orca orchestration worker-start` / `send` |
| 方案与边界 | Architect / PM&Design | 现有 bot 职责 |
| 实现 | FullStack 工程师 / 迁移或专项 worker | 每任务一个独立 worktree 或 dispatch，不共享写目录 |
| 独立验证 | Test&Verifier + PR 评审 | **不得由写这段代码的同一角色判通过** |
| 运维与部署校验 | 运维管家 | 部署漂移对账、环境检查 |
| 长期记忆回流 | Chief（curator）→ 库主审批 | `00_底座/记忆工厂/_SOP.md` §3–4 |

## 步骤 0 · 角色就绪检查与最小建队（前置，产出：角色清单）

默认读者本机**可能没有这些 Bot**。开工前先跑 `orca bot list` 与 §角色矩阵对照，标出「已有 / 缺位」；缺位角色按 `templates/bootstrap-roles.md` 补齐后再分派：

- 常驻角色缺失 → 用 `orca bot create --offer ...` 向库主提议，库主点「Create bot」后才生效（不可自行创建）。
- 只需一次性执行 → 用 `orca orchestration worker-start` 起独立 worker，不必常驻 Bot。
- 最小可运行集合：**协调者 + 实现者 + 独立验证者**，三者必须分离；独立验证者无降级，不得由实现者兼任。
- 无 Orca 宿主 → 在所用平台指派三个独立角色/会话，保持写路径隔离、独立验证、串行合并三条不变。
- **新建或改造 Bot 必须分配 Prompt**：按 `docs/BOT-ALLOCATION.md` 与 `bots/manifest.json` 领取 `prompt_ids`，用 `templates/bot-creation-prompt.md` 生成 `--offer` 命令；库主确认后跑 `scripts/install-prompts.sh --bot <bot-id>`，并在 `<bot>/prompts/INDEX.md` 留安装清单。独立验证者持有 `create-verification-skill` / `maintain-verification-skill` / `core/verify-gate`，实现者不得持有判通过权。

角色未就绪前不启动 worker；未确认的 Bot 创建、未安装 Prompt 包的 Bot 均不视为角色已就绪。

## 输入

1. 一句话目标 + 完成判据（done predicate）：用可观测状态写，不写「做完」「优化好」。例：`tender-master 三个自动化 prompt 使用同一份完成判据，且至少一条真实任务跑通`。
2. 权限边界：自动 / 需库主确认 / 禁止三栏，动笔前写清。
3. 已有资产清单：相关 bot、automation、worktree、canonical 记忆卡片路径。

## 步骤

### 1. Frame：写完成判据与权限表（产出：分派卡）

在 `orca bot item` 或 worker spec 里写死四件事：目标、done predicate、权限边界、证据落地位置。按 `separate-before-serializing-shared-state`：并行 worker 各写一个独立 worktree / 独立输出路径，禁止同时写同一个仓库主分支或同一份 canonical 卡片。

### 2. Fan out：分派到独立 worktree（产出：N 个 worker）

```bash
orca orchestration worker-start --worktree new-child --repo <project> --agent claude --spec '<分派卡>'
```

每个 brief 自带目标、范围、验证方法与回报格式（`PASS` / `ISSUES` / `BLOCKED` + 证据路径），不依赖上下文猜测。已在进行中的 work 用 `orca orchestration send --to dispatch:<id> --subject '<标题>' --body '...'` 续做，不新开重叠 worker。

### 3. Verify：无证不合（产出：真实验证证据 + decisions.tsv）

代码仓硬要求（2026-12-30 库主拍板）：**每个项目仓必须建 `verify-<app>` 验证 skill 与特性地图**，这是完成判据的一部分，不是可选项。落到项目仓内（Claude Code 用 `.claude/skills/verify-<app>/`，Cursor 用 `.cursor/skills/verify-<app>/`）：

- **Launch / Doctor / Drive / Evidence / Cleanup / Helpers** 六节，全部由仓库实况写出，不留占位符；`Drive` 用稳定句柄（ARIA label / data 属性 / 路由 / 命令提示串），不靠坐标和 tab 顺序。
- **特性地图**：`features/README.md` + 每个用户可见特性 1 文件（起步 3–5 个），每篇回答「用户怎么到达 / 怎么驱动 / 什么可观测终态证明可用 / Gotchas」；种子数据不满足前置条件时报告失败原因，**不许为让 journey 通过而弱化判据**。
- **生成即自证**：写完必须按自己的说明端到端跑一次（启动、doctor、驱动至少 1 个 mapped 特性、抓证据、清理），确认清理后证据仍在；未执行过的验证 skill 是草稿，不是交付物。代码变更后同步更新地图，不许让地图与实现漂移。
- 证据必须走真实用户路径，`能编译 / 单测过了` 不算完成判据。按优先级取证据：

1. 真实运行产物：启动应用、发出真实请求、抓响应体/截图/日志/落库行、或重跑脚本对比前后计数；
2. 机器闸门：仓库 lint、类型检查、测试、`vault_lint.py --quiet`、`check_refs.py`、`kb_lint.py --limit 0`；
3. 决策轨迹：长任务或无人值守任务追加 `decisions.tsv`（列 `ts/phase/decision/why/evidence/result`，只追加不改写，证据是指针不是长文）。

判据里写明「谁判」：实现者自报不算，由 Test&Verifier 或 PR 评审独立复核；绿 CI 不自动授权合并。

### 4. Merge：串行合并（产出：合并结果 + 冲突记录）

Chief 按队列逐个合并，一次只落一个 worktree；合并前重跑验证证据，合并后再跑一次全量闸门。发现冲突先停下来判，不强行 rebase 覆盖他人提交。Agent 不执行 `git commit/push`，除非库主明确指示（见 `00_底座/记忆工厂/decisions/DEC-2026-10-21-05-Agent不git提交-规则画像需人确认.md`）。

### 5. Writeback：回流记忆（产出：signal → proposal → canonical）

- 发现缺口 / 矛盾 / 摩擦 / 过期 → 追加 `00_底座/记忆工厂/signals/YYYY-MM/SIG-…`（只追加，不改 canonical）。
- 要新增或修改 facts / skills / guidance / decisions → 写 `proposals/PROP-…`，由库主审阅；Chief 不自审，guidance 类只能库主批。
- 批准后按 `_SOP.md` §4 六步发布，并跑 `build_bootstrap.py --all` 与 `vault_lint.py --quiet`。

### 6. Correct：重复纠正固化为结构（产出：闸门或脚本，不是又一段提醒）

同一类纠正出现第二次，按阶梯从高到低选**最高可行层**：① 用结构消除（单一数据源、删旧路径、权限归位）→ ② 加 lint / 脚本 / CI 闸门，报错里直接说出正确做法 → ③ 补行为测试 → ④ 最后才写文档或 SOUL 提示。每条新闸门必须在一个真实的历史错误上验证「它当时会失败」；保留「规则 ↔ 执行者」对照表，能由结构保证的规则不再靠文字提醒。

## 权限表（自动 / 需库主确认 / 禁止）

| 自动（可逆、不对外） | 需库主确认 | 禁止 |
| --- | --- | --- |
| 读文件、查清单、跑只读检查、dry-run、写本 bot 自己的 notes / signals | 合并到主分支、改 rule / 画像 / canonical 记忆、改自动化 prompt、启用无人值守发布或合并 | 对外发布、群发外部消息、批量删除、动 `.obsidian/`、写密钥进 vault 或配置、`git push` |

补充 `never-block-on-the-human` 的边界：可逆工作不停下来问「要不要做」；不可逆动作（force-push、删生产数据、发外部消息）仍必须确认。时长不是完成条件（「跑了半小时」不等于「做完了」）。

## 输出

| 内容 | 位置 |
| --- | --- |
| 分派卡 / Item 状态 | `orca bot item` 或 worker spec |
| 决策轨迹 | 工作目录 `decisions.tsv`（长任务/无人值守任务） |
| 验证证据 | 真实产物路径 + 脚本输出；报告落 `05_运转/自动化/reports/` |
| 记忆回流 | `00_底座/记忆工厂/signals/` → `proposals/` → canonical |

## 质量闸门（命中就停下来问人）

1. done predicate 里没有可观测状态（「优化一下」「跑通即可」）→ 退回重写。
2. 代码仓没有 `verify-<app>` skill 或特性地图，或生成后未端到端自证，或证据只有「能编译 / 单测过了」→ 补齐并换独立验证者复核。
3. 两个 worker 写同一个 worktree / 同一文件 / 同一 canonical 卡片 → 拆开再启动。
4. 命中权限表「需库主确认」或「禁止」→ 停手列选项，不先做后报。
5. 同一类纠正第二次出现却只打算改 SOUL 或加一段提示 → 按第 6 步选更高层结构。
6. 无人值守循环没有完成判据、没有停机条件、没有决策轨迹 → 不许启动。

## 常见错误

- **照搬未经本机验证的外部战绩**：只采用能在当前环境复核的机制，不把外部示例数字当结论。
- **把绿 CI 当授权合并**：完成条件由真实产物与独立验证决定，不由时长或颜色决定。
- **Chief 亲自接执行任务**：Chief 是协调与闸门角色；实现、独立验证、体检分别归 FullStack 工程师/worker、Test&Verifier、运维管家。
- **重复纠正只写进对话**：下一轮一定重犯；写 signal 或做结构闸门。
- **在插件缓存目录里改上游 Skill**：缓存会被升级覆盖；要改只改自己的 `02_方法/Skill/` 副本。
- **写记忆时顺手改 canonical**：curator 只发 proposals，提议者不自审。

## 来源

- Orca 规则：`00_底座/记忆工厂/_SOP.md`、`02_方法/README.md`、Chief `SOUL.md`
- 执行记录：`05_运转/自动化/reports/software-factory-2026-12-30/`
