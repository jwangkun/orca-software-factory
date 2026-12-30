# Orca 软件工厂

一套直接跑在现有 Orca 多 Bot 体系上的软件交付协议：把一项跨角色、跨仓库的工作，按 **Step 0 建队 → Frame → Fan out → Verify → Merge → Writeback → Correct** 走完，每一步都有明确出口条件与可复跑证据。

不新增调度层、不擅自新建 Bot、不改现有 Bot 的既有 SOUL 与自动化 prompt；Prompt 以独立分配包安装到各 Bot 的 `prompts/` 目录（见 §10）。若目标环境缺少所需角色，先按 Step 0 提议补建或起一次性 worker，再执行六步。

- 状态：已在真实任务中完整跑通一轮六步，附机器闸门输出与踩坑记录；**v1.1 起作为 Prompt 基础设施仓库**，收录 60 个 pstack Skill、poteto 全套上游提示词、Obsidian 软件工厂三篇笔记与 11 个 Bot 的分配清单。
- 许可：MIT（第三方 vendored 内容按各自原许可，见 [`prompts/INDEX.md`](prompts/INDEX.md)）。
- 适用范围：代码仓开发、自动化流程改造、知识库批量整理、需跨 2 个以上角色协作的交付；以及**创建 / 改造 Bot 时的提示词装配**。

---

## 目录

- [1. 解决什么问题与角色从哪来](#1-解决什么问题与角色从哪来)
- [2. 核心机制](#2-核心机制)
- [3. 快速开始](#3-快速开始)
- [4. 安装教程](#4-安装教程)
- [5. 功能架构](#5-功能架构)
- [6. 完整流程](#6-完整流程)
- [7. 权限表与质量闸门](#7-权限表与质量闸门)
- [8. 模板、示例与实跑证据](#8-模板示例与实跑证据)
- [9. 边界与常见问题](#9-边界与常见问题)
- [10. Prompt 与 Bot 分配基础设施](#10-prompt-与-bot-分配基础设施)

---

## 1. 解决什么问题与角色从哪来

多 Bot 协作最常见三类失败，本协议逐条给出硬约束：

| 失败现象 | 根因 | 本协议的约束 |
| --- | --- | --- |
| 分派出去最后不了了之 | 目标是「优化一下」，没人能判定做完没有 | 开工前写死可观测的 `done predicate` 与证据落点 |
| 并行写同一份状态、互相覆盖 | 共享状态未隔离，合并无队列 | `separate-before-serializing-shared-state`：先隔离写路径，再由协调者串行合并 |
| 实现者自报完成、错误反复重犯 | 没有独立验证，纠正只停留在对话里 | 验证者不得由实现者兼任；同一类纠正第二次出现必须固化为结构或闸门 |

三条底线：**无证不合**、**时长不是完成条件**、**绿 CI 不自动授权合并**。

### 别人机器上没有这些 Bot 怎么办

本协议**不假设你已有现成的多 Bot 体系**。开工前先执行 Step 0：

```bash
orca bot list          # 对照最小角色矩阵，标出「已有 / 缺位」
```

最小可运行集合只有三个彼此分离的角色：**协调者 + 实现者 + 独立验证者**。缺位时二选一：

| 情况 | 做法 | 是否需要库主确认 |
| --- | --- | --- |
| 需要常驻角色 | `orca bot create --offer --name ... --purpose ...`，按卡片建 Bot | 是，库主点「Create bot」后才生效 |
| 只需一次性执行 | `orca orchestration worker-start` 起独立 worker | 否（受分派卡权限表约束） |
| 没有 Orca | 在所用平台指派三个独立角色 / 会话 | 按平台惯例 |

**独立验证者绝不能由实现者兼任，这一项无降级**；协调者不接实现。运维校验与记忆审批按场景补。完整命令与验收清单见 [`templates/bootstrap-roles.md`](templates/bootstrap-roles.md) 与 [`docs/WORKFLOW.md`](docs/WORKFLOW.md) §步骤 0。

---

## 2. 核心机制

| 步 | 名称 | 产出 | 出口条件 |
| --- | --- | --- | --- |
| 0 | Bootstrap | 角色清单（已有 / 缺位 / 补齐） | 协调者、实现者、独立验证者三者分离 |
| 1 | Frame | 分派卡 | 目标、done predicate、权限三栏、证据落点四项齐全 |
| 2 | Fan out | N 个隔离 worker | 写路径互不重叠，brief 自带回报格式 |
| 3 | Verify | 真实验证证据 + `decisions.tsv` | 非实现者复核通过，证据可复跑 |
| 4 | Merge | 串行合并结果 + 冲突记录 | 合并前后全量闸门均绿 |
| 5 | Writeback | signal → proposal → canonical | canonical、索引、变更日志、bootstrap 一致，lint 0 ERROR |
| 6 | Correct | 结构 / 闸门 / 行为测试 | 新闸门在一个真实历史错误上验证「当时会失败」 |

代码仓的硬性完成条件：**每个项目仓必须建 `verify-<app>` 验证 skill 与特性地图，并端到端自证一次**。见 §4.6 与 `docs/ARCHITECTURE.md` §3。

---

## 3. 快速开始

### 3.1 装进 Claude Code（30 秒）

```bash
git clone <本仓库地址> orca-software-factory
cp -R orca-software-factory/SKILL.md \
      orca-software-factory/templates \
      orca-software-factory/examples \
      orca-software-factory/docs \
      ~/.claude/skills/orca-software-factory/
```

### 3.2 确认最小角色已就绪

```bash
orca bot list                 # 列出本机已有 Bot
orca bot create --offer --template <id> --name <name> --purpose '<一句话>'   # 缺角色时向库主提议
```

`--offer` 只弹出确认卡片，库主点「Create bot」后才生效；也可用 `orca orchestration worker-start` 起一次性 worker，不必常驻。确认「协调者 / 实现者 / 独立验证者」三者分离；缺位按 §1「别人机器上没有这些 Bot 怎么办」用 `orca bot create --offer` 提议补建或起一次性 worker。独立验证者不得由实现者兼任。

### 3.3 写第一张分派卡

```bash
cp templates/dispatch-card.md ./DISPATCH-CARD.md
```

填四项：一句话目标、可观测完成判据、权限三栏、证据落点。示例：

```markdown
- 目标：让 <项目> 的部署检查脚本在真实环境跑通并留下可复跑证据
- 完成判据（done predicate）：`.claude/skills/verify-<app>/SKILL.md` 六节填实，
  `features/` 下 3–5 个特性文件齐备，按该 skill 端到端跑过一次且清理后证据仍在
- 权限边界：自动=只读检查与独立 worktree 写入；需确认=合并主分支 / 改规则画像 canonical / 改自动化 prompt；禁止=对外发布 / 批量删除 / git push
- 证据落地位置：`<项目>/artifacts/verify-<date>/`
```

### 3.4 派出去并验收

```bash
orca orchestration worker-start --worktree new-child --repo <project> --agent claude --spec "$(cat DISPATCH-CARD.md)"
```

收到 `PASS` / `ISSUES` / `BLOCKED` + 证据路径后，由**非实现者**按 `docs/WORKFLOW.md` §步骤 3 复核；通过才进入串行合并。

---

## 4. 安装教程

### 4.1 前置条件

| 条件 | 用途 | 必需 |
| --- | --- | --- |
| Orca CLI (`orca`) | `orchestration worker-start/send`、`bot item`、`worktree ps` | 核心模式必需 |
| 3 个分离的协作角色（可用一次性 worker 顶上） | 协调者 / 实现者 / 独立验证者；缺位按 Step 0 补建 | 核心模式必需 |
| Claude Code 或 Cursor | 承载 `SKILL.md` 与项目仓 `verify-<app>` | 推荐 |
| 目标项目 Git 仓库 | 独立 worktree 分派 | 代码仓场景必需 |
| Python 3 | 知识库场景运行 `vault_lint.py` / `check_refs.py` 等脚本 | 按场景 |

### 4.2 首次使用：先跑 Step 0 建队

```bash
orca bot list
# 缺常驻角色：orca bot create --offer --name 'Test&Verifier' --purpose '...'
# 只需一次性执行：orca orchestration worker-start --worktree new-child --repo <project> --agent <agent-id> --spec '<分派卡>'
```

完整最小角色矩阵、建队命令与验收清单见 [`templates/bootstrap-roles.md`](templates/bootstrap-roles.md)。

### 4.3 方式 A：Claude Code Skill

```bash
# 用户级：所有项目可用
mkdir -p ~/.claude/skills/orca-software-factory
cp -R SKILL.md templates/ examples/ references/ docs/ ~/.claude/skills/orca-software-factory/

# 项目级：仅当前仓库可用
mkdir -p .claude/skills/orca-software-factory
cp -R SKILL.md templates/ examples/ references/ docs/ .claude/skills/orca-software-factory/
```

之后在对话中说「按软件工厂协议跑……」即可触发；也可把 `SKILL.md` 的 frontmatter（`name` / `description` / `when_to_use`）并入已有总控 Skill。

### 4.4 方式 B：独立协议文档（不依赖 Claude Code）

```bash
git clone <本仓库地址> orca-software-factory
cd orca-software-factory
cp templates/dispatch-card.md /path/to/task/DISPATCH-CARD.md
cp templates/decisions.tsv /path/to/task/decisions.tsv
```

把 `SKILL.md` 当团队 SOP 使用，模板直接复制到任务工作目录。

### 4.5 方式 C：接入已有 Obsidian 知识库 / 记忆工厂

```bash
# 假定知识库根目录为 $VAULT
mkdir -p "$VAULT/02_方法/Skill/orca-software-factory"
cp -R SKILL.md README.md templates/ examples/ references/ \
  "$VAULT/02_方法/Skill/orca-software-factory/"
```

在 `$VAULT/02_方法/README.md` 的 Skill 表格加一行，指向 `Skill/orca-software-factory/README.md`，否则半年后没人知道它存在。

若宿主具备 `00_底座/记忆工厂/{signals,proposals,reviews,decisions,facts}/` 与 `_SOP.md`，Writeback 第 5 步走完整的 `signal → proposal → review → canonical`；没有记忆工厂时，降级为「变更提案 + 人工审批」，其余五步不受影响。

### 4.6 在代码仓启用 `verify-<app>` 硬要求

```bash
# Claude Code
mkdir -p .claude/skills/verify-<app>/features
cp <本包>/templates/verify-app-index.md .claude/skills/verify-<app>/SKILL.md

# Cursor
mkdir -p .cursor/skills/verify-<app>/features
cp <本包>/templates/verify-app-index.md .cursor/skills/verify-<app>/SKILL.md
```

按仓库实况填满六节（Launch / Doctor / Drive / Evidence / Cleanup / Helpers），在 `features/` 下为每个用户可见特性写 1 个文件（起步 3–5 个），再端到端自证一次：**启动 → doctor → 驱动至少 1 个 mapped 特性 → 抓证据 → 清理 → 确认清理后证据仍在**。未执行过的是草稿，不是交付物；代码变更后同步更新地图。

### 4.7 安装自检

```bash
test -f SKILL.md && echo "protocol: OK"
test -s templates/bootstrap-roles.md && echo "bootstrap: OK"
test -s templates/dispatch-card.md && echo "dispatch card: OK"
test -s templates/decisions.tsv && echo "decisions.tsv: OK"
test -s templates/verify-app-index.md && echo "verify-<app> skeleton: OK"
test -s examples/decisions-首轮实跑.tsv && echo "real-run evidence: OK"
orca bot item list >/dev/null 2>&1 && echo "orca CLI: OK" || echo "orca CLI: absent (degraded mode)"
```

判定标准：能跑 `orca bot list` 确认三者分离（或按 Step 0 补齐），并按模板写出含**可观测完成判据**的分派卡。

---

## 5. 功能架构

完整分层图、契约定义、数据流与状态机见 [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)。此处给出总览。

### 5.1 分层

```
Step 0 角色层  查现有 Bot → 提议补建或起一次性 worker → 三者分离
  │ Ready
L0 契约层    目标 + 完成判据 + 权限三栏 + 证据落点  → 分派卡
  │ Frame
L1 调度层    Chief / 协调者：分派、续做、串行合并队列
  │ Fan out（先隔离）
┌─┴────────────────┬────────────────┐
L2 实现层          L3 独立验证层     L4 运维校验层
worker / 专项 Bot  Test&Verifier    运维管家
独立 worktree      verify-<app>     部署漂移对账
                   特性地图自证
└────────┬─────────┴────────┬───────┘
         │ 三态回报 + 证据   │
L5 合并层  串行落盘，合并前后各跑全量闸门
  │
L6 记忆回流层  signal → proposal → review → canonical → bootstrap 重建 + lint
  │
L7 结构固化层  结构消除 > lint/CI 闸门 > 行为测试 > 文档提示
```

### 5.2 角色矩阵

| 环节 | 承担者 | 约束 | 产出 |
| --- | --- | --- | --- |
| 调度 / 分派 / 串行合并 | Chief（协调者） | 协调角色不持有执行；不自审提案 | 分派卡、合并队列、冲突记录 |
| 方案与边界 | Architect / PM&Design | 只定范围与边界 | 边界说明 |
| 实现 | FullStack 工程师 / 专项 worker | 每任务独立 worktree 或输出路径 | 代码 / 文档 + 三态回报 + 证据 |
| 独立验证 | Test&Verifier + PR 评审 | **不得由实现者兼任** | 真实验证证据、闸门结果 |
| 运维与部署校验 | 运维管家 | 环境检查 | 部署漂移对账 |
| 记忆回流 | Chief（curator）→ 库主审批 | 提议者不自审 | signal / proposal / canonical 更新 |

### 5.3 四类核心契约

1. **分派卡**：目标、done predicate、权限三栏、证据落点，四项缺一不可。
2. **回报契约**：`PASS` / `ISSUES` / `BLOCKED` + 证据路径；无证据的 `PASS` 无效。
3. **证据优先级**：真实运行产物 > 机器闸门 > `decisions.tsv`（`ts/phase/decision/why/evidence/result`，只追加不改写，evidence 写指针不写长文）。
4. **记忆回流契约**：执行中发现缺口 / 矛盾 / 摩擦 / 过期只追加 signal，不在执行过程中顺手改 canonical。

### 5.4 任务状态机

```
DRAFT → FRAMED → FANNED_OUT → VERIFYING → MERGING → WRITTEN_BACK → CORRECTED
   │         │           │            │           │            │
分派卡四项  独立 worker  三态回报     串行队列   canonical 同步   结构闸门
```
任一环节命中质量闸门即退回 `FRAMED` 或停手问人，不跨步推进。

---

## 6. 完整流程

逐步命令、输入输出与失败处理见 [`docs/WORKFLOW.md`](docs/WORKFLOW.md)。

### 步骤 0 · Bootstrap

先跑 `orca bot list`，对照 §角色矩阵标出缺位；按需 `orca bot create --offer`（需库主确认）或 `orca orchestration worker-start` 起一次性 worker。**协调者、实现者、独立验证者三者分离，独立验证者无降级**；未就绪不派工。详见 `templates/bootstrap-roles.md`。

### 步骤 1 · Frame

在 `orca bot item` 或 worker spec 里写死四件事；按 `separate-before-serializing-shared-state` 划清每个并行 worker 的写路径。判据里同时写明「谁判」。

**放行**：四项齐全，done predicate 含可观测状态，权限三栏无留白，写路径互不重叠。

### 步骤 2 · Fan out

```bash
orca orchestration worker-start --worktree new-child --repo <project> --agent claude --spec '<分派卡>'
orca orchestration send --to dispatch:<id> --subject '<标题>' --body '...'   # 续做已有 work
orca worktree ps
```

每个 brief 自带目标、范围、验证方法与回报格式；不新开与进行中 work 重叠的 worker。

**放行**：全部 worker 已启动且写路径互不重叠。

### 步骤 3 · Verify

代码仓按 §4.5 建 `verify-<app>` 与特性地图并自证；证据取真实运行产物 → 机器闸门 → `decisions.tsv`；由 Test&Verifier / PR 评审独立复核，实现者自报不算。知识库场景机器闸门示例：

```bash
python3 05_运转/自动化/scripts/vault_lint.py --quiet
python3 05_运转/自动化/scripts/check_refs.py --quiet
python3 05_运转/自动化/scripts/kb_lint.py --limit 0
python3 05_运转/自动化/scripts/build_bootstrap.py --all
```

**放行**：非实现者复核通过 + 证据可复跑 + 代码仓已端到端自证 + 长任务有决策轨迹。

### 步骤 4 · Merge

协调者按队列一次只落一个 worktree：合并前重跑该 worktree 验证 → 落盘 → 合并后跑全量闸门 → 下一个。冲突先停下来判，不强 rebase 覆盖。**无明确指示不执行 `git commit/push`**。

**放行**：全部串行落盘，合并前后闸门均绿，冲突有记录。

### 步骤 5 · Writeback

1. 追加 signal（只追加，不改 canonical）。
2. 写 proposal，写全卡片正文、依据与影响面；提议者不自审。
3. 库主审阅，或得到库主授权后由 Chief 代审普通条目；guidance 类只能库主本人批。
4. 批准后按 `_SOP.md` §4 六步发布：写卡片 → proposal `published` + 旧卡 `superseded` → signal `resolved` → 更新 `_索引.md` → 追加 `_变更日志.md` → 重建 bootstrap 并 lint。

**放行**：canonical、索引、变更日志、bootstrap 一致；`vault_lint` ERROR 0，死链 0。

### 步骤 6 · Correct

同一类纠正第二次出现，按最高可行层处理：① 结构消除（单一数据源、删旧路径、权限归位）→ ② lint / 脚本 / CI 闸门，报错里直接说出正确做法 → ③ 行为测试 → ④ 最后才写文档或提示。

每条新闸门必须在一个真实的历史错误上验证「它当时会失败」，并维护「规则 ↔ 执行者」对照表。

---

## 7. 权限表与质量闸门

### 7.1 权限表

| 自动（可逆、不对外） | 需人工确认 | 禁止 |
| --- | --- | --- |
| 读文件、查清单、只读检查、dry-run、写自己的 notes / signals | 合并到主分支、改规则 / 画像 / canonical 记忆、改自动化 prompt、启用无人值守发布或合并 | 对外发布、群发外部消息、批量删除、动 `.obsidian/`、写密钥进 vault 或配置、`git push` |

`never-block-on-the-human` 的边界：可逆工作不停下来问「要不要做」；不可逆动作（force-push、删生产数据、发外部消息）仍必须确认。

### 7.2 六条质量闸门（命中就停下来问人）

1. done predicate 里没有可观测状态（「优化一下」「跑通即可」）→ 退回重写。
2. 代码仓没有 `verify-<app>` 或特性地图，或生成后未端到端自证，或证据只有「能编译 / 单测过了」→ 补齐并换独立验证者复核。
3. 两个 worker 写同一个 worktree / 同一文件 / 同一 canonical 卡片 → 拆开再启动。
4. 命中权限表「需人工确认」或「禁止」→ 停手列选项，不先做后报。
5. 同一类纠正第二次出现却只打算改提示文案 → 按第 6 步选更高层结构。
6. 无人值守循环没有完成判据、没有停机条件、没有决策轨迹 → 不许启动。

### 7.3 常见错误

- 新增调度层解决已有工具能解决的问题 → 多一个故障点。
- 照搬未经本机验证的外部战绩与示例数字。
- 把绿 CI 当授权合并、把时长当完成条件。
- 协调者亲自接执行任务。
- 重复纠正只写进对话，下一轮一定重犯。
- 在插件缓存目录里改上游 Skill，升级即被覆盖。
- 写记忆时顺手改 canonical；提议者自审。

---

## 8. 模板、示例与实跑证据

| 文件 | 用途 |
| --- | --- |
| [`SKILL.md`](SKILL.md) | 主协议：角色映射、六步、权限表、6 闸门、7 常见错误 |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | L0–L7 分层、组件契约、角色矩阵、数据流、状态机 |
| [`docs/WORKFLOW.md`](docs/WORKFLOW.md) | 六步逐步操作、命令、出口条件、失败处理与检查清单 |
| [`docs/PACKAGE-MANIFEST.md`](docs/PACKAGE-MANIFEST.md) | 可复用组合包清单与三步上手 |
| [`templates/bootstrap-roles.md`](templates/bootstrap-roles.md) | Step 0 最小建队：查现有 Bot、提议补建、一次性 worker 替代、验收清单 |
| [`templates/dispatch-card.md`](templates/dispatch-card.md) | 分派卡骨架 |
| [`templates/decisions.tsv`](templates/decisions.tsv) | 追加式决策轨迹表头 |
| [`templates/verify-app-index.md`](templates/verify-app-index.md) | `verify-<app>` 与特性地图骨架 |
| [`examples/首轮实跑-2026-12-30.md`](examples/首轮实跑-2026-12-30.md) | 首轮真跑六步对照、机器证据、4 个真实踩坑 |
| [`examples/decisions-首轮实跑.tsv`](examples/decisions-首轮实跑.tsv) | 10 行真实决策轨迹样本 |
| [`references/SKILL-protocol-v1.md`](references/SKILL-protocol-v1.md) | 协议原版快照，便于对照迭代 |

首轮真跑机器证据（当场复跑）：

```
vault_lint.py --quiet      → ERROR 0 / WARN 3（基线 3 条，未新增）
check_refs.py --quiet      → wikilinks_broken=0 | md_links_broken=0
kb_lint.py --limit 0       → 死链 0 / 过时 0
build_bootstrap.py --all   → 四角色全部在 token 预算内
```

真实踩坑见 `examples/首轮实跑-2026-12-30.md`，包括 `INDEX-PINNED` 与 `MEM-SUPERSEDES` 的当场修复、`supersedes` 字段误替换、跨 Bot 写入被拒。

---

## 9. 边界与常见问题

- **单 Bot 一次能做完的小改要不要用？** 不需要。本协议只针对跨角色、需要独立验证和合并队列的交付。
- **没有这些 Bot / 没有 Orca 能用吗？** 可以。按 Step 0 用 `orca bot create --offer` 提议补建常驻角色，或用 `worker-start` 起一次性 worker；没有 Orca 则在所用平台指派三个独立角色 / 会话，保持写路径隔离、独立验证、串行合并三条不变。
- **没有记忆工厂能用吗？** 可以。Writeback 降级为「变更提案 + 人工审批」。
- **能不能自动合并 / 自动对外发布？** 不能。这两项永久在「需人工确认」或「禁止」栏，需库主明确授权。
- **为什么不把外部范例的战绩数字写进来？** 未在本机复核的数字不构成承诺；本包只写可复跑的机制和真实执行证据。

许可见 [`LICENSE`](LICENSE)。复用时请保留来源说明；不要把任何密钥、令牌、口令或内网 IP 写入产物。

---

## 10. Prompt 与 Bot 分配基础设施

这个仓库是**以后搭建所有基础设施的底座**：协议、Prompt、Bot 分配、验证规则、记忆结构都放在同一处，不从聊天记录里找。

### 10.1 资产总览

| 目录 | 内容 | 数量 |
| --- | --- | --- |
| `prompts/core/` | Orca 原生：主协议、分派卡、验证铁律、Correct 阶梯、记忆回流、夜班契约 | 6 组 |
| `prompts/pstack/` | `cursor/plugins/pstack` v0.15.51 全量：60 Skill（24 原则 + 36 技能）、2 subagent、10 篇官方 Guide | 626 文件 |
| `prompts/upstream/` | `poteto/noodle`、`poteto/brainmaxxing`、`poteto/how`、`verification-skill-example`、Playwright/Bombadil 用法卡 | 83 文件 |
| `prompts/vault/` | Obsidian 知识库 6 个 Skill（含本协议的 vault 版） | 6 组 |
| `references/obsidian/` | 软件工厂三篇笔记、库规则、记忆工厂 SOP、模板、14 个校验/分发脚本 | 50 文件 |
| `bots/` | 11 个真实 Orca Bot 的分配卡 + `manifest.json` | 12 文件 |
| `templates/` | 分派卡、验证骨架、**Bot 创建装配模板**、**Bot 分配卡模板** | 9 文件 |
| `scripts/` | `install-prompts.sh`、`verify-repo.sh`、`sync-upstream.sh` | 3 脚本 |

完整逐项目录见 [`prompts/INDEX.md`](prompts/INDEX.md)；**81 个 Skill / 提示词包 → 11 个 Bot 的全量归属对照**见 [`prompts/ROUTING.md`](prompts/ROUTING.md)（零无归属项，由 `scripts/verify-repo.sh` 强制校验）。pstack 的 60 个 Skill 已逐一分配给对应 Bot 的核心包或按需包，不是只堆在公共目录里。

### 10.2 建 Bot 时怎么分配提示词

1. 查 [`docs/BOT-ALLOCATION.md`](docs/BOT-ALLOCATION.md) 角色 × Prompt 矩阵，抄对应 `prompt_ids`。
2. 用 [`templates/bot-creation-prompt.md`](templates/bot-creation-prompt.md) 生成 `orca bot create --offer` 命令（`--purpose` 附 `prompt-pack: <bot-id>`），由库主点「Create bot」生效。
3. 安装到 Bot 目录与 Claude Code skills：

```bash
./scripts/install-prompts.sh --check          # 先看将写入什么
./scripts/install-prompts.sh                  # 全量安装
./scripts/install-prompts.sh --bot chief      # 只装一个角色
./scripts/verify-repo.sh                      # 完整性 + 权限规则 + 密钥扫描
```

4. 机器可读分配清单在 [`bots/manifest.json`](bots/manifest.json)；最小可运行集为 `chief` + `fullstack-engineer` + `test-verifier`（独立验证者无降级）。

### 10.3 上游重构说明

网传的 poteto 七步实际由四个独立仓库串成，本仓库按 Orca 现有体系重新编排，不新增 noodle 调度层也不新建 Matcha 主管：Chief 是调度者，Test&Verifier 持有独立验证，Obsidian 记忆工厂取代 brainmaxxing 成为长期记忆，`tender-master` / `tapd-autodev` 是真实夜班。逐条核查与仓库对应见 [`docs/UPSTREAM-REPOS.md`](docs/UPSTREAM-REPOS.md)、[`docs/INTEGRATION-PLAN.md`](docs/INTEGRATION-PLAN.md) 与 [`references/obsidian/notes/`](references/obsidian/notes/)。
