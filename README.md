# Orca 软件工厂

**一句话**：把跨角色、跨仓库的软件交付，拆成「分派 → 隔离实现 → 独立验证 → 串行合并 → 记忆回流 → 结构固化」六步，每一步有明确出口条件和可复跑证据；同时把协议、60+29 个上游 Skill 与 9 个 Bot 的提示词分配做成可安装的开源底座。

- **不造新调度层**：协调由现有 Chief + Orca 承担；`poteto/noodle` 仅作为可选执行后端参考。
- **不堆提示词**：108 项提示词/包按正本去重后，101 项逐一分配到 9 个 Bot，7 项同名副本保留原貌但标注不分配；`scripts/verify-repo.sh` 强制校验零遗漏、独立验证者分离、无密钥与个人姓名残留。
- **开源边界**：仅收录工程与协议资产，不含个人画像/上下文，且已剔除「内容创作」「商机情报」两个角色（这两个角色仍保留在库主私有工厂中）。

---

## 目录

- [0. 土豆姐怎么打造 / 我们怎么打造（有出处，不编）](#0-土豆姐怎么打造--我们怎么打造有出处不编)
- [1. 整个的系统架构图](#1-整个的系统架构图)
- [2. 业务流程图](#2-业务流程图)
- [3. 具体怎么使用](#3-具体怎么使用)
- [4. 每个 Bot 怎么交互](#4-每个-bot-怎么交互)
- [5. 核心契约与权限表](#5-核心契约与权限表)
- [6. Prompt 基础设施与正本去重](#6-prompt-基础设施与正本去重)
- [7. 模板、实跑证据与边界](#7-模板实跑证据与边界)

---

## 0. 土豆姐怎么打造 / 我们怎么打造（有出处，不编）

### 0.1 土豆姐公开材料里的真实做法

公开材料**不是单一软件**，而是四个独立仓库加一套方法论：

| 她做的 | 公开出处（可核对） | 原文关键约束 |
|---|---|---|
| 用 Go 写的 `noodle` 调度 agent：scheduler 读 backlog 写 orders，cook 在隔离 worktree 执行，合并串行、默认 `supervised` 需人批 | `poteto/noodle` v0.1.5（MIT）`README.md`、`INSTALL.md`、`.noodle.toml` | scheduler "never touches code"；`mode = "supervised"` |
| `pstack`：60 个 Skill（24 条 `principle-*` + 36 个技能），入口 `/poteto-mode` 带 22 套 playbook，另有 `/setup-pstack`、`/make-bot-ui`、`/correct`、`/create-verification-skill` | `cursor/plugins/pstack` v0.15.51（MIT，Lauren Tan）`README.md` | "throughput without quality is not a goal"；"Always pause for irreversible writes…" |
| 验证技能：读项目自身生成 `verify-<app>`（Launch / Doctor / Drive / Evidence / Cleanup + 功能地图），生成器先端到端证明至少 1 个功能才算交付 | `pstack/skills/create-verification-skill`、`poteto/verification-skill-example`（虚构示例，无 license） | "Green CI alone never authorizes a merge."；"'It compiles' is not evidence."；"the agent that judges a change is never the one that wrote it" |
| 错误固化到结构、`reflect`/`ruminate`/`meditate` 处理写不成静态规则的经验 | `pstack/skills/correct`、`principle-encode-lessons-in-structure`、`poteto/brainmaxxing`（MIT） | 聊天里纠正只帮一次运行；规则要落到能生效的最高层 |
| 夜班循环 | `pstack/docs/guide/07-overnight.md`、pstack README 的夜班指令 | "A loop that can't verify its own work only makes unchecked work faster."；不可逆动作仍需确认 |
| 老代码先用 `how` 搞清逻辑再改；浏览器驱动与属性测试 | `poteto/how`（MIT）、`microsoft/playwright`、`antithesishq/bombadil` | Bombadil 是属性测试，不是「破坏性测试」 |

**明确不采信的网传说法**：`poteto/verific` 仓库 404 不存在；「主管 Bot 叫 Matcha」查无此仓库；809→10,926 PR、15→227 人、回滚率 1/200 等数字未见公开原文（原帖返回 402 且链接截断）。逐条核查见 [`docs/UPSTREAM-REPOS.md`](docs/UPSTREAM-REPOS.md) 与 [`references/obsidian/notes/poteto软件工厂网传说法核查表.md`](references/obsidian/notes/poteto软件工厂网传说法核查表.md)。

### 0.2 我们怎么打造（在本机已有体系上整合，不是照搬）

| 决策 | 理由（本机事实） |
|---|---|
| **Chief + Orca 是主调度，不把 noodle 当新主管** | 本机已有 11 个 Orca Bot、`orca orchestration worker-start/send`、automations 和 Obsidian 记忆工厂；再叠一个 noodle 调度层只会多一个故障点。noodle 的 29 个执行期 Skill 与机制作为可选后端收录。 |
| **60 个 pstack Skill 全量 vendored，但不全量注入** | 按角色分配到 `core` / `on_demand`：Chief 18 核心、FullStack 18、Test&Verifier 18，其余按需加载，避免上下文污染。同名能力选唯一正本（[`docs/PROMPT-CANON.md`](docs/PROMPT-CANON.md)）。 |
| **独立验证权独占** | Test&Verifier 与 PR 评审持有 `create-verification-skill` / `maintain-verification-skill` / `core/verify-gate`；FullStack 工程师不得判自己通过。 |
| **Obsidian 记忆工厂取代 brainmaxxing 做长期记忆** | 已有 `signal → proposal → review → canonical → bootstrap → lint` 治理链、9 条 guidance、13 条结构决策与提议者不自审规则，比 `brain/` 目录更完整；brainmaxxing 仅作反思方法对照。 |
| **夜班接现有自动化** | `tender-master` Linear 无人值守与 `tapd-autodev` 已是真实夜班；本仓库只补「完成条件 + 证据 + 权限表 + 逃生口」契约，不直接改现网自动化 prompt（需库主拍板）。 |
| **正本去重 + 硬闸门** | `verify-repo.sh` 校验：manifest 引用存在、所有 Skill 有归属或列入正本去重表、9 个 Bot 无下线角色、独立验证者与实现者分离、无密钥/个人姓名、脚本可执行。 |

六步协议与每个 Prompt 的绑定关系见 [`docs/INTEGRATION-MAP.md`](docs/INTEGRATION-MAP.md)；资产盘点与三阶段落地顺序见 [`docs/INTEGRATION-PLAN.md`](docs/INTEGRATION-PLAN.md)。

---

## 1. 整个的系统架构图

```mermaid
flowchart TB
  subgraph SRC["上游来源（vendored，按正本去重）"]
    P["prompts/pstack<br/>60 Skill · 2 subagent · 10 Guide · MIT"]
    N["prompts/upstream/noodle<br/>29 执行期 Skill · 4 adapters · hooks"]
    B["prompts/upstream/brainmaxxing<br/>6 Skill · hooks · brain/"]
    H["prompts/upstream/how · verify-atlas 示例<br/>Playwright / Bombadil 用法卡"]
    V["prompts/vault + references/obsidian<br/>5 方法 Skill · 3 笔记 · 9 guidance · 13 决策"]
  end

  subgraph CORE["协议层（本仓库原生）"]
    K["SKILL.md + prompts/core/<br/>六步协议 · 验证铁律 · Correct 阶梯 · 记忆回流 · 夜班契约"]
    M["bots/manifest.json<br/>9 Bot × core / on_demand / 权限三栏"]
    R["prompts/ROUTING.md<br/>108 项全量归属：101 分配 + 7 正本去重"]
  end

  SRC -->|"install-prompts.sh 按角色装配"| M
  K --> M
  M --> R

  subgraph RUNTIME["Orca 运行时（9 个开源 Bot）"]
    CH["Chief<br/>协调 · 串行合并 · curator"]
    AR["Architect / PM&amp;Design<br/>方案与边界"]
    FS["FullStack 工程师<br/>独立 worktree 实现"]
    TV["Test&amp;Verifier / PR 评审<br/>独立验证（无降级）"]
    BI["Bug 调查 · 运维管家 · Suport Team<br/>定位 / 部署校验 / 分发初筛"]
  end

  R -->|"~/.orca/bots/&lt;dir&gt;/prompts/"| CH & AR & FS & TV & BI
  K -->|"~/.claude/skills/orca-software-factory/"| CH

  subgraph GATE["机器与证据闸门"]
    VER["verify-&lt;app&gt; + 特性地图<br/>真用户路径截图/录屏/响应体"]
    LINT["vault_lint · check_refs · kb_lint<br/>verify-repo.sh"]
    DEC["decisions.tsv（只追加）<br/>signals → proposals → reviews"]
  end

  CH -->|"分派卡"| AR & FS & BI
  AR -->|"边界说明"| CH
  FS -->|"commit + 自测"| TV
  TV -->|"PASS / ISSUES / BLOCKED"| CH
  VER --> TV
  LINT --> TV
  CH -->|"串行队列 + 库主确认"| MERGE["主分支合并与回写"]
  MERGE --> DEC
  DEC -->|"Correct 阶梯：lint/CI/结构"| LINT
```

**分层职责**

| 层 | 位置 | 职责 | 谁维护 |
|---|---|---|---|
| L0 协议 | `SKILL.md`、`prompts/core/` | 六步、权限三栏、验证铁律、Correct 阶梯、记忆回流、夜班契约 | 本仓库 |
| L1 原则与 playbook | `prompts/pstack/` | 24 原则 + 36 技能 + 22 套 playbook | 上游 MIT，`sync-upstream.sh` 同步 |
| L2 执行期工具 | `prompts/upstream/noodle/skills/` | worktree / testing / quality / adversarial-review / debugging 等 29 个 | 上游 MIT |
| L3 记忆方法 | `prompts/upstream/brainmaxxing/`、`prompts/vault/`、`references/obsidian/` | 反思四步、记忆工厂规则、软件工厂三篇笔记 | 上游 + 本机 vault |
| L4 Bot 分配 | `bots/manifest.json`、`bots/*.md` | 每个 Bot 的 `core` / `on_demand` / 权限边界 | 本仓库生成 |
| L5 运行时 | `~/.orca/bots/<dir>/prompts/`、`~/.claude/skills/orca-software-factory/` | 实际被 Bot 读取的安装产物 | `install-prompts.sh` |

---

## 2. 业务流程图

```mermaid
flowchart TD
  IN["入口：Linear / Items / Slack / TAPD / 手工分派卡"] --> S0
  S0["Step 0 Bootstrap<br/>orca bot list；三者分离：协调者 / 实现者 / 独立验证者"]
  S0 -->|"缺角色 → --offer 提议或 worker-start"| S0
  S0 -->|"就绪"| S1["Step 1 Frame<br/>Chief 写分派卡：目标 · done predicate · 权限三栏 · 证据落点"]
  S1 -->|"四项缺一 → 退回"| S1
  S1 --> S1B["需要方案？Architect / PM&amp;Design 定边界与用户路径"]
  S1B --> S2
  S1 -->|"小改动直派"| S2["Step 2 Fan out<br/>FullStack 在独立 worktree 实现；跑本地测试；不碰主分支"]
  S2 --> S3["Step 3 Verify（无证不合）<br/>Test&amp;Verifier 按 verify-&lt;app&gt; 驱动真用户路径；PR 评审独立复核"]
  S3 -->|"ISSUES / BLOCKED"| S2
  S3 -->|"PASS + 可复跑证据 + 库主确认"| S4["Step 4 Merge<br/>串行队列一次落一个 worktree；合并前后跑全量闸门；回写来源"]
  S4 --> S5["Step 5 Writeback<br/>signal → proposal → review → canonical → bootstrap → lint"]
  S5 --> S6{"同一类纠正<br/>出现第二次？"}
  S6 -->|"是"| S6Y["Step 6 Correct<br/>结构消除 > lint/CI 闸门 > 行为测试 > 文档提示；历史错误上验证会失败"]
  S6Y -->|"新闸门"| S3
  S6 -->|"否"| DONE(["交付完成"])
```

**任务状态机**：`DRAFT → FRAMED → FANNED_OUT → VERIFYING → MERGING → WRITTEN_BACK → CORRECTED`。任一闸门不通过即退回 `FRAMED` 或停手问人，不跨步推进。

---

## 3. 具体怎么使用

### 3.1 安装底座（Clone + 安装 Prompt 包）

```bash
git clone https://github.com/jwangkun/orca-software-factory.git
cd orca-software-factory

# 1) 检查完整性（60 pstack + 29 noodle + 9 Bot + 零无归属 + 权限分离）
./scripts/verify-repo.sh

# 2) 预演将要安装什么
./scripts/install-prompts.sh --check

# 3) 安装到 ~/.orca/bots/<bot>/prompts/ 与 ~/.claude/skills/orca-software-factory/
./scripts/install-prompts.sh
```

Claude Code 单独用协议时也可以只装核心：

```bash
mkdir -p ~/.claude/skills/orca-software-factory
cp -R SKILL.md templates examples docs references ~/.claude/skills/orca-software-factory/
```

### 3.2 首次跑一轮闭环

```bash
# Step 0：确认最小三角色（协调者 / 实现者 / 独立验证者）
orca bot list

# Step 1：写分派卡（四项缺一不可）
cp templates/dispatch-card.md ./DISPATCH-CARD.md
# 填：一句话目标 / 可观测完成判据 / 权限三栏 / 证据落点

# Step 2：起隔离 worker
orca orchestration worker-start \
  --worktree new-child --repo <project> --agent claude \
  --spec "$(cat DISPATCH-CARD.md)"

# Step 3：在目标项目建 verify-<app> 并端到端自证
mkdir -p .claude/skills/verify-<app>/features
cp templates/verify-app-index.md .claude/skills/verify-<app>/SKILL.md
# 填满 Launch / Doctor / Drive / Evidence / Cleanup / Helpers，
# features/ 下写 3–5 个用户可见特性，至少真跑通 1 个并留证

# Step 3：由非实现者复核（Test&Verifier / PR 评审）
# 验收格式：PASS | ISSUES | BLOCKED + 证据路径 + 复跑命令

# Step 4：库主确认后串行合并，回写来源
orca orchestration send --to dispatch:<id> --subject 'Verify result' --body '...'
```

### 3.3 知识库场景的机器闸门

```bash
python3 references/obsidian/scripts/vault_lint.py --quiet
python3 references/obsidian/scripts/check_refs.py --quiet
python3 references/obsidian/scripts/kb_lint.py --limit 0
python3 references/obsidian/scripts/build_bootstrap.py --all
```

### 3.4 新建一个 Bot 时如何配提示词

```bash
# 1) 查 docs/BOT-ALLOCATION.md 抄 role 的 prompt_ids，
#    用 templates/bot-creation-prompt.md 生成 --offer 命令
orca bot create --offer \
  --name '<Bot 名>' \
  --purpose '<职责一句话> ｜ prompt-pack: <bot-id>' \
  --watches '<输入信号>' \
  --does '<写入边界>' \
  --reports 'PASS | ISSUES | BLOCKED + 证据路径'

# 2) 库主点「Create bot」后安装该角色的 Prompt 包
./scripts/install-prompts.sh --bot <bot-id> --check
./scripts/install-prompts.sh --bot <bot-id>
```

新增角色必须同步 `bots/manifest.json`、`bots/<bot-id>.md`、`docs/BOT-ALLOCATION.md`，再跑 `./scripts/verify-repo.sh`（零无归属闸门会拦住漏分配的 Skill）。

### 3.5 可选：启用 noodle 执行后端与夜班

本仓库**不要求**运行 noodle；如需把 `poteto/noodle` 当可选执行后端，配置样例在 `prompts/upstream/noodle/noodle.toml.example`，Backlog adapter 在 `prompts/upstream/noodle/adapters/`。夜班前先过四道门槛（见 `prompts/core/overnight/PROMPT.md`）：亲手做过一轮、有工具信号、每阶段能自证能叫停、把反复失败变成了检查。生产部署、数据库迁移、登录支付永远留人工批准。

### 3.6 刷新上游

```bash
./scripts/sync-upstream.sh    # 从本机 pstack 缓存与 GitHub poteto 仓库刷新 vendored 副本
./scripts/verify-repo.sh
```

---

## 4. 每个 Bot 怎么交互

**通用协议**：给任何 Bot 派活，都通过分派卡（`templates/dispatch-card.md`）写明「目标 + 可观测完成判据 + 权限三栏 + 证据落点」；回报统一为 `PASS / ISSUES / BLOCKED + 证据路径 + 复跑命令`。Orca 宿主命令：`orca bot list`（确认角色）、`orca bot create --offer`（提议建 Bot）、`orca bot item list`（看任务）、`orca orchestration worker-start`（起一次性 worker）、`orca orchestration send --to dispatch:<id>`（续做）。

| Bot（`bot_id`） | 角色层 / 不可兼任 | 怎么给它派活（输入） | 它产出什么（输出） | 分配给它的 Prompt 包（详见 `bots/<id>.md`） |
|---|---|---|---|---|
| **Chief** (`chief`) | 协调者、串行合并、curator；不实现、不判独立验证 | 入口任务、backlog、待审批队列、其他 Bot 的三态回报 | 分派卡、串行合并队列、冲突记录、`signals/` 与 `proposals/`、`decisions.tsv` | `core/orca-factory`、`core/memory-loop`、`core/overnight`、`pstack/poteto-mode`、`pstack/principle-separate-before-serializing-shared-state`、`pstack/principle-never-block-on-the-human`、`vault/orca-software-factory`、18 核心 + 按需 |
| **FullStack 工程师** (`fullstack-engineer`) | 实现者；不判自己通过 | Chief 的分派卡 + 方案边界，指定独立 worktree | 代码 commit、本地测试输出、改动说明、三态回报 | `pstack/principle-prove-it-works`、`pstack/principle-fix-root-causes`、`pstack/tdd`、`pstack/how`、`pstack/correct`、`upstream/noodle/skills/{execute,worktree,commit,debugging,testing}`、18 核心 + 按需 |
| **Test&Verifier** (`test-verifier`) | **独立验证者（无降级）**；不写被验证的实现代码 | 实现者的 commit/worktree + `verify-<app>` + 特性地图 | `artifacts/verify-<date>/` 真用户路径证据、`PASS/ISSUES/BLOCKED`、复跑命令 | `core/verify-gate`、`pstack/create-verification-skill`、`maintain-verification-skill`、`principle-test-behavior-not-implementation`、`upstream/noodle/skills/{adversarial-review,quality}`、`upstream/tools/{playwright,bombadil}.md`、18 核心 + 按需 |
| **PR 评审** (`pr-reviewer`) | 第二验证者；不实现 | 待合并 PR / 验证证据包 | 只读评审清单、边界与领域风险 | `core/verify-gate`、`pstack/principle-model-the-domain`、`principle-boundary-discipline`、`interrogate`、`in-your-own-words`、`sharpen` |
| **Bug 调查** (`bug-investigator`) | 定位者；不直接合并修复 | 复现步骤、日志、报错、异常指标 | 复现路径、根因报告、受影响面 | `core/correct-loop`、`pstack/figure-it-out`、`how`、`why`、`principle-fix-root-causes`、`upstream/noodle/skills/{oops,debugging}` |
| **Architect** (`architect`) | 方案层；不接实现 | 非平凡改动的边界与约束问题 | 架构方案、状态图、不可逆改动清单 | `pstack/architect`、`principle-foundational-thinking`、`principle-redesign-from-first-principles`、`principle-exhaust-the-design-space`、`principle-boundary-discipline`、`statechart` |
| **PM&Design** (`pm-design`) | 产品层；不定技术合并 | 需求、用户问题、体验约束 | spec / PRD / UX 决策、`refine` 后的范围 | `pstack/principle-experience-first`、`principle-model-the-domain`、`reframe`、`teach`、`no-prose`、`technical-writing`、`vault/design-buddy`、`upstream/noodle/skills/refine` |
| **运维管家** (`ops-steward`) | 运维层；不绕过库主做不可逆发布 | 巡检请求、环境对账、worktree 清理、部署校验 | 漂移对账、幂等操作结果、风险清单 | `core/overnight`、`pstack/principle-make-operations-idempotent`、`automate-me`、`blast-radius`、`show-me-your-work` |
| **Suport Team** (`support-team`) | 分发初筛；不改 canonical 记忆 | Slack 消息、待读内容、外部输入 | 判域、摘要、分发建议、待分类清单 | `pstack/principle-never-block-on-the-human`、`principle-minimize-reader-load`、`vault/inbox-triage`、`vault/read-buddy` |

**交互示例（给 Test&Verifier 派一次独立验收）**：

```markdown
- 目标：对 <project> 的 PR #<n> 按 verify-<app> 做独立验收
- 完成判据：按 features/<name>.md 真实驱动页面，产出
  artifacts/verify-<date>/<name>.png 与复跑命令；由你（非实现者）重跑确认
- 权限：自动=只读复核与取证；需库主确认=放行合并；禁止=修改实现代码或放宽判据
- 回报：PASS | ISSUES | BLOCKED + 证据路径 + 复跑命令
```

**最小可运行集**：`chief` + `fullstack-engineer` + `test-verifier`。无 Orca 宿主时，在所用平台指派三个独立角色/会话，保持「写路径隔离、独立验证、串行合并」三条不变。

---

## 5. 核心契约与权限表

### 5.1 四类契约

1. **分派卡**：目标、done predicate、权限三栏、证据落点，四项缺一不可。
2. **回报契约**：`PASS` / `ISSUES` / `BLOCKED` + 证据路径；无证据的 `PASS` 无效。
3. **证据优先级**：真实运行产物（截图/录屏/响应体/日志/落库行） > 机器闸门（lint / typecheck / test / vault_lint / check_refs / kb_lint） > `decisions.tsv`（`ts/phase/decision/why/evidence/result`，只追加）。
4. **记忆回流**：执行中只追加 signal，不在执行过程中顺手改 canonical；`signal → proposal → review → canonical → bootstrap → lint`，提议者不自审。

### 5.2 权限表（全局生效）

| 自动（可逆、不对外） | 需库主确认 | 禁止 |
|---|---|---|
| 只读检查、独立 worktree 写入、本地测试、写 `signals/`、取证并报告 `PASS/ISSUES/BLOCKED` | 合并主分支、改规则 / guidance / 画像 / canonical、改自动化 prompt、部署 / 数据库迁移 / 登录支付相关、对外发布 | 实现者判自己通过、跳过独立验证、绕过库主 `git push`、批量删除、写密钥或内网 IP 进产物 |

`never-block-on-the-human` 的边界：可逆工作不停下来问「要不要做」；不可逆动作仍必须确认。

### 5.3 六条质量闸门

1. done predicate 没有可观测状态 → 退回重写。
2. 代码仓没有 `verify-<app>` / 特性地图，或生成后未端到端自证，或证据只有「能编译 / 单测绿」 → 补齐并换独立验证者。
3. 两个 worker 写同一 worktree / 同一文件 / 同一 canonical 卡片 → 拆开再启动。
4. 命中「需人工确认」或「禁止」 → 停手列选项，不先做后报。
5. 同一类纠正第二次出现却只改提示文案 → 按 Correct 阶梯选更高层（结构消除 > lint/CI > 行为测试 > 文档）。
6. 无人值守循环没有完成判据、停机条件、决策轨迹 → 不许启动。

---

## 6. Prompt 基础设施与正本去重

### 6.1 资产总览

| 目录 | 内容 | 文件数 |
|---|---|---|
| `prompts/core/` | Orca 原生：主协议、分派卡、验证铁律、Correct 阶梯、记忆回流、夜班契约 | 8 |
| `prompts/pstack/` | `pstack` v0.15.51 全量：60 Skill、2 subagent、10 篇 Guide、README、MIT LICENSE | 628 |
| `prompts/upstream/` | `noodle` 29 Skill + 4 adapters + hooks + 文档、`brainmaxxing`、`how`、`verify-atlas` 示例、Playwright/Bombadil 用法卡 | 203 |
| `prompts/vault/` | Obsidian 5 个方法 Skill | 13 |
| `references/obsidian/` | 软件工厂三篇笔记、库规则、记忆工厂 SOP / policy / 9 guidance / 13 结构决策、模板、14 个脚本 | 72 |
| `bots/` | 9 个 Bot 分配卡 + `manifest.json` + `README.md` | 11 |
| `templates/` | 分派卡、验证骨架、决策轨迹、**Bot 创建装配模板**、**Bot 分配卡模板** | 6 |
| `scripts/` | `install-prompts.sh`、`verify-repo.sh`、`sync-upstream.sh` | 3 |

逐项索引见 [`prompts/INDEX.md`](prompts/INDEX.md)；**108 项全量归属表**见 [`prompts/ROUTING.md`](prompts/ROUTING.md)；9 个 Bot 分配矩阵见 [`docs/BOT-ALLOCATION.md`](docs/BOT-ALLOCATION.md)；机器清单见 [`bots/manifest.json`](bots/manifest.json)。

### 6.2 正本去重（不是简单堆进一个目录）

五个上游存在同名 Skill。本仓库按 [`docs/PROMPT-CANON.md`](docs/PROMPT-CANON.md) 选唯一正本，其余 7 个副本保留上游原貌但**不分配给任何 Bot**，避免同一能力被两套提示词同时注入：

| 能力 | 正本 | 不分配的参考副本 |
|---|---|---|
| `reflect`、`unslop` | `prompts/pstack/skills/` | `prompts/upstream/noodle/skills/`（及 brainmaxxing 的 `reflect`） |
| `brain`、`meditate`、`plan`、`review`、`ruminate` | `prompts/upstream/brainmaxxing/` | `prompts/upstream/noodle/skills/` |

### 6.3 校验命令

```bash
./scripts/verify-repo.sh
# OK pstack=60 noodle=29 bots=9 prompts=854 vault=72 superseded=7
```

覆盖：manifest 路径存在性、9 个 Bot 分配卡齐全、已下线角色不存在、独立验证者与实现者分离、所有 Skill 有归属或列入正本去重表、三篇 Obsidian 笔记与许可文件齐全、密钥与个人姓名扫描、脚本可执行位。

---

## 7. 模板、实跑证据与边界

| 文件 | 用途 |
|---|---|
| [`SKILL.md`](SKILL.md) | 主协议全文：角色映射、六步、权限表、6 闸门、7 常见错误 |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | L0–L7 分层、组件契约、状态机 |
| [`docs/WORKFLOW.md`](docs/WORKFLOW.md) | 逐步操作、命令、出口条件与失败处理 |
| [`docs/INTEGRATION-MAP.md`](docs/INTEGRATION-MAP.md) | 六步 × Prompt × Bot × 证据的集成映射，及与土豆姐公开的逐项对应 |
| [`docs/PROMPT-CANON.md`](docs/PROMPT-CANON.md) | 正本选择与同名去重规则 |
| [`docs/UPSTREAM-REPOS.md`](docs/UPSTREAM-REPOS.md) | 网传七步与真实开源仓库逐条核对 |
| [`examples/首轮实跑-2026-12-30.md`](examples/首轮实跑-2026-12-30.md) | 首轮真跑六步对照、机器证据与 4 个真实踩坑 |
| [`templates/dispatch-card.md`](templates/dispatch-card.md) | 分派卡骨架 |
| [`templates/bot-creation-prompt.md`](templates/bot-creation-prompt.md) | 建 Bot 时的 Prompt 装配模板 |

首轮真跑机器证据（当场复跑）：

```
vault_lint.py --quiet      → ERROR 0 / WARN 3（基线 3 条，未新增）
check_refs.py --quiet      → wikilinks_broken=0 | md_links_broken=0
kb_lint.py --limit 0       → 死链 0 / 过时 0
build_bootstrap.py --all   → 四角色全部在 token 预算内
```

**边界**：不新增调度层、不擅自新建 Bot、不改现网 Bot 的既有 SOUL 与自动化 prompt；不承诺未在本机复核的外部战绩数字；合并主分支、改规则/画像/canonical、对外发布仍需库主确认。许可见 [`LICENSE`](LICENSE)，第三方 vendored 内容按各自原许可（[`prompts/INDEX.md`](prompts/INDEX.md)）。复用时保留来源说明，不要把任何密钥、令牌、口令或内网 IP 写入产物。
