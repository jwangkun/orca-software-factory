# Orca 软件工厂

面向**企业级人与 Agent 复杂协作**的自动化软件工厂：把跨角色、跨系统、跨团队的工作，拆成「分派 → 隔离实现 → 独立验证 → 串行合并 → 回写 → 纠正」的可验收闭环；同时提供一套可直接安装到 Bot 的提示词与适配器底座。

它同时处理三种协作，而不是「一个人指挥一群 Bot」：

- **人与人**：产品、架构、研发、测试、运维、业务方与审批人的分工、需求澄清、审批路由与冲突裁决；
- **人与 Agent**：多个人类角色共用 Chief 单一编排面，按职责输入约束、查看进度与处理待决项；
- **多人与多 Agent**：按复杂度分流角色、隔离并行执行、独立验证、串行合并，全部决策进审计轨迹。

- **核心原则**：无证不合；可观测完成标准；实现者与验证者分离；按复杂度拉角色；同一类纠正第二次出现必须固化为结构或闸门。
- **适配范围**：任务源（TAPD / GitHub Issues / Jira / Linear / GitLab Issues / 本地队列）、代码仓（GitHub / GitLab / 通用 Git，含私有仓库与自建实例）、通知（聚合云推 / 飞书 / Slack / 企业微信 / 豆包 / 本地日志）、部署与漂移对账。
- **开源边界**：只收录工程协议、提示词、适配器与结构规则，不含个人画像与上下文；不含内容创作、商机情报角色。

---

## 目录

- [1. 系统架构](#1-系统架构)
- [2. 业务流程](#2-业务流程)
- [3. 怎么使用](#3-怎么使用)
- [4. 每个 Bot 怎么交互](#4-每个-bot-怎么交互)
- [5. 权限表与质量闸门](#5-权限表与质量闸门)
- [6. 提示词与卡片资产](#6-提示词与卡片资产)
- [7. 模板与自检](#7-模板与自检)

---

## 1. 系统架构

从上到下分为五层，每层只跟相邻的层通过明确契约通信。

```mermaid
flowchart TB
  subgraph IN["入口层 · 任务与事件 / adapters/tasks"]
    SRC["TAPD · GitHub Issues · Jira · Linear · GitLab Issues · 本地队列 · 人工分派卡"]
  end

  subgraph SCHED["调度入口"]
    LOOP["定时轮询 run-autodev.sh<br/>文件锁防重入 · 429 退避 · 断点续跑"]
    CHIEF["Chief · 唯一编排者与串行合并入口<br/>不写业务代码 · 不判独立验证"]
  end

  subgraph LEDGER["两本账（仅 Chief 权威写入）"]
    Q["queue.json · 任务间 9 态机"]
    W["workflow-state.json · 任务内阶段与审计"]
  end

  subgraph EXEC["执行层 · 隔离 worktree / 白名单写入"]
    PM["PM&Design · 需求转 spec"]
    ARCH["Architect · 方案与边界"]
    DEV["FullStack 工程师 · 实现"]
    BUG["Bug 调查 · 复现与根因"]
    OPS["运维管家 · 部署与漂移 · 录屏取证"]
  end

  subgraph GATE["验证与证据层 · 无证不合"]
    TV["Test&Verifier · verify-app 真用户路径"]
    PR["PR 评审 · 独立复核"]
    ART["artifacts/verify-date/<br/>截图 · 录屏 · 响应体 · 日志 · sha256"]
  end

  subgraph HOST["代码仓与部署 / adapters/codehosts, deploy"]
    GIT["GitHub · GitLab · 通用 Git<br/>公开 + 私有仓库 / 自建实例"]
    DEP["漂移对账 · 线上真 200 校验"]
  end

  subgraph MEM["记忆与结构固化层"]
    SIG["signal → proposal → review → canonical"]
    FIX["Correct 阶梯<br/>结构 > lint/CI > 行为测试 > 文档"]
  end

  OUT["通知 / adapters/notify<br/>聚合云推 · 飞书 · Slack · 企业微信 · 豆包（纯文本）"]

  SRC --> LOOP --> CHIEF
  CHIEF <--> Q
  CHIEF <--> W
  CHIEF --> PM --> ARCH --> DEV
  CHIEF --> BUG
  CHIEF --> OPS
  DEV --> TV --> ART
  TV --> PR
  OPS --> DEP
  OPS --> ART
  ART --> CHIEF
  PR --> CHIEF
  CHIEF --> GIT
  CHIEF --> OUT
  CHIEF --> SIG --> FIX
  FIX -. "新闸门" .-> GATE
  CHIEF -- "L1→L4 齐备：ff-only 合并 + 回写" --> SRC
```

**入口层（任务与事件）**  
所有工作从这里进来：第三方项目管理系统（TAPD、GitHub Issues、Jira、Linear、GitLab Issues）、本地 JSONL 队列、Slack/IM 消息，以及团队里不同人类角色（产品、研发、测试、运维、业务方、审批人）提交的需求、缺陷、约束与裁决。`adapters/tasks/` 为每个来源实现同一组命令：`list / show / claim / comment / update / whoami`，统一输出 JSON，认证凭据只走环境变量或 `chmod 600` 的私有配置。

**编排层（Chief）**  
Chief 是**多个人类角色共用的唯一编排面**、唯一的协调者与串行合并入口，不写业务代码，也不判独立验证。它读待办、去重、做 Phase 0 复杂度分流、写分派卡（目标、L1–L4 完成判据、权限三栏、证据落点）、按档位派发隔离 worker、维护队列账与阶段账、汇总进度与待决选项、按队列串行合并、回写来源系统并触发通知。

**执行层（专职 Bot 与隔离工作区）**  
每个任务在独立 worktree 或独立输出路径运行；子代理只能改分派卡白名单内的文件，不得 commit / push、不得操作工单系统、不得改队列账。开发角色包括实现、架构、需求与方案、缺陷定位、运维与证据录制、独立验证与复核、分发初筛。

**验证与证据层（硬闸门）**  
「能编译」「单测绿」不算完成。项目仓需有 `verify-<app>` 验证技能与 3–5 个用户可见特性地图，按 Launch / Doctor / Drive / Evidence / Cleanup / Helpers 六节驱动真实用户路径，产出截图、录屏、响应体、日志与 sha256 清单，落 `artifacts/verify-<date>/`。由非实现者复核并回报 `PASS / ISSUES / BLOCKED` + 证据路径 + 复跑命令。

**记忆与结构固化层**  
执行中的缺口、矛盾与摩擦只追加 `signal`，由 Chief 整理为 `proposal`，库主审批后进入 canonical；提议者不自审。同一类纠正出现第二次，按「结构消除 > lint/CI 闸门 > 行为测试 > 文档提示」选最高可行层，新闸门须在真实历史错误上验证「当时会失败」。

**适配器支撑**

| 类别 | 位置 | 覆盖 |
|---|---|---|
| 任务源 | `adapters/tasks/` | TAPD、GitHub Issues、Linear、Jira、GitLab Issues、本地队列 |
| 代码仓 | `adapters/codehosts/` | GitHub（公开/私有）、GitLab（公开/私有/自建）、通用 Git |
| 通知 | `adapters/notify/` | 聚合云推、飞书、Slack、企业微信、豆包、stdout |
| 部署与漂移 | `adapters/deploy/`、`adapters/hooks/` | 漂移对账、线上 200 校验、post-merge 钩子 |
| 证据 | `adapters/lib/evidence.sh` | 证据落盘与 sha256 manifest |

**两本账**：`queue.json` 管任务间状态与跨轮恢复（9 态机）；`artifacts/<task_slug>/workflow-state.json` 管任务内阶段交接与审计（v1.3）。所有状态变更只由编排层权威写入，避免多 Agent 踩踏。

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> implementing: 认领 + 先留认领评论
  implementing --> waiting_clarification: 需求不清，回退发起人
  waiting_clarification --> implementing: 澄清 ≤2 次
  waiting_clarification --> failed: 超 2 次挂起
  implementing --> building: 隔离 worktree 提交
  building --> deploying: 构建/单测通过
  building --> failed: 重试耗尽
  deploying --> verifying: 部署完成
  deploying --> failed: 硬失败
  verifying --> implementing: ISSUES，退回修复 ≤3 次
  verifying --> failed: BLOCKED
  verifying --> waiting_confirmation: PASS 且需库主批准
  waiting_confirmation --> done: 批准 → ff-only 合并 → L4 回写通知
  waiting_confirmation --> implementing: 打回
  implementing --> failed: 硬失败
  failed --> queued: 人工恢复
  done --> [*]
```

**L1–L4 完成标准**（四项齐备才写 `queue=done`）

| 级别 | 完成判据 | 证据 | 由谁确认 |
|---|---|---|---|
| **L1 代码完成** | 实现完成，构建 / 单测通过 | 构建日志、测试输出、commit | 实现者自检 |
| **L2 合并** | `ff-only` 合入主分支并推送，无 force | 合并后 commit、全量闸门结果 | 协调者（需批准时先过库主） |
| **L3 部署与线上验证** | 部署与漂移对账完成，线上真 200（跟随重定向，301/302/308 不算成功），本地 build ≠ 已发版 | `artifacts/verify-<date>/` 截图/录屏/响应体/日志 + sha256 | 独立验证者（非实现者） |
| **L4 回写与通知** | 工单状态 resolved + 完成评论，通知按通道能力发出 | 工单评论链接、通知回执/日志 | 协调者 |

**两类运行模式**：
- *交互式*：一张分派卡驱动一次多角色交付；
- *无人值守*：定时轮询 + 文件锁防重入 + 429 限流退避（60/120/240s，最多 3 次）+ 断点续跑 + 需求不清回退给发起人（最多 2 次）+ 漂移兜底对账 + 失败通知。每轮只推进一个任务，日志保留 30 天。

---

## 2. 业务流程

按顺序执行，每步都有出口条件；不满足就停下或退回，不跨步推进。

```mermaid
flowchart TD
  S1["1 入口与建队<br/>三角色分离 · 适配器演练"]
  S2["2 取单与认领<br/>list 去重 → queue=implementing → 先留认领评论"]
  D1{"3 需求判读<br/>描述 / 验收 / 复现齐备？"}
  CLAR["回退发起人 · waiting_clarification<br/>澄清评论，最多 2 次"]
  S4["4 Frame · 写分派卡<br/>目标 · L1–L4 判据 · 权限三栏 · 证据落点"]
  S5["5 Fan out · 隔离实现（L1）<br/>派工单 + 文件白名单 · 不 commit/push"]
  S6["6 Verify · 独立验证（L3）<br/>verify-app 真用户路径 · 线上真 200 · 证据落盘"]
  D2{"PASS？"}
  FIX["ISSUES / BLOCKED<br/>退回修复，≤3 次"]
  S7["7 Merge · 串行合并（L2）<br/>合并前重验 → ff-only → 全量闸门"]
  GATE{"需库主确认？"}
  WAIT["waiting_confirmation<br/>等待批准后继续"]
  S8["8 Writeback · 回写与通知（L4）<br/>resolved + 评论 + 通道通知"]
  S9["9 Correct · 复盘固化<br/>结构 > lint/CI > 测试 > 文档<br/>或 signal → proposal → review → canonical"]
  HARD["硬失败 · 通知人且不自动重试"]

  S1 --> S2 --> D1
  D1 -- "否" --> CLAR
  CLAR -- "≤2 次继续澄清" --> D1
  CLAR -- "超 2 次挂起" --> HARD
  D1 -- "是" --> S4 --> S5 --> S6 --> D2
  D2 -- "否" --> FIX --> S5
  D2 -- "是" --> S7 --> GATE
  GATE -- "是" --> WAIT --> S7
  GATE -- "否" --> S8 --> S9
  S9 -. "新闸门回灌验证层" .-> S6
```

**复杂度分流（Phase 0，先判再拉人）** — 不让所有需求上来都走全套角色。Chief 在写分派卡之前，按**改动量、影响模块数、风险等级**判 `size_class`，只拉这一档需要的 Bot。

```mermaid
flowchart LR
  P0["Phase 0<br/>改动量 · 影响模块 · 风险"]
  D{"size_class"}
  S["small · SOLO 旁路<br/>Chief + 实现者 + Test&Verifier<br/>≤5 文件；不拉 PM / Architect / PR 评审"]
  M["medium · multi<br/>PM + Architect + 实现 + 独立验证 + PR 评审"]
  L["large · multi + 强门禁<br/>全角色 + 运维管家 + 库主审批 + decisions.tsv"]
  OV["SOLO_overflow<br/>回滚改动 → 强制重判 medium / large"]
  P0 --> D
  D -- "≤5 文件 · 局部 · 可回滚" --> S
  D -- "6–15 文件 · 单服务联动" --> M
  D -- "跨模块 / schema / 权限 / 拿不准" --> L
  S -- "超 5 文件 / 自检失败 ≥2 / 影响面扩大" --> OV --> P0
```

| 维度 | `small`（SOLO） | `medium`（multi） | `large`（multi + 强门禁） |
|---|---|---|---|
| 预期改动文件 | ≤5 个且均为局部改动 | 通常 6–15 个，跨少量目录 | 跨多个模块/服务，或改动面难以预估 |
| 影响面 | 单页文案、样式、局部逻辑、明确 Bug | 单服务多文件、需联动测试 | 接口协议、数据库 schema、公共组件、权限或跨服务 |
| 风险 | 可快速回滚、无数据影响 | 有回归面，需审查与集成测试 | 高风险，需迁移方案、灰度或人工确认 |
| 拉起角色 | Chief + FullStack（solo）+ Test&Verifier | + PM&Design + Architect + PR 评审 | 全角色 + 运维管家 + 库主审批节点 |

**保守规则**：拿不准就判大；涉及登录、支付、数据迁移、权限、对外接口的一律不得判 `small`。`small` 只收敛角色与验证范围，**独立验证不降级**——实现者仍不判自己通过。溢出时回滚业务代码、写 `SOLO_overflow`、由 Chief 强制重判。

1. **入口与建队** — 确认最小三角色（协调者 / 实现者 / 独立验证者）分离；确认任务源与代码仓适配器可用（`ORCA_ADAPTER_DRY_RUN=1` 先演练）。
2. **取单与认领** — 适配器 `list` 拉取指派给我的未终结条目，与 `queue.json` 去重；被他人认领的跳过。选队首，写 `implementing`，**先留认领评论**（「已认领 + 打算怎么做」），再动手。
3. **需求判读** — 描述不清、缺验收标准或复现步骤时，不猜测：回退给发起人并加澄清评论，状态置 `waiting_clarification`，最多询问 2 次，之后挂起并通知人工。
4. **Frame（写分派卡）** — 先由 Chief 做 Phase 0 判 `size_class` 并按档位拉角色，再填实目标、L1–L4 完成判据、权限三栏、证据落点、写路径隔离、回报格式；`medium/large` 先由方案角色定边界，`small` 不进入需求澄清与方案阶段。
5. **Fan out（隔离实现）** — 协调者用派工单把实现交给 worker，限定文件白名单；worker 只产出代码改动与「改了哪些文件 / 如何验证 / 风险」的紧凑报告，不碰主分支、不写对外状态。
6. **Verify（独立验证）** — 实现者提交后，由非实现者按 `verify-<app>` 驱动真实用户路径留证；线上验证跟随重定向至最终 200，确认前端静态目录或容器确实已更新（本地 build ≠ 已发版）；有漂移先补齐。返回 `PASS / ISSUES / BLOCKED` + 证据路径 + 复跑命令，失败退回第 5 步（修复循环 ≤3 次）。
7. **Merge（串行合并）** — 协调者按队列一次只落一个 worktree：合并前重跑验证 → `ff-only` 合入主分支 → 合并后跑全量闸门 → 下一个。冲突停下判断，绝不 force push；需库主确认的步骤不先做后报。
8. **Writeback（回写与通知）** — 工单 `update` 置 resolved（Bug 带 `resolution=fixed`）+ `comment` 补全「实际怎么做的、commit、部署与验证证据」；按通知能力选通道发消息；无待办时静默。
9. **Correct（复盘固化）** — 同类纠正第二次出现，落到结构/lint/CI/测试，而不是再写一段提示；无法静态化的经验走 signal → proposal → review → canonical。

**异常处置**：构建/部署/接口失败重试 1 次，push 被拒拉取对齐重试 ≤3 次；凭据失效、Docker 反复起不来、需求歧义、破坏性或外向性操作属硬失败，通知人且不自动重试。Docker 不可用时记 `L3=conditional`，不得自动写 `done`。

---

## 3. 怎么使用

### 3.1 安装底座

```bash
git clone https://github.com/jwangkun/orca-software-factory.git
cd orca-software-factory

./scripts/verify-repo.sh          # 完整性、分配、权限分离、敏感信息校验
./scripts/install-skills.sh --check
./scripts/install-skills.sh      # 安装到 ~/.orca/bots/<bot>/skills/ 与 ~/.claude/skills/orca-software-factory/
```

### 3.2 配置适配器（按需启用）

```bash
# 1) 任务源（选一个或几个）
export TAPD_WORKSPACE_ID=<your-workspace>          # 另需 ~/.tapd.json {"access_token":"..."} chmod 600
export GH_REPO=owner/repo                          # 另需 gh auth login 或 GITHUB_TOKEN
export LINEAR_API_KEY=<key>                        # Linear
export JIRA_URL=https://yourorg.atlassian.net JIRA_EMAIL=you JIRA_API_TOKEN=<token>   # Jira
export GITLAB_URL=https://gitlab.example.com GITLAB_TOKEN=<pat> GITLAB_PROJECT=<id>     # GitLab（自建同此）

# 2) 代码仓（含私有）
export ORCA_REPO_DIR=/path/to/repo ORCA_BASE_BRANCH=main
# GitHub 私有：gh auth login 或 git 凭据；GitLab 私有：GITLAB_TOKEN / deploy token / SSH key

# 3) 通知
export NOTIFY_CHANNEL=stdout                       # 或 juhe / feishu / slack / wecom / doubao

# 4) 部署漂移
cp templates/deploy.spec.json ./deploy.spec.json   # 按项目修改模块与验证 URL

# 演练（只打印命令，不产生副作用）
ORCA_ADAPTER_DRY_RUN=1 ./adapters/tasks/github-issues.sh list
ORCA_ADAPTER_DRY_RUN=1 ./adapters/codehosts/github.sh status
./adapters/notify/notify.sh --list
```

通知能力校验（不做静默降级）：

```bash
./adapters/notify/notify.sh --supports doubao video   # 退出码 1：豆包不支持视频
# 视频证据留在 artifacts/verify-<date>/，通知只发文本摘要 + 证据路径/链接
```

**适配器能力速查**

| 通知通道 | 支持载荷 | 拒绝载荷 | 备注 |
|---|---|---|---|
| `juhe` | text · markdown · html · json | video · image | 每小时 ≤50 |
| `feishu` | text · markdown · card | video | 自定义机器人 webhook |
| `slack` | text · markdown · blocks | video | Incoming Webhook |
| `wecom` | text · markdown | video | 企业微信机器人 |
| `doubao` | text | video · image · file · card · markdown | 只发文本摘要 + 证据链接 |
| `stdout` | text · markdown | — | 本地日志 / 演练 |

| 平台 | 任务源适配器 | 代码仓适配器（含私有） | 认证 |
|---|---|---|---|
| TAPD | `tasks/tapd.sh`（bug/story/task） | — | `tapd-ai-cli`；`~/.tapd.json` + `<repo>/.tapd.json` |
| GitHub | `tasks/github-issues.sh` | `codehosts/github.sh`（PR） | `gh auth login` 或 `GITHUB_TOKEN` |
| GitLab | `tasks/gitlab-issues.sh` | `codehosts/gitlab.sh`（MR） | `GITLAB_TOKEN` + `GITLAB_PROJECT` + `GITLAB_URL`（自建） |
| Jira | `tasks/jira.sh` | — | `JIRA_URL` + `JIRA_EMAIL` + `JIRA_API_TOKEN`（或 `JIRA_PAT`） |
| Linear | `tasks/linear.sh` | — | `LINEAR_API_KEY` |
| 本地 / 通用 Git | `tasks/manual.sh`（JSONL） | `codehosts/generic-git.sh` | 无；SSH key 或 HTTPS 凭据 |

部署钩子：`git config core.hooksPath adapters/hooks` —— 主分支合并后自动后台跑漂移检查。

### 3.3 跑一轮交互式交付

```bash
orca bot list
cp templates/dispatch-card.md ./DISPATCH-CARD.md     # 先判 size_class，再填目标、L1–L4 判据、权限、证据落点
orca orchestration worker-start \
  --worktree new-child --repo <project> --agent claude \
  --spec "$(cat DISPATCH-CARD.md)"
```

收到 `PASS` + 证据路径后，由独立验证者复核，再串行合并并回写来源系统。

### 3.4 跑无人值守循环

```bash
# 手动试跑一轮（先确认 ORCA_ADAPTER_DRY_RUN=0、凭据已就位）
./adapters/lib/run-autodev.sh

# 确认无误后加入 cron（示例：每小时整点 + 每 10 分钟漂移兜底）
0 * * * *   /path/to/orca-software-factory/adapters/lib/run-autodev.sh >> ~/.orca-software-factory/cron.log 2>&1
*/10 * * * * ORCA_REPO_DIR=/path/to/repo bash /path/to/orca-software-factory/adapters/deploy/drift.sh --check >> ~/.orca-software-factory/drift.log 2>&1
```

编排规则见 `skills/core/autonomy-loop/SKILL.md`：flock 防重入、限流退避、断点续跑、认领即评论、需求不清回退、L1–L4 收口、静默无待办。

### 3.5 新建 Bot 时分配提示词

```bash
orca bot create --offer \
  --name '<Bot 名>' \
  --purpose '<职责一句话> ｜ prompt-pack: <bot-id>' \
  --watches '<输入信号>' --does '<写入边界>' \
  --reports 'PASS | ISSUES | BLOCKED + 证据路径'
# 库主点「Create bot」后：
./scripts/install-skills.sh --bot <bot-id>
```

必须同步 `bots/manifest.json` 并重跑 `scripts/generate-routing.py` + `scripts/verify-repo.sh`，否则「零无归属」闸门会拦住漏分配的 Skill。

---

## 4. 每个 Bot 怎么交互

统一入口是分派卡（`templates/dispatch-card.md`），统一回报是 `PASS / ISSUES / BLOCKED + 证据路径 + 复跑命令`。宿主命令：`orca bot list`（查角色）、`orca orchestration worker-start`（起一次性 worker）、`orca orchestration send --to dispatch:<id>`（续做）、`orca bot create --offer`（提议建 Bot，需库主确认）。

| Bot | 角色 / 不可兼任 | 给它什么输入 | 它产出什么 | 提示词包（详见 `bots/<id>.md`） |
|---|---|---|---|---|
| **Chief** (`chief`) | 协调者、串行合并、curator；不实现、不判独立验证 | 待办队列、工单状态、其他 Bot 的三态回报 | 分派卡、串行合并队列、`queue.json`/`workflow-state.json`、`signals` 与 `proposals`、`decisions.tsv` | `core/orca-factory`、`core/memory-loop`、`core/overnight`、`core/autonomy-loop`、18 核心 + 按需 |
| **FullStack 工程师** (`fullstack-engineer`) | 实现者；不判自己通过 | 分派卡 + 方案边界 + 独立 worktree | commit、构建/单测输出、交付说明、三态回报 | 18 核心 + 27 按需（含实现、调试、测试、工单/代码仓适配器） |
| **Test&Verifier** (`test-verifier`) | **独立验证者（无降级）**；不写被验证的实现代码 | 实现 commit/worktree、`verify-<app>` 与特性地图 | `artifacts/verify-<date>/` 证据、`PASS/ISSUES/BLOCKED`、复跑命令 | 18 核心 + 按需（含验证技能生成、质量门禁、证据录制） |
| **PR 评审** (`pr-reviewer`) | 第二验证者；不实现 | 待合并改动与证据包 | 只读评审清单、边界与领域风险 | `core/verify-gate` + 7 核心 + 按需 |
| **Bug 调查** (`bug-investigator`) | 定位者；不直接合并修复 | 复现步骤、日志、异常指标 | 复现路径、根因报告、受影响面 | `core/correct-loop` + 7 核心 + 按需 |
| **Architect** (`architect`) | 方案层；不接实现 | 非平凡改动的边界与约束 | 架构方案、状态图、不可逆改动清单 | 9 核心 + 按需 |
| **PM&Design** (`pm-design`) | 产品层；不定技术合并 | 需求、用户问题、体验约束 | spec / PRD / UX 决策与范围收敛 | 7 核心 + 按需 |
| **运维管家** (`ops-steward`) | 运维与证据录制；不绕过库主做不可逆发布 | 巡检、漂移对账、部署校验、视频/录屏证据任务 | 漂移对账结果、幂等操作记录、录屏与 sha256 清单、风险清单 | `core/overnight`、`core/autonomy-loop`、6 核心 + 按需（含部署与通知适配器） |
| **Suport Team** (`support-team`) | 分发初筛；不改 canonical 记忆 | Slack/IM 消息、待读内容、外部输入 | 判域、摘要、分发建议、待分类清单 | 6 核心 + 按需 |

**最小可运行集**：`chief` + `fullstack-engineer` + `test-verifier`。无 Orca 宿主时在所用平台指派三个独立角色/会话，保持「写路径隔离、独立验证、串行合并」三条不变。

**一次任务里各 Bot 怎么接力**

```mermaid
sequenceDiagram
  autonumber
  participant SRC as 任务源适配器
  participant C as Chief
  participant R as PM&Design / Architect
  participant D as FullStack 工程师
  participant V as Test&Verifier
  participant P as PR 评审
  participant H as 代码仓与部署
  participant M as 通知与记忆

  C->>SRC: list → claim → comment（认领即评论）
  SRC-->>C: 待办条目 + 认领回执
  C->>R: 分派卡（目标 / L1–L4 判据 / 边界）
  R-->>C: spec 或方案边界
  C->>D: 派工单（文件白名单）
  D-->>C: commit + 交付报告（不 push）
  C->>V: 交独立验证（非实现者）
  V->>H: 部署/校验 + 驱动真实用户路径
  H-->>V: 线上响应 + 漂移状态
  V-->>C: PASS / ISSUES / BLOCKED + 证据路径 + 复跑命令
  C->>P: 待合并改动 + 证据包
  P-->>C: 只读复核意见
  C->>H: ff-only 合并 + 全量闸门
  C->>SRC: update resolved + comment
  C->>M: 通道通知 + signal/proposal
```

**角色职责矩阵**（R 执行 · A 最终负责 · C 被咨询）

| 环节 | Chief | FullStack | Test&Verifier | PR 评审 | PM&Design / Architect | 运维管家 | Support Team |
|---|---|---|---|---|---|---|---|
| 取单 / 认领 | A/R | — | — | — | — | — | — |
| 需求澄清 | A | — | — | — | R（PM） | — | — |
| Frame / 分派卡 | A/R | C | C | C | R（Architect） | C | — |
| 实现 | A | R | — | — | C | — | — |
| 独立验证 | A | C | R | C | — | C | — |
| 串行合并 | A/R | — | C | C | — | C | — |
| 部署 / 漂移 / 录屏 | A | — | C | — | — | R | — |
| 回写 / 通知 | A/R | — | — | — | — | C | C |
| 复盘固化 | A/R | C | C | C | C | C | — |

### 4.1 多人与多 Agent 怎么在同一套编排面上协作

人的注意力、上下文和审批带宽是稀缺资源。若让每个 Bot 直接对接每个人，沟通会退化成 N（人）× M（Bot）的网状 signalling：重复解释背景、多方同步进度、逐个判断冲突，人自己成了流水线的瓶颈。

因此采用**星形协作面**：多个人类角色共用 Chief 一个编排入口，Chief 负责把人的输入转译成分派卡、把 Agent 的回报汇总成增量与选项、把不可逆动作路由给对应职责的审批人。其余 Bot 只接受 Chief 派活、只向 Chief 回报。

```mermaid
flowchart LR
  subgraph HUMANS["人类侧 · 多角色协作"]
    PO["产品 / 业务方<br/>需求边界 · 验收标准"]
    ARCH_H["架构 / 技术负责人<br/>方案与兼容性裁决"]
    OWNER["库主 / 研发负责人<br/>合并 · 规则 · 画像"]
    OPS_H["运维 / 安全负责人<br/>生产 · 迁移 · 权限"]
  end
  C["Chief · 唯一编排面<br/>Phase 0 判复杂度 · 写分派卡<br/>汇总进度与证据 · 审批路由 · 串行合并"]
  APPROVE["审批分流（不可逆动作）<br/>按动作类型路由到对应人类角色<br/>执行者不得自审"]
  WORK["执行侧 · 多 Agent 协作<br/>PM&Design · Architect · FullStack · Bug 调查<br/>运维管家 · Test&Verifier · PR 评审 · Suport Team"]
  EVID["共享事实源<br/>artifacts/verify-date/ · queue.json<br/>workflow-state.json · decisions.tsv"]

  PO -- "需求 / 澄清 / 验收确认" --> C
  ARCH_H -- "方案边界 / 技术裁决" --> C
  OWNER -- "目标 / 纠偏 / 规则审批" --> C
  OPS_H -- "环境约束 / 上线授权" --> C
  C -- "增量进度 · 证据链接 · 待决选项（按角色分发）" --> HUMANS
  C <--> APPROVE
  APPROVE -- "批准 / 驳回 / 补充约束" --> C
  C -- "按 size_class 派活 + 文件白名单" --> WORK
  WORK -- "PASS / ISSUES / BLOCKED + 证据路径 + 复跑命令" --> C
  C <--> EVID
```

四条约束保证「单一编排面」同时支持企业级多人协作、且不是黑箱：

1. **按角色分流报什么**：产品看需求澄清与验收结论，架构看方案与影响面，运维看漂移与上线，库主看合并与规则变更；Chief 只报增量与选项，不把 Agent 对话原文转嫁给人。
2. **审批按职责路由，不压给一个人**：每类不可逆动作对应明确的人类审批角色（见 §5），执行者不得自审；多人意见冲突时升级到库主/技术负责人裁决，并把结论写进 `decisions.tsv`。
3. **共同事实源**：所有人类角色与 Agent 共享同一套证据目录、两本账与决策轨迹，避免「各说各话」；任何一次 `PASS` 都能按证据路径复跑真用户路径。
4. **人与人协作产物进流程**：需求评审、方案评审、上线窗口、灰度范围这些人与人之间的约定，写进分派卡与 `decisions.tsv`，成为 Agent 执行的硬约束，而不是散落在聊天里。

**示例：给 Test&Verifier 派一次独立验收**

```markdown
- 目标：对 <project> 的 PR #<n> 按 verify-<app> 做独立验收
- 完成判据：按 features/<name>.md 真实驱动页面，产出
  artifacts/verify-<date>/<name>.png 与复跑命令；由你（非实现者）重跑确认
- 权限：自动=只读复核与取证；需库主确认=放行合并；禁止=修改实现或放宽判据
- 回报：PASS | ISSUES | BLOCKED + 证据路径 + 复跑命令
```

> **视频与通知分工**：豆包等通道不支持视频，录制与落盘由运维管家承担，通知只发送文本摘要与证据路径/链接，由 `adapters/notify/notify.sh` 在发送前拦截不支持的载荷类型。

---

## 5. 权限表与质量闸门

| 自动（可逆、不对外） | 需库主确认 | 禁止 |
|---|---|---|
| 只读检查、独立 worktree 写入、本地测试、写 `signals/`、取证并报告 `PASS/ISSUES/BLOCKED` | 合并主分支、改规则/guidance/画像/canonical、改自动化 prompt、部署/数据库迁移/登录支付相关、对外发布 | 实现者判自己通过、跳过独立验证、绕过库主 `git push`、force push / `reset --hard`、批量删除、写密钥或内网 IP 进产物 |

可逆工作不停下来问「要不要做」；不可逆动作仍必须确认。

**人类审批分工**（组织可按实际岗位映射；审批人不得是执行者本人）

| 需确认的动作 | 责任审批角色 | 升级路径 |
|---|---|---|
| 需求边界、验收标准、范围变更 | 产品 / 业务方（提出人） | 争议升级到研发负责人 |
| 架构方案、协议 / schema / 兼容性 | 架构 / 技术负责人 | 争议升级到库主 |
| 合并主分支、改规则 / guidance / 画像 / canonical、改自动化 prompt | 库主 / 研发负责人 | 库主终裁 |
| 生产部署、数据库迁移、权限与登录支付变更、灰度/回滚 | 运维 / 安全负责人 + 库主 | 任一否决即停 |
| 对外发布、外向性消息 | 业务方 + 库主 | 任一否决即停 |

所有批准、驳回与补充约束追加到 `decisions.tsv`，作为后续复盘与审计依据；Chief 不得先做后报。

**六条闸门**：① done predicate 无可观测状态 → 退回；② 无 `verify-<app>` / 特性地图或证据只有「编译过/单测绿」 → 补齐并换独立验证者；③ 两个 worker 写同一路径 → 拆开；④ 命中需确认/禁止 → 停手列选项；⑤ 同类纠正第二次出现却只改提示文案 → 按 Correct 阶梯选更高层；⑥ 无人值守循环缺完成判据、停机条件、决策轨迹 → 不许启动。

---

## 6. 提示词与卡片资产

| 目录 | 内容 |
|---|---|
| `skills/` | **110 个标准 `SKILL.md` 技能包**（含 60 个基础 Skill），按 Bot 分配；入口见 `skills/README.md`，全量索引见 `skills/INDEX.md`，归属表见 `skills/ROUTING.md` |
| `skills/core/` | 7 个 Orca 原生控制包：主协议、复杂度分流、验证铁律、Correct 阶梯、记忆回流、夜班契约、无人值守循环 |
| `skills/vault/`、`references/obsidian/` | 知识库方法 Skill、规则、记忆工厂 SOP / policy、模板、校验脚本与三篇专题笔记 |
| `bots/` | 9 个 Bot 的分配卡 + `manifest.json` |
| `templates/` | 分派卡、派工单、验证骨架、决策轨迹、Bot 创建装配模板、部署规格 |
| `adapters/` | 任务源 / 代码仓 / 通知 / 部署与证据适配器 |
| `scripts/` | `install-skills.sh`、`verify-repo.sh`、`generate-routing.py`、`sync-upstream.sh` |

逐项索引见 `skills/INDEX.md`；全量归属表见 `skills/ROUTING.md`（126 项：119 项已分配 + 7 项正本去重参考副本，0 无归属）；正本去重规则见 `docs/PROMPT-CANON.md`；角色分配矩阵见 `docs/BOT-ALLOCATION.md`；适配器细节见 `adapters/README.md`。

---

## 7. 模板与自检

| 文件 | 用途 |
|---|---|
| `templates/dispatch-card.md` | 分派卡（含 L1–L4 判据、权限三栏、证据落点） |
| `templates/briefing.md` | 子代理派工单（文件白名单、验收、构建命令、交付格式） |
| `templates/decisions.tsv` | 追加式决策轨迹 |
| `templates/verify-app-index.md` | `verify-<app>` 与特性地图骨架 |
| `templates/deploy.spec.json` | 部署漂移对账规格 |
| `templates/bot-creation-prompt.md` | 建 Bot 时的提示词装配模板 |
| `examples/首轮实跑-2026-12-30.md` | 首轮真跑对照与真实踩坑 |

```bash
./scripts/verify-repo.sh
./adapters/notify/notify.sh --list
ORCA_ADAPTER_DRY_RUN=1 ./adapters/tasks/manual.sh list
```

许可见 `LICENSE`；第三方 vendored 内容按各自原许可（见 `skills/INDEX.md`）。复用时保留来源说明，不要把密钥、令牌、口令或内网 IP 写入产物。
