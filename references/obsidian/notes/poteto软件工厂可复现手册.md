---
title: "poteto 软件工厂可复现手册：noodle 调度 + pstack 技能 + 无证不合，从零搭一套 agent 开发流水线"
domain: 人工智能
status: 草稿
source: https://github.com/poteto/noodle ; https://github.com/cursor/plugins/tree/main/pstack ; https://github.com/poteto/brainmaxxing ; https://github.com/poteto/verification-skill-example ; https://github.com/poteto/how
created: 2026-12-30
updated: 2026-12-30
tags:
  - 人工智能
  - AI-Agent
  - 教程
  - 待验证
---

# poteto 软件工厂可复现手册

> 环境：macOS（本机核查）；noodle 是 Go CLI（Homebrew 或 release 二进制）；pstack 需要 Cursor 或 Claude Code。
> 状态：草稿 —— 依据各仓库公开的 README / INSTALL / SKILL.md / docs 原文整理，仓库元数据与文件数已核对；未在本机实跑调度与工作流，网传数据未核实。引用前先读原文。

网传文（@0xCodez 转述 @poteto 的「软件工厂」）用 7 步讲了一件事：别让 Agent 只会写代码，让它们组成一支能自主运转的软件团队。本手册把它拆回可核对的仓库和命令，并标出哪些能照着做、哪些只是二手转述（逐条见 [[poteto软件工厂网传说法核查表]]）。

## 结论先行

1. **网传链条是真的，但它是四件独立的东西拼起来的**：noodle 管调度（谁干什么）、pstack 管约束（怎么干）、verification skill 管验收（拿什么证明）、brainmaxxing 管记性（别重复犯错）。没有叫「Matcha」的仓库，也没有叫「Verific」的仓库。
2. **可复现的最小闭环**：装 pstack → `/pstack:setup-pstack` → 用 `/pstack:create-verification-skill` 给主项目生成 `verify-<app>` 技能 → 之后才用 `/pstack:poteto-mode` 派活。没有验证技能就开循环，只会更快地产生没人检查过的代码（guide-10 原话：A loop that can't verify its own work only makes unchecked work faster）。
3. **pstack 官方版在 `cursor/plugins`**：v0.15.51，60 个 skill = 24 条 `principle-*` + 36 个技能，22 套 playbook。`poteto/plugins` 是 v0.9.0 的旧副本（34 个 skill），不要装错。
4. **noodle 先跑 `supervised`**：调度和执行自动，合并要人批准；`max_concurrency` 默认 4，成本先压到 1–2。
5. **网传的「五状态」「三条安全边界」「183 个定时器」「lint 7→167」「月合并 PR 10,926」都没有仓库原文**，只能当二手转述。仓库里能逐字对上的边界是「不可逆操作仍需确认」（principle never-block-on-the-human）和「只有 CI 绿不能授权合并」（autopilot-full）。

## 适用场景

**适用**

- 已有测试或可脚本化验证手段的项目，想上多 Agent 并行。
- 用 Cursor 或 Claude Code 的人/团队，想直接借一套现成的工作流与原则。
- 只想借「验证技能」「把错误固化成规则」的写法，不打算装 noodle。

**不适用**

- 项目没有可运行的验证手段 —— 先补验证，再谈自动化。
- 生产部署、数据库迁移、安全敏感代码 —— noodle 官方也把这类放 `manual` 模式。
- 不想承担多 Agent 并行的 token 成本（默认配置大量用高推理档位）。
- 想给 Orca 里的 bot 装「唤醒按钮」—— `/make-bot-ui` 只对接 Cursor 的 webhook routine，见坑表。

## 网传七步与真实对应物

| 网传步骤 | 真实对应物 | 可复现程度 |
| --- | --- | --- |
| 01 先找真正的瓶颈（4 个人类瓶颈） | 无对应仓库，是方法论；guide-07「Earn the trust before the loop」给了四个前置条件 | 观点，可照用 |
| 02 一个不写代码的主管 + 多个专职 Bot | noodle：scheduler agent 读 backlog 写 orders，原文 "never touches code. It only decides what to work on and who does it."；「Matcha」无公开仓库 | 机制可复现，名字不可考 |
| 03 技能包 pstack 60 个 Skill、22 套工作流、`/setup-pstack`、`/poteto-mode`、`/make-bot-ui`；老代码用 how | `cursor/plugins/pstack`（v0.15.51）；`poteto/how`；`/make-bot-ui` 存在但只服务 Cursor 的 webhook Bot | 可复现（make-bot-ui 例外） |
| 04 无证不合：五状态 + Verific + Playwright + Bombadil | `poteto/verification-skill-example`（虚构示例）、`microsoft/playwright`、`antithesishq/bombadil`；pstack 的 `/create-verification-skill`、`/maintain-verification-skill`、`/prove-it-works` 原则；「Verific」无此仓库 | 方法可复现，五状态无原文 |
| 05 修复 Bug → 删除错误示例 → 写入规则 → 防止再次发生；lint 7→167；brainmaxxing | pstack `/correct`、`/no-prose`、principle encode-lessons-in-structure；`poteto/brainmaxxing` | 方法可复现，数字未核实 |
| 06 夜班模式指令 + 三条安全边界 | 指令逐字见 pstack README；autopilot-full / autopilot-stack / shipping / babysit playbook；三条边界仅见网传文 | 指令可复现，边界需自己写进规则 |
| 07 团队数据 | 仅见网传文，原帖未能打开 | 未核实 |

## 仓库表（2026-12-30 用 `gh api` 核对）

| 仓库 | ★ | 许可 | 最近推送 | 是什么 |
| --- | --- | --- | --- | --- |
| `poteto/noodle` | 1444 | MIT | 2026-03-19 | Go CLI，技能驱动的 Agent 编排：scheduler 读 backlog 写 orders，在隔离 worktree 里派 Agent 执行，串行合并队列 |
| `cursor/plugins`（`pstack` 子目录） | 30454（整仓） | 整仓无 license 字段；pstack README 写 MIT | 2026-12-29 | Cursor 官方插件市场；pstack v0.15.51 = 24 条原则 + 36 个技能、22 个 playbook；同仓还有 `cursor-team-kit`（18 个技能）等 |
| `poteto/plugins` | 840 | 无 | — | pstack 旧副本 v0.9.0，34 个 skill，已过时 |
| `poteto/how` | 1326 | MIT | 2026-04-14 | `/how`：讲清老代码。默认 Explain（Overview / Key Concepts / How It Works / Where Things Live / Gotchas），另一种模式 Critique（多模型挑刺） |
| `poteto/verification-skill-example` | 385 | 无 license | 2026-07-30 | 虚构产品 Atlas 的示例：`.cursor/skills/verify-atlas/SKILL.md` + `references/features/` 34 篇；driver 脚本故意不放 |
| `poteto/brainmaxxing` | 638 | MIT | 2026-02-27 | 持久记忆：与 Obsidian 兼容的 `brain/` 目录 + 6 个 skill + 2 个 hook |
| `microsoft/playwright` | 103827 | Apache-2.0 | — | 浏览器自动化，可驱动 Web 应用 |
| `antithesishq/bombadil` | 4458 | MIT | 2026-12-25 | 面向 Web 与终端 UI 的属性测试（property-based testing），自主探索验证正确性属性 |

`gh api repos/poteto/verific` 返回 404：网传的 Verific 没有公开仓库。

## 步骤

### A. 用 noodle 搭「主管 + 工人」调度

noodle 的循环：Brief（汇总 `.noodle/mise.json`：backlog、在途订单、最近会话、项目上下文、已注册 skill）→ Schedule（scheduler agent 本身也是一个 skill，读 mise，写 `.noodle/orders-next.json`，不碰代码）→ 提升为 `.noodle/orders.json` → 派发 pending 的 stage → Execute（Agent 带对应 skill 在隔离 worktree 里干）→ Merge（串行合并队列；supervised/manual 下完成的活等人批准）。最小循环只要 schedule + execute 两个 stage，可以再加质检、复盘等。

#### 1. 安装

```bash
brew install poteto/tap/noodle
noodle --version
```

Linux / Windows 从 `https://github.com/poteto/noodle/releases/latest` 取二进制。本机已有 `~/.local/bin/noodle`（v0.1.5，不在 Homebrew 里，应是 release 二进制）。

#### 2. 逐字复制调度协议 skill

从 `raw.githubusercontent.com/poteto/noodle/main/.agents/skills/noodle/` 取三个文件到 `.agents/skills/noodle/`：`SKILL.md`、`references/skill-authoring.md`、`references/configuration.md`。INSTALL 原话："Copy this one verbatim. Everything else you write yourself."

#### 3. 写 `.noodle.toml`（Claude 版）

```toml
mode = "supervised"

[routing.defaults]
provider = "claude"
model = "claude-opus-4-6"

[skills]
paths = [".agents/skills"]

[adapters.backlog.scripts]
sync = "adapters/backlog-sync"
add = "adapters/backlog-add"
done = "adapters/backlog-done"
edit = "adapters/backlog-edit"
```

Codex 版把 provider 换成 `codex`、model 换成 `gpt-5.4`。模型 id 是 INSTALL 里的示例值，按当下可用模型改。再把 `defaults/adapters/backlog-{sync,add,done,edit}` 四个脚本放到 `adapters/` 并 `chmod +x`。

#### 4. 加 `.gitignore`

`.noodle/` 是运行时状态，追加一行 `# Noodle runtime state` 和 `.noodle/`。

#### 5. 自己写两个 skill

- `.agents/skills/schedule/SKILL.md`：读 `mise.json` 里的 backlog，写 `orders-next.json`（不是 `orders.json`），按 `routing.defaults` 路由；frontmatter 写 `schedule:`（例如 "when orders are empty, after backlog changes, or when session history suggests re-evaluation"）。
- `.agents/skills/execute/SKILL.md`：写清 worktree 流程（`noodle worktree create/merge`，永不在 main 上干）、验证命令、提交规范、范围纪律；frontmatter 写 `schedule: "when backlog items are ready for implementation"`。

INSTALL 的写法要求：先读你在 `~/.claude/`、`~/.codex/` 里本项目的会话历史，理解人怎么干活；可以看 noodle 自带 skill 找灵感，但「adapt, don't copy」；"Skills describe process, not individual tasks. The order tells the agent *what* to do. The skill tells it *how*."；不要把当前任务细节写进去。只有带 `schedule:` frontmatter 的 skill 才会被自主调度，没有的就是普通 skill，由 Agent 直接调用。

#### 6. 初始化待办 `todos.md`

```markdown
# Todos
<!-- next-id: 1 -->
## Inbox
1. [ ] 第一个任务
```

可选接 GitHub Issues / Linear / Jira 的 backlog adapter。

#### 7. 可选：接 brainmaxxing（见 D 节）

#### 8. 启动

```bash
noodle start            # 起循环（先保持 mode = "supervised"）
noodle start --once     # 只跑一轮
noodle status           # 看运行状态
```

也可以直接把这句丢给 Agent："Install Noodle and set up this project. Follow the instructions at https://raw.githubusercontent.com/poteto/noodle/main/INSTALL.md"

#### 三种模式

| 模式 | 调度 | 执行 | 合并 | 什么时候用 |
| --- | --- | --- | --- | --- |
| `auto` | 自动 | 自动 | 自动合入（仍走串行合并队列，可回滚） | 测试覆盖好、敢全自动 |
| `supervised` | 自动选活 | 自动 | 等人批准 | 起步推荐 |
| `manual` | 人触发每一步 | 人触发 | 人批 | 生产部署、数据库迁移、安全敏感代码 |

其他要点：stage 生命周期 `pending → active → merging → completed / failed / cancelled`；`[concurrency] max_concurrency` 默认 4；`[runtime] default` 可选 `process`（并发 4）、`sprites`（并发 50，需要 `SPRITES_TOKEN`）、`cursor`（并发 10，需要 `CURSOR_API_KEY`）；`[agents.claude]` / `[agents.codex]` 可配 `path` 与额外 `args`（不建议往 args 里塞跳过权限确认之类的参数）。CLI 还有 `noodle skills`、`noodle schema mise|orders|status`、`noodle worktree create|exec|merge|list|prune|cleanup`、`noodle event emit`。

### B. 装 pstack（约束层）

#### 1. 安装

```text
# Cursor
/add-plugin pstack

# Claude Code
/plugin marketplace add cursor/plugins
/plugin install pstack@cursor-plugins
```

Claude Code 里命令带前缀：`/poteto-mode` 变成 `/pstack:poteto-mode`，`/setup-pstack` 变成 `/pstack:setup-pstack`。Claude Code 对第三方 marketplace 默认关闭自动更新，可在 `/plugin` → marketplaces → cursor-plugins 打开，或手动 `claude plugin update pstack@cursor-plugins` 升级。CC 安装的是 `harness/pstack/` 下生成的副本；bugbot、automations 等 Cursor 专有步骤会被跳过。

#### 2. `/pstack:setup-pstack`

它检测可用模型、问 reasoning budget（默认 `large`）、逐个角色确认模型，写到 `~/.claude/rules/pstack-models.md`（Cursor 是 `~/.cursor/rules/pstack-models.mdc`）。角色有：code delegates（feature、重构、修 bug、性能、hillclimb）、judgment、prose、review panels、swarm workers。默认：代码/文字/判断用 opus 5.5 + xhigh，review panel 与 swarm worker 用 high，没有角色高于 xhigh，fable 5.2 只在 review panel 或 opus 5.5 两次失败后才用，默认 panel 为 fable 5.2 / opus 5.5 / gemini 4 neon；`medium` 降一档、`small` 降两档；`auto` / `inherit-parent` 表示省略 model 字段、继承父对话模型（不是模型名）。setup 最后会找项目里有没有 `verify-*` 技能，提议用 `/create-verification-skill` 生成一份，原话："If you're new to pstack, say yes… Of everything in this guide, the verification skill pays off the most."；再提议 formal 版。装完新开一个对话。

#### 3. `/pstack:poteto-mode`（按需开启，不是常驻）

调用后：匹配到 playbook → 打开 todo 列表并把步骤逐字抄进去 → 按需转给其他 skill。核心动作原则（SKILL.md 原文要点）：

- 第一条消息先复述目标与最小改动；每个子 Agent 的启动第一行必须是 `Read <path>/worker.md before anything else.`
- 能靠跑代码解决的问题先做原型；跨函数边界先 `/architect`；并行分工用 `/swarm`、`/arena`；有争议的设计用 `/interrogate`；文字用 `/unslop`；提交前 `/deslop`，评审前 `/no-comments`。
- 自主性："Just do it." —— 可逆的事和外部动作直接做；"**Always pause** for irreversible writes: force-push to shared branches, deploys, data deletion, customer messages."；会话级覆盖词 "Don't stop" / "going to bed" / "run until done" / "be fully autonomous" 会让它一直干；"No is an acceptable answer"；验证始终跑在 `swarm workers` 那个档位的模型上。
- README 原话："i don't believe in planning. the best spec is code."

#### 4. 22 个 playbook（`playbooks/` 目录 22 个文件）

investigation、bug fix、perf、hillclimb、runtime forensics、trace forensics、feature、refactoring、prototype、visual parity、authoring a skill、eval、babysit、shipping、autonomous run、autopilot-full、autopilot-stack、session pickup、pause safely、multi-phase plan、worktree cleanup、opening a pr。

与本文最相关的几个：babysit（把 PR 或 stack 推到 merge-ready，按冲突 → 评审线程 → CI 的顺序处理；不 rebase、不 force-push；到 merge-ready 就停，从不合并）；shipping（先独立验证一个全绿的 stack，再把连续已验证的一段自底向上合入）；autopilot-full（见 E 节）；autopilot-stack（autopilot-full 不带合并）；opening a pr（小而有序的提交，证据写进描述）；visual parity（截图 diff 对冻结基线）。

#### 5. 60 个 skill 里最该先用的

| 命令 | 做什么 |
| --- | --- |
| `/setup-pstack` | 选模型与预算，写入 rules 文件 |
| `/poteto-mode` | 进入 22 个 playbook 的严格模式 |
| `/create-verification-skill` | 给项目生成 `verify-<app>` 技能（采访的是仓库不是你） |
| `/maintain-verification-skill` | 合并/重构后维护验证技能，产出 clean / changed / blocked，不改产品代码 |
| `/create-formal-verification-skill` | 为并发、重试、状态机、解析器生成形式化验证（默认 TLA+ 查时序） |
| `/correct` | 把一类错误在「能生效的最高层」修掉：架构 → 类型 / lint / CI → 测试，文档放最后；维护「规则 ↔ 执行者」对照表 |
| `/no-prose` | 清 Agent 读的文档：能强制的主张换成代码/类型/lint/测试，删死文档，存活文字要过盲测 |
| `/no-comments` | 起 Comment Sicko 清注释 |
| `/reflect` | 长任务落地后把做法沉淀成 skill 修改 |
| `/automate-me` | 挖你最近的会话记录，起草 `<你的名字>-mode` skill |
| `/recall` | 把最近上下文压成一页当前状态简报 |
| `/interrogate` | 换不同模型试着打破一个 diff，只留跑得通的发现 |
| `/swarm` | N 个并行 worker 切分或竞速，汇成一份报告 |
| `/blast-radius` | 一个小改动还能破坏什么，至少一条用运行代码证明 |
| `/benchmark-checklist` | 量化的性能数字先过 7 个问题，给出「更快 / 更慢 / 无显著差异 / 不确定」 |
| `/show-me-your-work` | 决策轨迹 `decisions.tsv`（见 C 节） |
| `/tdd` | 测试驱动 |
| `/architect` | 跨函数边界前定下调用方用法、类型、模块形状 |
| `/make-bot-ui` | 只给 Cursor 的 webhook 例行任务做触发页面（sender key 留服务器、Tailscale），不是通用按钮 |
| `/ketchup` / `/ketchup-video` | 只读进度汇报 |
| `/unslop` / `/bro` | 去 AI 味 / 口语化 |

24 条原则（`principle-*`）：attack-the-premise、boundary-discipline、build-the-lever、encode-lessons-in-structure、exhaust-the-design-space、experience-first、explain-the-number、fix-root-causes、foundational-thinking、guard-the-context-window、laziness-protocol、make-operations-idempotent、migrate-callers-then-delete-legacy-apis、minimize-reader-load、model-the-domain、never-block-on-the-human、outcome-oriented-execution、prove-it-works、redesign-from-first-principles、separate-before-serializing-shared-state、sequence-verifiable-units、subtract-before-you-add、test-behavior-not-implementation、type-system-discipline。

#### 6. 补装 cursor-team-kit（`/deslop`、control-ui、control-cli 在这里）

`/add-plugin cursor-team-kit`，同仓 18 个技能：deslop、control-ui、control-cli、verify-this、loop-on-ci、fix-ci、fix-merge-conflicts、get-pr-comments、make-pr-easy-to-review、new-branch-and-pr、pr-review-canvas、review-and-ship、run-smoke-tests、thermo-nuclear-code-quality-review、check-compiler-errors、weekly-review、what-did-i-get-done、workflow-from-chats。poteto-mode 在提交前调的 `/deslop`、评审 UI 改动时调的 `control-ui` / `control-cli` 都不在 pstack 里，没装会落空。

### C. 验证闭环：无证不合

#### 1. 先把完成条件写出来

guide-06 原话："'It compiles' is not evidence." 开头就说清什么算完成，例如：`/poteto-mode add json output to this command. text output stays byte-identical, the json parses, both run against the sample project. show me the evidence.` 检查方式要匹配改动：CLI 跑真命令；UI 在跑着的应用里走一遍流程（visual parity 对冻结基线 diff 截图）；解析器/迁移回放保存的输入；性能看前后 profile；存储读回写入值。要可检查的证据物（先失败后通过的测试、前后对比视频、trace、截图）；跑不了的检查就回 "inconclusive"。

#### 2. 给主项目生成验证技能

`/create-verification-skill`（或 `/poteto-mode create a verification skill for this repo`）只读仓库自己回答：用户会碰什么、应用本地怎么起、能拿什么驱动（先用已有 harness，否则浏览器 + CDP、PTY 或纯 HTTP）、什么证据能证明行为、能不能两个实例并行。产出 `.cursor/skills/verify-<app>/`：`SKILL.md` 含 Launch / Doctor / Drive / Evidence / Cleanup + Helpers，另有 `features/` 功能地图。交付前生成器会把这份技能端到端证明一次：启动 → doctor → 驱动一个功能 → 取证 → 清理 → 确认证据在清理后还在。"If that proof fails, don't use the output." 验证技能是基础设施，提交进仓库。

#### 3. 验证技能的形状（verify-atlas 示例）

`poteto/verification-skill-example` 是虚构产品，只示范形状：

- 一个驱动命令 `control-<app>`：Inspection（info/snapshot/screenshot/components）、Navigation、Interaction（click/type/press/eval…）、Performance（trace/profile/record/perf-metrics/wait-settle）、Streaming（console/network-log）、Health（doctor/cleanup/watch）；`--checkout` 给并行实例隔离端口与用户目录；"Run `doctor` first when anything looks off"。
- Proof bar：不要「打开看一眼」的截图；只走用户可见的 UI；每个可达入口、模式、开关变体、成功/取消/错误/空/持久化路径都走一遍；同一段录制里能看到触发动作和稳定的终态；验证副作用（DOM 属性、剪贴板、网络/RPC 日志、文件内容、刷新往返）；用 wait-settle 不用固定 sleep；优先 ARIA / `data-component` / `data-action-id` 选择器。
- `references/features/` 每个功能一篇，固定四个二级标题：Sub-features、How to get to it (user POV)、Driving it with control-<app>、Gotchas。README 解释为什么不用 wiki：有范围、可执行、可扫一遍、当代码维护。广扫时按 README 从上往下走，再走 multi-surface-journeys。

#### 4. 维护与形式化

`/maintain-verification-skill`：每个功能一个只读源码读者并行看 + 一次实跑，结论 `clean` / `changed`（只改验证技能目录的一个 PR）/ `blocked`；从不改产品代码。`/create-formal-verification-skill` 为并发、重试、状态机、解析器挑一个最强性质（默认 TLA+ 查时序，全输入类用代码验证器），先在坏变体上让性质失败一次再写技能；`/maintain-formal-verification-skill` 合并重构后维护；`/statechart` 从 TLA+ 模型生成 Mermaid 状态图。

#### 5. 量化、找茬与留痕

- 性能数字先 `/benchmark-checklist`（7 个问题：限速因素是什么且为何没翻倍；每个环节都调到生产水准；是否突破物理极限；有没有报错或错误输出；交替跑多次的中位数与区间；端到端是否走用户路径；计时区间有没有把活算进去）→ 给结论不是给感觉。
- 冒烟与 UI 驱动：cursor-team-kit 的 `/run-smoke-tests`（Playwright）、`/control-ui`、`/control-cli`；属性测试用 Bombadil。
- `/interrogate`：不同模型试着打破 diff，只留被一次运行证明的发现；`/no-comments` 清噪音注释；提交前 `/deslop`。
- `/show-me-your-work`：写决策轨迹 TSV（`decisions.tsv` 或 `.audit/<task-slug>.tsv`），每行 时间、阶段、决定、理由、证据指针、结果；默认只留本地；会起一个不同模型家族的评审者；回复以 Attention 段结尾。长时间没人看的任务都该开。

### D. 把犯过的错变成永久规则

网传的四步「修复 Bug → 删除错误示例 → 写入规则 → 防止再次发生」在 pstack 里的对应物：

1. **原则 encode-lessons-in-structure**（原文）："Apply when you catch yourself writing the same instruction a second time, or notice a recurring correction. Encode the rule as a lint, metadata flag, runtime check, or script instead of more text." 需要判断、编码不了的，才把指令写得更醒目并附一个失败示例；"Corollary: If the fix is structural, only use the structural fix. The instruction is the symptom."
2. **`/correct <错误类别>`**：挖历史找错误类别，每个在能生效的最高层修（架构 → 类型 / lint / CI → 测试，文档最后），并维护「每条规则 ↔ 由什么强制执行」的对照表。示例：`/correct agents keep adding new config flags without registering them in the schema` —— 结果落在仓库里（架构/类型/lint/测试），下一个 Agent 犯不了同样的错。「在聊天里纠正一次只帮了这一次运行；`/correct` 修的是仓库，后来的运行都不再犯」（guide-10 原话意）。
3. **`/no-prose`**：盘点 docs / rules / skills，把能强制的主张换成代码、类型、lint 或测试，删死文档，剩下的文字要过盲测（blind ablation）才留。
4. **原则 fix-root-causes / prove-it-works**：修根因；验证直接检查真东西，"Proxies (file mtimes, self-reports, cached output, 'it compiles') do not count."

**brainmaxxing（写不进静态规则的经验 → 持久记忆）**：`poteto/brainmaxxing`，README 自述 "Stupid simple persistent memory for Claude Code. A markdown vault that your agent reads at session start and writes to when it learns something. It's also an Obsidian vault"。装法：对 Claude Code 说 "Install brainmaxxing from https://github.com/poteto/brainmaxxing into this project"，四步：把 `brain/` 拷到项目根、把 `.agents/skills/`（brain、reflect、ruminate、meditate、plan、review）拷进去、把 `.claude/hooks/` 拷进去并合并 hook 配置到 `.claude/settings.json`、把 CLAUDE.md 里的 brain 说明追加到项目 CLAUDE.md。两个 hook：启动时注入 brain 索引、文件变动时重建索引。学习循环：`reflect`（会话后）→ `ruminate`（翻历史会话找 reflect 漏掉的模式）→ `meditate`（审计、修剪、提议改进 skill）；自带 16 条工程原则起步内容。README："`/reflect` alone gets you most of the value."

> 与本库的关系：本库的共享记忆（facts / skills / guidance / decisions 四层 + signals → proposals 流程）与 brainmaxxing 同构，相当于已经把 `brain/` 换成了 Obsidian 真库、把 reflect/meditate 换成了 curator 流程。差别是 brainmaxxing 由 Agent 在项目内自己写回；本库只写 proposals，canonical 要人批。

### E. 夜班模式

**网传公开的指令**（逐字，pstack README 的 overnight run 示例）：

```text
/poteto-mode i'm going to bed. land the stack even if ci flakes. i want everything merged by morning.
```

**guide-07 的过夜契约**：一句话里要有 目标、完成条件、权限、逃生口。原文示例：

```text
/poteto-mode im going to bed. migrate every caller to the new parser in a fresh worktree off <base>. done means zero old callers, all parser fixtures pass, old api deleted. keep a decision log. don't ask me before committing. /loop until done. if you're truly stuck after a few hours, stop and write up why.
```

逐句拆：「im going to bed」是会话级覆盖；「done means …」把目标变成可运行的检查；新 worktree 隔离；「don't ask me before committing」预先给了权限；`/loop` 是 Cursor 内置的唤醒机制（不是 pstack 的 skill），autonomous-run playbook 在事件或心跳时重查完成条件；「if you're truly stuck … stop and write up why」是逃生口。guide-07 也强调了坑："a duration is not a finish condition."（「跑 3 小时」不是完成条件）。

**开循环前先赢信任**：guide-07 的四个前提 —— 这类任务你亲手做过一次或看过 Agent 做一次，知道好的样子；Agent 有你也会用的工具和信号（验证技能、profiler、日志）；每个阶段都能证明自己的工作、都能叫停整条线；你读过几份记录，并把反复出现的失败变成了工具、技能或检查。"Make the loop autonomous only after all four hold. Until then, run it while you watch."

**循环本体**：查完成条件 → 最小合理改动 → 对真东西验证 → 有进展就提交，没进展就丢弃 → 记一行决策 → 重复。中断时 pause-safely playbook 会提交 WIP 检查点 + 恢复说明，session pickup 接手。

**多 PR 的夜班：autopilot-full / autopilot-stack**

- autopilot-full 原话："You own the verdicts, never the PRs. One owner carries each PR from build to merge, and nothing merges until your swarm, which never wrote the code, has proven the code that lands." 具体：操作者的门禁优先；一个 PR 一个 owner（Cursor 云 Agent），尽早开 PR，过完 deslop + `/no-comments` 才算 code-ready，rebase 到 trunk 后报 code-ready head；owners 并行、各自从 trunk 拉、不堆叠；code-ready 时 swarm 验证一次，只有新行为/重新设计/大 diff 才再验，rebase 或小修只派单个验证者，纯文字改动不验；"The owner merges only what you verified, tested on the trunk it lands on. Green CI alone never authorizes a merge."；任何放松门禁的改动要验证者证明 + 重新会签；操作者说停立刻停。
- 示例 prompt：`/poteto-mode full autopilot on this queue. each item is independent. i want them merged by morning.`；不合并的版本：`/poteto-mode autopilot these five changes, but don't merge. i'll land them in the morning.`
- shipping 的原则："the agent that judges a change is never the one that wrote it"。

**三条安全边界**（仅见网传文，仓库里没有逐字原文；对应原则见核查表）：

- 登录和支付功能必须经过人工批准。
- 一个 Bug 只允许提交一个 PR。
- 没有录屏验证，绝对不能合并。

仓库里实际能引用的原文边界是：poteto-mode「Always pause for irreversible writes: force-push to shared branches, deploys, data deletion, customer messages.」；never-block-on-the-human「Irreversible actions (force-push, delete production data, send external messages) still require confirmation.」「Proceed, then present. Do the work, show the result. Don't ask 'should I do X?' Do X, explain why.」；autopilot-full「Green CI alone never authorizes a merge.」；prove-it-works「Verify every output by checking the real thing directly… Proxies … do not count.」。建议把网传三条照抄进自己的仓库规则文件或 CI 门禁（例如登录/支付路径设 CODEOWNERS + 人工审批；PR 模板写一 bug 一 PR；合并条件绑定 verify 技能的录屏/证据产物），否则只是聊天里的一句话，下一次不会生效。

### F. 落到本机 Orca 的对照

| poteto 概念 | 本机 Orca 现状 | 差距 |
| --- | --- | --- |
| 不写代码的主管（noodle scheduler） | Chief：协调型 bot，仓库代码活派给 worker，不亲自改代码 | 没有 backlog → orders 的自动编排，目前靠人在聊天里下目标 |
| 专职 Bot（反馈 / 开发 / 验证 / 清理） | FullStack 工程师、Test&Verifier、Architect、PM&Design、PR 评审、Bug 调查、运维、Support Team | 路由靠 Chief 判断；没有「清理 bot」 |
| 隔离 worktree 执行 + 串行合并队列 | `orca orchestration worker-start --worktree new-child`、Orca worktree | 没有 stage 状态机与串行 merge queue |
| pstack 技能约束 | `~/.agents/skills/` 技能库、CLAUDE.md 规则、vault 共享记忆 | 核查时 Claude Code 插件缓存已有 pstack 0.15.51（60 个 skill），但 `~/.claude/rules/pstack-models.md` 不存在，setup 还没跑；各主项目没有 `verify-*` 技能 |
| verification skill | Test&Verifier bot | 没有项目级的 `verify-<app>` 可运行脚本和功能地图 |
| brainmaxxing | vault `00_底座/记忆工厂/`（facts / skills / guidance / decisions）+ signals / proposals + 各 bot MEMORY.md | 已有，理念一致；本库更严，canonical 要人批 |
| 夜班 autopilot | Orca automations、waits、items；PR 由 worker 负责到 merge-ready | 没有「独立验证 swarm + 合并授权」的自动合并，也建议先不要有 |

**落地顺序（三阶段）**

1. **零成本先借（不装任何东西）**：把四问验证模板（用户能做什么、怎么到达、拿什么驱动、哪里常骗人）和 verify-atlas 的 Proof bar 用来给一个主项目写 `verify` 技能；把反复出现的纠正按 `/correct` 的思路写到能生效的最高层（lint / 测试 / CI / 规则文件），而不是再加一段提示词。
2. **装 pstack 试体感**：本机 Claude Code 已有 pstack 0.15.51，下一步 `/pstack:setup-pstack` 选预算；挑一两个非仓库任务或小仓库任务用 `/pstack:poteto-mode` 跑，先看 `/show-me-your-work` 的轨迹再决定要不要扩大。
3. **最后才谈 noodle 与夜班**：从 `supervised` 开始、`max_concurrency` 1–2；合并必须人批或独立验证者放行；生产部署、数据库迁移、安全敏感、登录支付相关改动永远留在 `manual`。

## 坑

以下来自官方 guide 的 pitfalls 段与本次核查实测。

| 现象 | 原因 | 处置 |
| --- | --- | --- |
| Claude Code 里 `/poteto-mode` 找不到 | CC 插件命令带前缀 | 用 `/pstack:poteto-mode`、`/pstack:setup-pstack` |
| 装了 pstack 但版本旧 | CC 对第三方 marketplace 默认关自动更新 | `/plugin` → marketplaces → cursor-plugins 开 auto-update，或 `claude plugin update pstack@cursor-plugins` |
| `/deslop`、control-ui、control-cli 找不到 | 不在 pstack 里 | 装同仓 cursor-team-kit：`/add-plugin cursor-team-kit` |
| 把 `auto` 当模型名填进角色表 | `auto` / `inherit-parent` 表示省略 model 字段、继承父对话，不是模型 slug | 角色表填具体 slug 或留 `auto` |
| noodle 一开就烧钱 | `max_concurrency` 默认 4，每个 stage 一个 Agent，pstack 默认档位又高 | 先 `supervised`，并发调 1–2，预算降档 |
| 并行 Agent 互相覆盖 | 共用一个 worktree | 每次尝试独立 worktree（noodle worktree 或 Cursor 云 Agent） |
| 夜里产出大量没验证的代码 | 没先建验证技能就开循环 | 先让 verification skill 端到端证明一次，再开 `/loop` |
| 按 playbook 跑却跳步 | 在 prompt 里列举 skill 名会打乱 playbook 步骤 | 只说目标与约束；想覆盖默认行为才点名 skill |
| 在 prompt 里先讲自己的归因 | 会把 Agent 带偏 | 让它先复述问题，再给理论 |
| 用抽象计划做对抗式评审 | 没有代码的计划评审出的风险多半不会发生 | 用原型把开放问题跑实 |
| 收到绿 CI 就以为能合 | 构建只证明能编译 | 等独立验证；autopilot-full：绿 CI 不授权合并 |
| 在聊天里反复纠正同一个错 | 纠正只帮这次运行 | 用 `/correct` 落到仓库里 |
| `/arena` 当覆盖面测试用 | arena 是同一 brief 重复跑再嫁接最优片段 | 要覆盖用 `/swarm` 切分 |
| 照搬 INSTALL 的模型 id | `claude-opus-4-6`、`gpt-5.4` 是示例值 | 按当下可用模型改 `.noodle.toml` |
| 装了 `poteto/plugins` 发现少 skill | 那是 v0.9.0 旧副本（34 个） | 从 `cursor/plugins` 装（60 个） |
| 以为 `/make-bot-ui` 能唤醒 Orca bot | 它只给 Cursor 的 webhook routine 做页面，sender key 留服务器、Tailscale 暴露 | Orca 里用 automations / items / 消息 |
| 本机 pstack 已装但 setup 没跑 | 核查时 `~/.claude/rules/pstack-models.md` 不存在 | 先 `/pstack:setup-pstack`，再新开对话 |
| 直接以 `auto` 模式起步 | 全自动合并，适合测试覆盖好的项目 | 先 `supervised` 跑顺再考虑 |
| 照抄网传的「五状态」「三条边界」当官方规范 | 这些没有仓库原文 | 当借来的经验，写进自己的规则文件或 CI 才生效 |

## 验证

- 2026-12-30 用 `gh api repos/<owner>/<repo>` 核对 8 个仓库的 ★、license、pushed_at、description；`gh api repos/poteto/verific` 返回 404。
- `gh api repos/cursor/plugins/contents/pstack/.cursor-plugin/plugin.json`：name `pstack`，version `0.15.51`，author Lauren Tan；`pstack/skills/` 60 项（`principle-*` 24 + 其它 36）；`poteto-mode` playbooks 目录 22 个文件；`cursor-team-kit/skills/` 18 项；`poteto/verification-skill-example` 37 个 blob（README + SKILL.md + references/features 34 篇 + 功能 README）；noodle 自带 29 个 skill；旧 `poteto/plugins` 的 pstack v0.9.0 为 34 个 skill。
- 通读原文：noodle README / INSTALL.md / configuration / glossary / modes / scheduling、pstack 官方 README、guide-01、guide-06、guide-07、guide-10、poteto-mode SKILL.md、principle never-block-on-the-human / encode-lessons-in-structure / prove-it-works、autopilot-full playbook、how README、brainmaxxing README、verification-skill-example README 与 verify-atlas SKILL.md、bombadil README、cursor-team-kit README、make-bot-ui SKILL.md 开头。
- 本机核查（2026-12-30）：`noodle --version` → `v0.1.5`（`~/.local/bin/noodle`，`noodle --help` 列出 start / status / worktree / skills / schema / event / reset 等子命令，`brew list noodle` 无此 keg）；Claude Code 已装 `pstack@cursor-plugins` 0.15.51（`~/.claude/plugins/cache/cursor-plugins/pstack/0.15.51/skills` 60 项，用户级）；`~/.claude/rules/pstack-models.md` 不存在；未检到任何 `.noodle.toml` 或 `.noodle/` 运行状态。
- 未做：未实跑 `noodle start`、`/pstack:setup-pstack`、`/poteto-mode` 与任何 verification skill；网传数据、原帖（x.com 返回 HTTP 402，链接截断）未核实。

## 来源

- 原始出处（网传文）：用户 2026-12-30 粘贴的 @0xCodez 转述帖，文内原帖链接 `x.com/0xCodez/status` 截断且 402 未能打开
- noodle：https://github.com/poteto/noodle ；INSTALL https://github.com/poteto/noodle/blob/main/INSTALL.md ；文档 https://noodle-run.github.io/noodle/ ；配置参考 https://poteto.github.io/noodle/reference/configuration
- pstack：https://github.com/cursor/plugins/tree/main/pstack ；指南 https://github.com/cursor/plugins/tree/main/pstack/docs/guide ；cursor-team-kit https://github.com/cursor/plugins/tree/main/cursor-team-kit
- 其它仓库：https://github.com/poteto/how ；https://github.com/poteto/brainmaxxing ；https://github.com/poteto/verification-skill-example ；https://github.com/poteto/plugins （旧）；https://github.com/microsoft/playwright ；https://github.com/antithesishq/bombadil ；文档 https://antithesishq.github.io/bombadil/
- 整理日期：2026-12-30；单源未核实部分见 [[poteto软件工厂网传说法核查表]]

## 相关

- [[软件工厂专区]] —— 本专区的入口与一页总览
- [[poteto软件工厂网传说法核查表]] —— 网传文每条说法的核对结果
- [[无人值守AI自动化开发专区]] —— 另一套已跑通的无人值守流水线（TAPD 到上线验证），可对照「三个人工门禁」「L1 到 L4 完成标准」
- [[CodeRabbit AI驱动的代码审查平台]] —— 对应「PR 堆积、审核不过来」瓶颈的另一条路
- [[Devin 首个全自主的AI软件工程师智能体]] —— 单 Agent 全自主与多 Agent 分工的对照
