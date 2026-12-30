# Orca 软件工厂（Orca Software Factory）

> 把 poteto 软件工厂中**可验证、可落地**的机制，改造成一套直接跑在现有 Orca 多 Bot 体系上的软件交付协议。
> 不新增调度层、不新建 Bot、不改现有 Bot SOUL 与自动化 prompt；只靠 `orca orchestration worker-start/send`、现有角色分工与记忆工厂，跑完 **Frame → Fan out → Verify → Merge → Writeback → Correct** 六步闭环。

本仓库是这套工厂的**独立开源发布包**：包含可直接安装的能力说明、六步协议、三份模板、一轮真实执行的决策轨迹与验证报告，以及面向通用 AI Agent 的架构与流程文档。

- 状态：已在真实任务中跑通一轮六步（2026-12-30），附真实机器证据与踩坑记录。
- 许可：MIT（见 `LICENSE`）。
- 相关事实核查：网传「夜班无人值守 / 60 skill 全自动」等说法未获本机验证，本包只承诺下列可复核部分。

---

## 目录

1. [文档与使用说明](#1-文档与使用说明)
2. [安装教程](#2-安装教程)
3. [功能架构](#3-功能架构)
4. [完整流程](#4-完整流程)
5. [模板与示例](#5-模板与示例)
6. [权限边界与质量闸门](#6-权限边界与质量闸门)
7. [设计来源与事实边界](#7-设计来源与事实边界)

---

## 1. 文档与使用说明

### 1.1 仓库文件导航

| 路径 | 作用 | 什么时候读 |
| --- | --- | --- |
| `README.md` | 本文件：使用文档、安装教程、功能架构与流程 | 入口，先读 |
| `SKILL.md` | 主协议（六步闭环 / 角色映射 / 权限表 / 6 条质量闸门 / 7 条常见错误） | 开工前、执行中随时对照 |
| `docs/PACKAGE-MANIFEST.md` | 可复用组合包清单与三步上手 | 集成到已有知识库或工作流时 |
| `docs/ARCHITECTURE.md` | 详细功能架构：分层、组件契约、角色矩阵、数据流、状态机 | 要改造或二次开发时 |
| `docs/WORKFLOW.md` | 详细流程：六步逐步操作、命令、输入输出、判据与失败处理 | 实际跑一轮任务时 |
| `templates/dispatch-card.md` | 分派卡骨架 | 第 1 步 Frame |
| `templates/decisions.tsv` | 追加式决策轨迹表头（`ts/phase/decision/why/evidence/result`） | 第 3 步 Verify（长任务/无人值守任务） |
| `templates/verify-app-index.md` | 项目仓 `verify-<app>` 验证 skill + 特性地图骨架 | 第 3 步 Verify（代码仓硬要求） |
| `examples/首轮实跑-2026-12-30.md` | 首轮真跑的六步对照、机器证据、4 个真实踩坑 | 想看「到底怎么用」 |
| `examples/decisions-首轮实跑.tsv` | 7 行真实决策轨迹样本 | 照格式写自己的轨迹 |
| `references/SKILL-protocol-v1.md` | 协议原版快照 | 对照版本迭代 |
| `LICENSE` | MIT 许可 | 复用与再分发 |

### 1.2 一句话触发

在 Orca 里说：

> 「按软件工厂协议把这件事派给多 bot 团队做并验收」
> 「派给团队做，分派、独立验证、串行合并、记忆回流都要有证据」

Chief（协调角色）读到后按 `SKILL.md` 开工：先写分派卡，再分派 worker，独立验证，串行合并，重复纠正固化成结构。

### 1.3 适用范围与不适用

- **适用**：代码仓开发、自动化流程改造、知识库批量整理、需要跨 2 个以上角色协作且有明确完成判据的交付。
- **不适用**：单 Bot 一次能做完的小改、纯问答、对外发布、报价与定价（这些必须人工确认，不自动执行）。

### 1.4 不承诺什么

- 不承诺「夜班自动产出 N 个 PR」这类未验证战绩；时长不是完成条件。
- 不安装 `noodle` 调度器，不新建所谓「Matcha」Bot；原上游调度器的本地 push 停留在 2026-03-19，示例模型 ID 均已过时。
- 绿 CI 不自动授权合并；能编译 / 单测通过不算完成判据。

---

## 2. 安装教程

### 2.1 前置条件

| 条件 | 说明 | 必需 |
| --- | --- | --- |
| Orca CLI (`orca`) | 提供 `orca orchestration worker-start/send`、`orca bot item`、`orca worktree ps` | 核心模式必需 |
| 至少 2 个可协作的 Bot / Agent 角色 | 实现者与验证者必须分离 | 核心模式必需 |
| Claude Code 或 Cursor | 用于安装 `SKILL.md` 与项目仓 `verify-<app>` | 推荐 |
| 目标项目 Git 仓库 | 用于独立 worktree 分派 | 代码仓场景必需 |
| Python 3（仅知识库场景） | 运行仓库自带的 `vault_lint.py` / `check_refs.py` / `kb_lint.py` / `build_bootstrap.py` | 按场景 |

### 2.2 方式 A：作为 Claude Code Skill 安装（推荐）

```bash
# 用户级：所有项目可用
mkdir -p ~/.claude/skills/orca-software-factory
cp -R SKILL.md templates/ examples/ references/ docs/ ~/.claude/skills/orca-software-factory/

# 或项目级：只对当前仓库可用
mkdir -p .claude/skills/orca-software-factory
cp -R SKILL.md templates/ examples/ references/ docs/ .claude/skills/orca-software-factory/
```

安装后在对话里输入「按 orca-software-factory 协议跑……」即可触发；也可手动把 `SKILL.md` 的 frontmatter（`name` / `description` / `when_to_use`）并入已有总控 Skill。

### 2.3 方式 B：作为独立协议文档使用（不依赖 Claude Code）

```bash
git clone <本仓库地址> orca-software-factory
cd orca-software-factory
# 把 SKILL.md 作为团队 SOP 参考；模板直接复制到任务工作目录
cp templates/dispatch-card.md /path/to/task/DISPATCH-CARD.md
cp templates/decisions.tsv /path/to/task/decisions.tsv
```

### 2.4 方式 C：接入已有 Obsidian 知识库 / 记忆工厂

```bash
# 假定知识库根目录为 $VAULT
mkdir -p "$VAULT/02_方法/Skill/orca-software-factory"
cp -R SKILL.md README.md templates/ examples/ references/ \
  "$VAULT/02_方法/Skill/orca-software-factory/"

# 在 $VAULT/02_方法/README.md 的 Skill 表格加一行：
# | [orca-software-factory](Skill/orca-software-factory/README.md) | 「派给多 bot 团队做并验收」 | ... |
```

若在 Orca 环境中使用记忆回流（Writeback 第 5 步），需具备 `00_底座/记忆工厂/{signals,proposals,reviews,decisions,facts}/` 与 `_SOP.md`；没有记忆工厂时，可把第 5 步降级为「写一份变更提案 + 人工审批」，其余五步不受影响。

### 2.5 在代码仓启用硬要求 `verify-<app>`

每个参与交付的项目仓必须自建验证 Skill 与特性地图（这是完成判据的一部分，不是可选项）：

```bash
# Claude Code
mkdir -p .claude/skills/verify-<app>/features
cp <本包>/templates/verify-app-index.md .claude/skills/verify-<app>/SKILL.md

# Cursor
mkdir -p .cursor/skills/verify-<app>/features
cp <本包>/templates/verify-app-index.md .cursor/skills/verify-<app>/SKILL.md
```

把骨架里的 `<...>` 全部按仓库实况填实（Launch / Doctor / Drive / Evidence / Cleanup / Helpers 六节），再在 `features/` 下为每个用户可见特性写 1 个文件（起步 3–5 个）。**写完必须按自己的说明端到端自证一次**：启动 → doctor → 驱动至少 1 个 mapped 特性 → 抓证据 → 清理 → 确认证据仍在。未执行过的验证 Skill 是草稿，不是交付物。

### 2.6 安装自检

```bash
test -f SKILL.md && echo "protocol: OK"
test -s templates/dispatch-card.md && echo "dispatch card: OK"
test -s templates/decisions.tsv && echo "decisions.tsv: OK"
test -s templates/verify-app-index.md && echo "verify-<app> skeleton: OK"
test -s examples/decisions-首轮实跑.tsv && echo "real-run evidence: OK"
orca bot item list >/dev/null 2>&1 && echo "orca CLI: OK" || echo "orca CLI: not installed (退化模式可用)"
```

判定标准：能按 `templates/dispatch-card.md` 写出一份含**可观测完成判据**的分派卡，且指定了一名非实现者做验证，即安装成功。

---

## 3. 功能架构

### 3.1 设计原则

1. **Skill 不发明能力**：只编排已有工具、Bot 与仓库；不新增调度层。
2. **质量闸门比步骤更狠**：命中闸门就停下来，不靠「跑够了时长」结案。
3. **独立验证**：实现者自报不算，验证者不得是写这段代码的人。
4. **无证不合**：完成判据必须是真实运行产物或机器闸门，不是「能编译 / 单测过了」。
5. **重复纠正固化为结构**：同一类纠正第二次出现，按「结构 > lint/CI > 行为测试 > 文档」的最高可行层处理。
6. **不承诺未来能力**：只沉淀已在本机验证过的机制。

### 3.2 分层架构

```
┌──────────────────────────────────────────────────────────────┐
│ L0 契约层：目标 + 完成判据(done predicate) + 权限三栏 + 证据落点  │
│    产物：分派卡（templates/dispatch-card.md）                  │
└───────────────────────────┬──────────────────────────────────┘
                            │ Frame
┌───────────────────────────▼──────────────────────────────────┐
│ L1 调度层：Chief / 协调者                                     │
│    orca orchestration worker-start / send；串行合并队列        │
│    separate-before-serializing-shared-state（先隔离再串行化）  │
└──────┬────────────────────┬────────────────────┬─────────────┘
       │ Fan out            │                    │
┌──────▼───────┐  ┌─────────▼─────────┐  ┌───────▼────────┐
│ L2 实现层     │  │ L3 独立验证层      │  │ L4 运维校验层   │
│ worker /      │  │ Test&Verifier /   │  │ 运维管家        │
│ FullStack     │  │ PR 评审（非实现者） │  │ 部署漂移对账    │
│ 独立 worktree │  │ verify-<app> +    │  │ 环境检查        │
│              │  │ 特性地图自证       │  │                │
└──────┬───────┘  └─────────┬─────────┘  └───────┬────────┘
       │  PASS/ISSUES/BLOCKED + 证据路径          │
┌──────▼────────────────────▼────────────────────▼─────────┐
│ L5 合并层：Chief 串行落盘，合并前后各跑一次全量闸门          │
└───────────────────────────┬──────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────┐
│ L6 记忆回流层：signal → proposal → review → canonical     │
│    bootstrap 重建 + lint；提议者不自审                     │
└───────────────────────────┬──────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────┐
│ L7 结构固化层（Correct）：闸门 / 脚本 / 单一数据源           │
│    decisions.tsv 追加式轨迹；规则 ↔ 执行者对照表            │
└──────────────────────────────────────────────────────────┘
```

### 3.3 角色矩阵（用现有资产，不发明新实体）

| 环节 | 承担者 | 权限 | 产出 |
| --- | --- | --- | --- |
| 调度 / 分派 / 串行合并 | Chief（协调者） | 只读检查、分派、串行合并；不自审提案 | 分派卡、合并队列、冲突记录 |
| 方案与边界 | Architect / PM&Design | 方案建议 | 范围与边界说明 |
| 实现 | FullStack 工程师 / 专项 worker | 独立 worktree 写权限 | 代码 / 文档 + `PASS/ISSUES/BLOCKED` 回报 |
| 独立验证 | Test&Verifier + PR 评审 | 拒绝权（**不得由实现者兼任**） | 真实验证证据、闸门结果 |
| 运维与部署校验 | 运维管家 | 环境检查 | 部署漂移对账结果 |
| 内容与运营执行 | 内容创作官 | 运营侧执行（协调者不持有执行） | 选题 / 发布 / 复盘产物 |
| 长期记忆回流 | Chief（curator）→ 库主审批 | 仅写 signal / proposal，不改 canonical | 新卡、审阅记录、bootstrap |

### 3.4 核心组件契约

**分派卡（Frame Contract）** — 四个必填字段，缺一不可：

| 字段 | 约束 | 反例 |
| --- | --- | --- |
| 目标 | 一句话，可指认 | 「优化一下」 |
| 完成判据 | 可观测状态；代码仓含 `verify-<app>` 与特性地图自证 | 「跑通即可」「做完」 |
| 权限边界 | 自动 / 需确认 / 禁止三栏写死 | 先做后报 |
| 证据落点 | 具体路径或命令输出 | 「有需要再说」 |

**Worker 回报契约**：`PASS` / `ISSUES` / `BLOCKED` + 证据路径。无证据的 `PASS` 视为无效回报。

**验证证据优先级**：

1. **真实运行产物**：启动应用、真实请求、响应体 / 截图 / 日志 / 落库行、脚本前后计数对比；
2. **机器闸门**：lint、类型检查、测试、`vault_lint.py --quiet`、`check_refs.py`、`kb_lint.py --limit 0`；
3. **决策轨迹**：`decisions.tsv`，六列 `ts / phase / decision / why / evidence / result`，只追加不改写，evidence 是指针不是长文。

**`verify-<app>` 六节契约**：Launch（精确启动命令 + ready 判据 + teardown）、Doctor（只读检查）、Drive（稳定句柄，不用坐标/tab 顺序）、Evidence（抓什么、存哪、副作用一并验证）、Cleanup（只杀自己启动的实例，保留证据）、Helpers（可执行脚本与调用命令）。特性地图每篇四节：`Sub-features` / `How to get to it (user POV)` / `Driving it with <harness>` / `Gotchas`。种子数据不满足前置条件时**报告失败原因，不许弱化判据让 journey 通过**。

**记忆回流契约**：缺口 / 矛盾 / 摩擦 / 过期 → 追加 signal（不改 canonical）；新增或修改 canonical → 写 proposal → 非提议者审阅（guidance / 对外口径 / 报价只能库主批）→ 六步发布 → 重建 bootstrap + lint。

### 3.5 数据流与状态机

```
任务状态：DRAFT → FRAMED → FANNED_OUT → VERIFYING → MERGING → WRITTEN_BACK → CORRECTED
                 │           │             │            │            │             │
              分派卡       N 个 worker   PASS/ISSUES   串行队列   signal/proposal  闸门/脚本
                 │           │           /BLOCKED+证据    │            │             │
                 └───────────┴───── 命中闸门 → 退回 FRAMED 或停手问人 ──────────────┘
```

- `VERIFYING` 失败（`ISSUES` / `BLOCKED`）→ 退回实现或停手问人，不进入合并。
- `MERGING` 发现冲突 → 停下来判，不强 rebase 覆盖。
- `CORRECTED` 产出的闸门必须在**一个真实历史错误**上验证「它当时会失败」，否则不算固化。

---

## 4. 完整流程

逐步操作、命令、输入输出、判据与失败处理见 [`docs/WORKFLOW.md`](docs/WORKFLOW.md)。此处给出总览。

### 步骤 1 · Frame（写完成判据与权限表）

在 `orca bot item` 或 worker spec 里写死：目标、done predicate、权限边界、证据落点。按 `separate-before-serializing-shared-state`：并行 worker 各写一个独立 worktree / 独立输出路径，禁止同时写同一仓库主分支或同一份 canonical 卡片。

**出口条件**：分派卡四项齐全，done predicate 含可观测状态；权限三栏无留白。

### 步骤 2 · Fan out（分派到独立 worktree）

```bash
orca orchestration worker-start --worktree new-child --repo <project> --agent claude --spec '<分派卡>'
```

每个 brief 自带目标、范围、验证方法与回报格式；已在进行中的 work 用 `orca orchestration send --to dispatch:<id> --subject '<标题>' --body '...'` 续做，不新开重叠 worker。

**出口条件**：N 个 worker 已启动且写路径互不重叠。

### 步骤 3 · Verify（无证不合）

- 代码仓：按 `templates/verify-app-index.md` 建 `verify-<app>` 与特性地图，生成即端到端自证；代码变更后同步地图。
- 证据取真实运行产物 → 机器闸门 → `decisions.tsv`。
- 判据里写明「谁判」：实现者自报不算，由 Test&Verifier / PR 评审独立复核；绿 CI 不自动授权合并。

**出口条件**：非实现者复核通过 + 证据路径可复跑 + 长任务有 `decisions.tsv`。

### 步骤 4 · Merge（串行合并）

Chief 按队列逐个合并，一次只落一个 worktree；合并前重跑验证证据，合并后再跑一次全量闸门。冲突先停下来判。**无明确指示不执行 `git commit/push`**。

**出口条件**：全部 worktree 串行落盘，合并前后闸门均绿，冲突有记录。

### 步骤 5 · Writeback（回流记忆）

发现缺口 / 矛盾 / 摩擦 / 过期 → 追加 signal；要改 canonical → 写 proposal → 审阅 → 批准后按六步发布（写卡片 → 新卡发布、旧卡 `superseded` → signal `resolved` → 更新索引 → 追加变更日志 → 重建 bootstrap 与 lint）。提议者不自审。

**出口条件**：canonical 与索引、变更日志、bootstrap 一致；lint ERROR 0。

### 步骤 6 · Correct（重复纠正固化为结构）

同一类纠正第二次出现，按阶梯从高到低选**最高可行层**：① 结构消除（单一数据源、删旧路径、权限归位）→ ② lint / 脚本 / CI 闸门，报错里直接说出正确做法 → ③ 行为测试 → ④ 最后才写文档或提示。每条新闸门必须在一个真实历史错误上验证「它当时会失败」；保留「规则 ↔ 执行者」对照表。

**出口条件**：闸门在历史错误上确实失败，且当前实现通过。

---

## 5. 模板与示例

| 模板 | 用法 |
|---|---|
| `templates/dispatch-card.md` | 复制后填 Frame 四件事，再逐节补 Fan out / Verify / Merge / Writeback / Correct |
| `templates/decisions.tsv` | 长任务或无人值守任务创建于工作目录，只追加不改写 |
| `templates/verify-app-index.md` | 复制到 `.claude/skills/verify-<app>/SKILL.md` 或 `.cursor/skills/verify-<app>/SKILL.md`，按实况填实六节 + 3–5 个特性文件 |

| 示例 | 内容 |
|---|---|
| `examples/首轮实跑-2026-12-30.md` | 六步实跑对照、机器证据、4 个真实踩坑（含 `INDEX-PINNED`、`supersedes` 误替换、跨 Bot 写入被拒） |
| `examples/decisions-首轮实跑.tsv` | 7 行真实决策轨迹，phase 覆盖 frame / fanout / verify / merge / writeback / correct |

首轮真跑机器证据（当场复跑）：

```
vault_lint.py --quiet      → ERROR 0 / WARN 3（基线 3 条：根目录暂留文件 + 2 条历史 SECRET-LEGACY 警告）
check_refs.py --quiet      → wikilinks_broken=0 | md_links_broken=0
kb_lint.py --limit 0       → 死链 0 / 过时 0
build_bootstrap.py --all   → 四角色全部在 token 预算内
```

---

## 6. 权限边界与质量闸门

### 6.1 权限表

| 自动（可逆、不对外） | 需人工确认 | 禁止 |
| --- | --- | --- |
| 读文件、查清单、只读检查、dry-run、写自己的 notes / signals | 合并到主分支、改规则 / 画像 / canonical 记忆、改自动化 prompt、启用无人值守发布或合并 | 对外发布、报价与定价、批量删除、动 `.obsidian/`、写客户名或密钥进 vault、`git push` |

`never-block-on-the-human` 的边界：可逆工作不停下来问「要不要做」；不可逆动作（force-push、删生产数据、发外部消息、改对外口径）仍必须确认。**时长不是完成条件**。

### 6.2 六条质量闸门（命中就停下来问人）

1. done predicate 里没有可观测状态（「优化一下」「跑通即可」）→ 退回重写。
2. 代码仓没有 `verify-<app>` skill 或特性地图，或生成后未端到端自证，或证据只有「能编译 / 单测过了」→ 补齐并换独立验证者复核。
3. 两个 worker 写同一个 worktree / 同一文件 / 同一 canonical 卡片 → 拆开再启动。
4. 命中权限表「需确认」或「禁止」→ 停手列选项，不先做后报。
5. 同一类纠正第二次出现却只打算改提示文案 → 按第 6 步选更高层结构。
6. 无人值守循环没有完成判据、没有停机条件、没有决策轨迹 → 不许启动。

### 6.3 七个常见错误

装新调度层解决已存在的问题；把上游 pstack 全套照搬；把绿 CI 当授权合并；协调者亲自接执行任务；重复纠正只写进对话；在 `plugins/cache/` 里改上游 Skill；写记忆时顺手改 canonical。详见 `SKILL.md`。

---

## 7. 设计来源与事实边界

- 机制来源：poteto / pstack（`correct`、`show-me-your-work`、`reflect`、`create-verification-skill`、`maintain-verification-skill`、`swarm`、`arena` 与 24 条 `principle-*`），只取机制，不取未在本机验证的结论。
- 落地宿主：Orca 的 `orchestration worker-start/send`、`automations`、`bot item`，以及 Obsidian 记忆工厂的 `signal → proposal → review → canonical` 四层。
- 已排除：上游独立调度器 `noodle`（本地版本过时、示例模型 ID 失效）、夜班战绩数字、虚构公司示例。
- 许可：MIT。复用时请保留来源说明；不要把任何密钥、令牌、口令、内网 IP 或客户名写入产物。
