# 整合方案：把 poteto 软件工厂接入现有 Orca 体系

> 2026-12-30 资产盘点结论与三阶段落地顺序。本方案已被 `orca-software-factory` 采纳并作为仓库基础设施落地；原盘点的「不动配置、先立协议」约束仍适用于改动现网 Bot 自动化时。

## 一、盘点结论：不用装 noodle，也不用新建一堆 bot

poteto 那套流程的四个部件，Orca 体系都有对应物，且有几处更完整：

| poteto | 现有 Orca 对应 | 状态 |
|---|---|---|
| noodle 调度者（不写代码，读 backlog 写 orders） | Chief + `orca orchestration worker-start/send` + `orca automations` + Items | 有调度和工作区，但缺 backlog→订单→串行合并队列这一段 |
| 专职 bot（pstack 的 playbook 角色） | FullStack 工程师、Architect、Test&Verifier、PR 评审、Bug 调查、PM&Design、运维管家 | 比 poteto 多出需求/架构/运维/反馈四个角色 |
| pstack 60 skill / 24 原则 | `pstack@cursor-plugins` 0.15.51 已装进 Claude Code（60 skill 齐全，含两个 subagent）；另有 `tapd-autodev`、`helix:*`、`ai-shipping:*` | 装了但此前未跑 `/pstack:setup-pstack`（`~/.claude/rules/pstack-models.md` 不存在） |
| verify-<app> 无证不合 | Test&Verifier + `ai-shipping:release-gate/independent-review` + 各项目 `verify.sh` | 有验收角色和项目脚本，但缺项目级「用户路径验证技能 + 功能地图」 |
| brainmaxxing 记忆 | Obsidian vault `00_底座/记忆工厂/`（facts/skills/guidance/decisions + signals/proposals/reviews）+ bot 统一入口（开源版 9 个角色，已剔除内容创作与商机情报） | 比 brainmaxxing 完整：它有 reflect/ruminate 四步，咱们有角色分层、冲突优先级、提议审批链和审计日志 |
| 夜班循环 | tender-master Linear 无人值守开发（每小时，enabled）、`tapd-autodev` | 已有真实跑起来的夜班，且是「Linear→队列→实现→验证→合并→回写」 |

因此，整合重点不是搬运 60 个 skill，而是补三个断口并给现有流程加一条验证铁律。

## 二、三个断口

1. **派活和合并之间没有统一契约**。`tender-master` 自动化跑得最完整（预检 → 全量同步 Linear → 逐条认领 → 实现 → `verify.sh` → 合并 main → 回写 Linear），`tapd-autodev`、`helix:*`、`ai-shipping:*` 各有各的说法，别的 bot 各按自己的 SOUL 干。缺一份「咱们的 poteto-mode」：谁来判完成、谁能合并、哪些动作必须人批、证据存哪。
2. **验收靠「测试过了」，还没固化成「用户路径自证」**。pstack 里最值钱的一条是 `create-verification-skill`：读项目生成 `verify-<app>`（启动/doctor/驱动/取证/清理）+ 3–5 个功能地图，生成器必须自己先端到端跑通一个功能才算交付。原 Test&Verifier 偏评审和门禁建议，没有这份项目级驱动技能。
3. **返工的教训没变成结构**。pstack 的 `encode-lessons-in-structure` + `/correct` 要求「聊里纠正第二次就写成 lint/检查/CI」；vault 里 guidance 很全，但缺「同一类错误出现两次 → 自动落一条可执行检查」这一步。

## 三、「Orca 软件工厂」命名与定位

不抄 poteto，叫 **Orca 软件工厂**：是「Chief 调度 + 现有 bot 分工 + vault 记忆工厂 + pstack 原则/验证」的原生协议，落到三处：

- **一份协议**：`SKILL.md` 写清 6 步——入口（Linear/Items/Slack/来源）→ Chief 拆单并定「完成条件」→ worker 在隔离 worktree 实现 → 独立验收（不是写代码的人）→ 串行合并与回写 → 复盘/规则固化。附角色映射表、权限表（自动 / 需人批 / 禁止）、证据表（什么算真完成）。
- **一条验证铁律**：直接借 `create-verification-skill` + `maintain-verification-skill` + `prove-it-works`，由 Test&Verifier 持有，给每个在跑的项目建 `verify-<app>` 和功能地图；「能编译」「单测过了」不算完成，必须跑真实用户路径并留证。
- **记忆闭环**：把 `reflect` / `ruminate` / `review` 映射到 `signal → proposal → review → canonical`；重复两次的纠正发 friction signal，`/correct` 落到 lint/CI；vault 的 status / 来源 / `[[短名]]` / 脱敏红线继续当最高约束，不引入 brainmaxxing 另起一套。

## 四、skills 怎么整合（不把 200+ 个 skill 全部搬进主上下文）

- pstack 60 个全量 vendored 在 `prompts/pstack/`，当「原则词表 + playbook 库」，用 `/pstack:setup-pstack` 选 `medium` 预算（默认 `large` 几乎全走 xhigh，成本高）；只把 6 个高频的接到协议里：`prove-it-works`、`encode-lessons-in-structure`、`never-block-on-the-human`、`create-verification-skill`、`maintain-verification-skill`、`/correct`。
- 已有的 `tapd-autodev` 作为「TAPD 来源适配」，和 `tender-master` 的 Linear 适配并列；`helix:*` 负责初始化/单测，`ai-shipping:*` 负责发布前门禁，全部挂到同一份完成证据格式上。
- 哪些不做：不把 noodle 当作必备调度层（会比现有 Orca 调度多一层，且官方最后推送是 2026-03、示例模型还是 `claude-opus-4-6`）；不新建 Matcha 那样的主管 bot（Chief 已经是）；不开「无人值守直接合生产」——库规和 SOUL 都不允许绕过库主授权。

## 五、落地顺序（每步可单独验收）

1. **不改配置，先立协议**：写 `orca-software-factory` 协议 + 把 `tender-master` 的既有自动化写成它的第一个样板；同时发一条 signal 记录「缺少项目级验证技能」这个缺口。产出可审文档。
2. **补验证闭环**：选一个活跃项目（建议 `tender-master`，有每小时自动化和现成 `verify.sh`），用 `/create-verification-skill` 生成 `verify-tender-master` + 功能地图，端到端跑通一次；由 Test&Verifier 接管验收门禁。
3. **接调度与权限**：把协议里的「完成条件 + 证据 + 权限表」写进 Chief 派活模板和 `worker-start` spec，选一个项目跑一轮 supervised 闭环；确认稳定后再谈是否把 `tender-master` 的自动化升一级。

## 六、需要库主拍板的两件事

- **整合范围**：只做「协议 + 验证闭环」（推荐，不动现有 bot 配置和自动化），还是连 bot 的 SOUL/派活模板、自动化 prompt 一起改？
- **第一个试点项目**：`tender-master`（自动化在跑、现成 `verify.sh`），还是 `jobai` / `VibeSkill` / `cjb`？

> 仓库当前状态：协议、Prompt 分配矩阵、上游资产、Obsidian 笔记、安装与校验脚本均已落地；对现网 Bot SOUL 与自动化 prompt 的实际改写仍待库主拍板后再执行，未自作主张改动。
