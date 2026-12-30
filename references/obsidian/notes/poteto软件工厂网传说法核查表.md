---
title: "poteto 软件工厂网传说法核查表：技能数与夜班指令属实，Matcha、Verific、五状态与全部战绩数字无公开依据"
domain: 人工智能
status: 草稿
source: https://github.com/poteto/noodle ; https://github.com/cursor/plugins/tree/main/pstack ; https://github.com/poteto/verification-skill-example ; https://github.com/poteto/brainmaxxing
created: 2026-12-30
updated: 2026-12-30
tags:
  - 人工智能
  - AI-Agent
  - 观点
  - 待验证
---

# poteto 软件工厂网传说法核查表

> 环境：核查对象是 2026-12-30 用户粘贴的 @0xCodez 转述帖（下称网传文），依据是当日 `gh api` 仓库元数据与各仓库 README / INSTALL / SKILL.md / docs 原文。可复现步骤见 [[poteto软件工厂可复现手册]]。
> 状态：草稿 —— 只核了「仓库里有没有、原文怎么写」；网传数字与 x 原帖未能核实（402 且链接截断），不构成对原帖作者的判断。

## 结论先行

1. **可核实的部分集中在「工具存在」**：pstack 60 个 skill（24 原则 + 36 技能）、22 套 playbook、`/setup-pstack`、`/poteto-mode`、`/make-bot-ui`、`poteto/how`、noodle、brainmaxxing、Playwright、Bombadil 都在；夜班指令在 pstack README 里逐字出现。
2. **不可核实的部分集中在「人和战绩」**：没有叫 Matcha 的主管 Bot 仓库，没有 `poteto/verific`（404），所谓五状态、三条安全边界、183 个定时器、lint 7→167、注释 65,824→1,227、月合并 PR 809→10,926、15→227 人、个人 685→3,127、回滚率约 1/200 均只见于网传文。
3. **方向与原文一致，细节是二手加工**：分工 → 验证 → 规则 → 自动化 的顺序在 guide-07「Earn the trust before the loop」有原文支撑；但把 noodle 的 scheduler 说成「Matcha」、把属性测试 Bombadil 说成「破坏性测试」、把 verification-skill-example 说成「Verific」，都是转述时的走样。

## 论证

**第一，数量类说法基本对得上版本。** 网传「60 个免费 Skill」与 `cursor/plugins/pstack` v0.15.51 一致（60 个目录，其中 24 个 `principle-*`）；「22 套实战工作流」与 `poteto-mode` 的 playbooks 目录 22 个文件一致；旧副本 `poteto/plugins` 只有 34 个，说明网传文引的是官方新版。但「免费」要打个折：pstack 的 README 写 MIT，可 `cursor/plugins` 整仓与 `poteto/verification-skill-example` 都没有 license 字段，`poteto/plugins` 也没有；能自由用的是 pstack 与 noodle（MIT）、how（MIT）、brainmaxxing（MIT）、Playwright（Apache-2.0）、Bombadil（MIT）。

**第二，「主管 + 专职 Bot」是对 noodle 的意译，不是产品名。** noodle 真实角色是 scheduler agent（本身是一个 skill）：读 `mise.json`，写 `orders-next.json`，原文 "never touches code. It only decides what to work on and who does it."；执行者是带 `execute` 等 skill 的 Agent，在隔离 worktree 里干活，合并走串行队列。这套机制就是网传说的「主管派活」。最接近「不写代码、云端跑、合盖不停」的原帖描述是 guide-07 里的 Cursor Project coordinator："doesn't write code. It directs subagents, which run in the cloud by default, so the work continues when your laptop is closed." —— 那是 Cursor 的产品，不叫 Matcha。至于「用户反馈、开发、验证、清理」四个专职 Bot，仓库里有对应物但没有这样一份清单：反馈最接近的是 `automations/benny`（Slack 问题报告 → 复现 → 修，仅 Cursor，处于休眠状态）与 cursor-team-kit 的 `/get-pr-comments`；开发是 execute 与各 feature playbook；验证是 verification skill 与 `/interrogate`、`/swarm`；清理是 `/deslop`、`/no-comments`、`/no-prose`、`/correct`、`worktree cleanup`。

**第三，最关键的「无证不合」有原则和技能，但没有「五状态」这个原文。** 原文最硬的一句是 autopilot-full 的 "Green CI alone never authorizes a merge."，以及 shipping 的 "the agent that judges a change is never the one that wrote it"、principle prove-it-works 的 "Proxies (file mtimes, self-reports, cached output, 'it compiles') do not count."。状态机的公开原文是 noodle 的 stage 生命周期 `pending / active / merging / completed / failed / cancelled`，以及 supervised 模式下合并要人批。网传的「待规划 → 开发中 → 验证中 → 等待审批 → 已合并」在仓库里找不到逐字对应，只能看作某个具体团队的看板列名。

## 逐条核查

| 网传文说法 | 核查结果 | 依据（2026-12-30） |
| --- | --- | --- |
| 团队数据：月合并 PR 809 → 10,926；参与开发 15 → 227 人；个人月合并 685 → 3,127；回滚率约 1/200；6 月到 10 月 | 未核实（仅网传文） | 原帖 `x.com/0xCodez/status` 链接截断，x.com 返回 HTTP 402；年份未写明；单源 |
| 01 四个瓶颈：需求重复解释 / PR 堆积审核不过来 / Agent 说改好了按钮点不动 / 电脑一关任务停摆 | 观点，无法证伪；与仓库痛点描述吻合 | guide-06 "'It compiles' is not evidence."；guide-07「跑循环前的四个前提」；Cursor Project coordinator 云端运行对应「合盖不停」 |
| 02 一个不写代码的主管 Bot 负责派活 | 机制属实，名称无据 | noodle scheduler agent（guide / glossary）；「Matcha」无公开仓库 |
| 02 其他 Bot 分别负责用户反馈、开发、验证、清理 | 部分对应，无公开清单 | `automations/benny`（休眠）、execute skill、verification skill、`/deslop` `/no-comments` `/no-prose` `/correct`、cursor-team-kit |
| 02 终端复刻：github.com/poteto/noodle | 属实 | ★1444，MIT，Go，"Orchestrate agents using skills"，最近推送 2026-03-19 |
| 03 pstack 含 60 个免费 Skill | 数量属实；许可需注意 | `pstack/.cursor-plugin/plugin.json` v0.15.51；`pstack/skills/` 60 项 = 24 `principle-*` + 36；pstack README 写 MIT，`cursor/plugins` 整仓无 license 字段；旧 `poteto/plugins` v0.9.0 仅 34 个 |
| 03 `/setup-pstack`：选择模型、设置预算 | 属实 | guide-01 / README：检测模型、问 reasoning budget（默认 large）、写 `pstack-models` 规则文件；Claude Code 下为 `/pstack:setup-pstack` |
| 03 `/poteto-mode`：内置 22 套实战工作流 | 属实 | `poteto-mode` playbooks 目录 22 个文件；README 表格 22 行 |
| 03 `/make-bot-ui`：制作带按钮的界面，随时唤醒 Bot | 存在，但描述过宽 | SKILL.md：页面按钮由本机服务器 POST JSON 到 Cursor 的 webhook routine，`https://api2.cursor.sh/automations/webhook/<id>`，sender key 只留服务器、不放进浏览器/聊天/技能，配合 Tailscale 暴露；是 Cursor 专有，不是通用「唤醒 Bot」 |
| 03 老代码先用 how 搞清逻辑 | 属实 | `poteto/how` ★1326 MIT：`/how` Explain（Overview / Key Concepts / How It Works / Where Things Live / Gotchas）或 Critique（多模型挑刺） |
| 04 工作流五个状态：待规划 → 开发中 → 验证中 → 等待审批 → 已合并 | 未核实（仅网传文） | 仓库原文是 noodle stage 生命周期 `pending / active / merging / completed / failed / cancelled`；supervised 合并需人批；autopilot-full 用 code-ready → verified → merge-ready → merged 描述，抽象不同 |
| 04 验证是 Token 消耗大头 | 未核实（仅网传文） | 无公开数据；pstack 默认把 review panels、swarm workers 设为高档模型，验证确实耗 token |
| 04 Verific：列出用户在应用里能执行的操作（poteto/verific） | 不属实（无此公开仓库） | `gh api repos/poteto/verific` → 404；最接近的是 `poteto/verification-skill-example` ★385 无 license，明明写着 "Private reference. Heavily fictionalized example… Nothing here is a real product. Atlas/Harbor Labs/control-atlas are made up."，37 个文件，driver 脚本故意不放；`/create-verification-skill` 才是生成器 |
| 04 Playwright：让 Agent 自动操作应用、录制视频 | 属实 | `microsoft/playwright` ★103827 Apache-2.0；cursor-team-kit `/run-smoke-tests`、`/control-ui` 用浏览器/CDP 驱动 |
| 04 Bombadil：找茬、破坏性测试 | 存在，定位有偏差 | `antithesishq/bombadil` ★4458 MIT，最近推送 2026-12-25；自述 "Property-based testing for web and terminal UIs"，自主探索并验证正确性属性，不是单纯破坏性测试 |
| 04 看一段操作录屏就能判断功能是否正常 | 有原文呼应 | guide-07：自动化每个阶段都交付证据，复现附坏状态截图与视频、修复附前后对比，"A human can then check that the agent fixed the right thing before reading a line of code."；但这是设计目标，不是仓库里的一键功能 |
| 05 定时器错误修复 5 周后被复制到 183 个定时器 | 未核实（仅网传文） | 无公开记录；与 principle encode-lessons-in-structure 的动机一致 |
| 05 修复 → 删除错误示例 → 写入规则 → 防止再犯 | 方向属实 | principle encode-lessons-in-structure（"Encode the rule as a lint, metadata flag, runtime check, or script instead of more text."）；`/correct`（按 架构 → 类型/lint/CI → 测试 → 文档 的顺序修，维护规则↔执行者对照表）；`/no-prose` |
| 05 Lint 规则 7 → 167；代码注释 65,824 → 1,227 | 未核实（仅网传文） | 无公开数据；方向与 `/correct`、`/no-prose`、`/no-comments` 一致 |
| 05 写不成静态规则的经验交给 brainmaxxing | 属实 | `poteto/brainmaxxing` ★638 MIT：`brain/` 是 Obsidian 兼容的 markdown 库，6 个 skill（brain、reflect、ruminate、meditate、plan、review）+ 2 个 hook，16 条原则起步 |
| 06 夜间指令 "/poteto-mode i'm going to bed. land the stack even if ci flakes. i want everything merged by morning." | 逐字属实 | pstack README overnight run 示例原文一致 |
| 06 三条边界：登录和支付必须人工批准 / 一个 Bug 只允许一个 PR / 没有录屏验证不能合并 | 未核实（仅网传文）；仓库有相近原文 | poteto-mode："Always pause for irreversible writes: force-push to shared branches, deploys, data deletion, customer messages."；never-block-on-the-human："Irreversible actions (force-push, delete production data, send external messages) still require confirmation."；prove-it-works；autopilot-full："Green CI alone never authorizes a merge." |
| 06 别跳过验证直接通宵 | 属实（有原文） | guide-10：looping before you trust the loop —— "A loop that can't verify its own work only makes unchecked work faster. Get the verification skill working first."；guide-07 四条件 |
| 09 按分工、验证、规则、自动化的顺序搭建 | 有原文支撑 | guide-07 "Earn the trust before the loop" 四条件："Make the loop autonomous only after all four hold. Until then, run it while you watch."；先教 manual 与 supervised 模式 |
| 「7 个开源仓库」 | 数量对，名单需纠正 | 实际对应：poteto/noodle、poteto/how、poteto/brainmaxxing、poteto/verification-skill-example（以上 poteto）、cursor/plugins（pstack 与 cursor-team-kit 所在，官方）、microsoft/playwright、antithesishq/bombadil；网传若列 poteto/plugins 则为旧副本（★840，v0.9.0） |

## 反例与边界

- **「属实」只到文件层**：所有 ✓ 都是「仓库里存在且文字如此」，不代表照着网传 7 步就能复刻原团队的产量。产量数字恰恰是最不可核实的部分。
- **时效**：noodle 最近推送 2026-03-19、brainmaxxing 2026-02-27、how 2026-04-14，pstack 是 2026-12-29 还在更新。noodle 的模型示例还是 `claude-opus-4-6` / `gpt-5.4`；用它之前先看是否适配你手头的 Agent CLI。
- **「免费」不等于「无成本」**：pstack 本体开源，但它把多个高档模型角色设为默认（code delegates 用 opus 5.5 + xhigh，review panel 三模型），真正的开销是 token。
- **反例**：网传把 Bombadil 叫「破坏性测试」。按 README 它是属性测试，用法是写「什么永远不该发生」的性质然后让它自主探索；把两者混为一谈会高估它替代验证技能的能力。
- **单源边界**：除网传文外没找到原帖的完整文本；原帖作者的说法可能更准确，是转述时走了样。本表只评「网传文 vs 仓库原文」，不评原帖作者。

## 我能怎么用

1. **借方法，不借数字**：对外或对内讲这套东西时，只说仓库能对上的一句 —— 「没有验证技能就开循环，只会更快地产生没人检查过的代码」；不引 10,926 这类未核实数字。
2. **把三条边界换成自己的**：登录支付走人工、一 bug 一 PR、无证据不合并 —— 网传三条本身合理，写进本团队的规则文件或 CI 才有约束力；同时补上仓库原文的「不可逆操作必须确认」。
3. **对照本库已有经验**：[[无人值守AI自动化开发专区]] 的「三个人工门禁 + 自动裁决器」「L1→L4 完成标准」与 poteto 的「Green CI alone never authorizes a merge」「独立验证者不写代码」是同一件事的两种说法，可以互相引用。落地路径见 [[poteto软件工厂可复现手册]] 的 F 节。

## 坑

本文核查过程中未遇到额外问题；说明两处核查限制：`gh api repos/poteto/noodle` 复检时一次瞬时 EOF，采用当日早先已成功的结果；`repos/poteto/verific` 在前后两次请求中均为 404。

## 验证

- 逐字对照来源：`/tmp/poteto-research/article.txt`（用户粘贴的网传文）与各仓库原文缓存（README、INSTALL、SKILL.md、docs/guide）。
- `gh api` 元数据：noodle ★1444 / how ★1326 / brainmaxxing ★638 / verification-skill-example ★385 / poteto/plugins ★840 / cursor/plugins ★30454 / playwright ★103827 / bombadil ★4458；verific 404。
- 计数：pstack skills 60（principle 24）；playbooks 22；cursor-team-kit skills 18；verification-skill-example 37 blob（功能文件 34，README 自述约 30）；noodle 自带 skill 29；旧 pstack 34。
- 未核实：x 原帖、全部战绩数字、五状态、三条边界原文、183 个定时器、lint 与注释数量。

## 来源

- 网传文：用户 2026-12-30 粘贴，署名转述 @poteto 的帖子，原帖 `x.com/0xCodez/status`（截断，HTTP 402 未打开）
- https://github.com/poteto/noodle ；https://github.com/cursor/plugins/tree/main/pstack ；https://github.com/poteto/verification-skill-example ；https://github.com/poteto/brainmaxxing ；https://github.com/poteto/how ；https://github.com/poteto/plugins ；https://github.com/microsoft/playwright ；https://github.com/antithesishq/bombadil
- 整理日期：2026-12-30

## 相关

- [[软件工厂专区]] —— 本专区的入口与一页总览
- [[poteto软件工厂可复现手册]] —— 逐步复现手册
- [[无人值守AI自动化开发专区]] —— 本库已有的无人值守流水线档案，可对照门禁与完成标准
- [[Cursor 常用提示词手册]] —— Cursor 侧的使用习惯
