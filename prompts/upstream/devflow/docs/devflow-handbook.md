# Claude Code DevFlow 多智能体工作流手册

> 适用资产：本目录 `claude/`（DevFlow 规则包：`rules` / `agents` / `commands` / `runtime` / `checklists` / `assets` / `skills` / `workflows`）
> 本文档目标：把这套「AI 自动化研发流水线」从设计理念到每个文件的职责、每个阶段的输入输出、
> 每条门禁与路由规则完整拆开讲清楚，可直接作为二次开发、移植与审计的参考。

---

## 目录

1. [总览：这套工作流是什么](#1-总览这套工作流是什么)
2. [资产文件地图](#2-资产文件地图)
3. [核心设计理念](#3-核心设计理念)
4. [阶段模型与状态机](#4-阶段模型与状态机)
5. [逐阶段详解](#5-逐阶段详解)
6. [路由表与事件驱动](#6-路由表与事件驱动)
7. [workflow-state.json 状态规范](#7-workflow-statejson-状态规范)
8. [角色（Agent）详解](#8-角色agent详解)
9. [命令（Commands）详解](#9-命令commands详解)
10. [门禁（Checklists）详解](#10-门禁checklists详解)
11. [Skill 依赖](#11-skill-依赖)
12. [上下文工程：这套设计如何省 token](#12-上下文工程这套设计如何省-token)
13. [产物目录与审计模型](#13-产物目录与审计模型)
14. [两条路径的完整时序图](#14-两条路径的完整时序图)
15. [落地边界与检查要点](#15-落地边界与检查要点)

---

## 1. 总览：这套工作流是什么

DevFlow 是一条**由主 Claude Code 线程编排、多角色 subagent 执行**的研发流水线，把一个
需求从"一句话"推进到"代码 + 审查 + 测试 + 知识沉淀 + 汇总报告"。

三个最重要的结构特征：

1. **一个状态文件驱动一切**：`artifacts/{task_slug}/workflow-state.json` 是唯一的持久化
   状态。阶段交接、中断恢复、失败重试、审计回溯全部基于它。
2. **两条执行路径**：Phase 0 做大小判定（`size_class`）——
   - `small` → **SOLO 路径**：单个 solo-developer 串行跑完 7 步；
   - `medium/large` → **multi 路径**：7 个阶段、6 种角色依次派发。
3. **三个门禁**（`manual_gates`）：`TASK-02_completed`（方案）、
   `CODE-REVIEW_passed`（审查）、`TASK-04_completed`（测试）是三个必须经过判断的节点。
   人工模式下逐门等待确认；自动模式下由主线程与自动裁决器按证据给出放行、打回或升级，
   并把门名、结论、原因与证据路径写入 `decisions[]` 的 `gate_decision`；其余阶段按
   `routing_table` 自动流转。

角色与阶段的对应关系（multi 路径）：

```
main(需求澄清) → architect(方案) → developer(编码) → code-reviewer(审查)
              → test-engineer(测试) → knowledge-engineer(知识沉淀) → leader(汇总)
```

---

## 2. 资产文件地图

```
claude/  （部署到项目后位于 .claude/）
├── rules/                          # 规则层：每个角色加载"global + 角色 + 语言/领域"规则
│   ├── global.md                   #   G1-G8 总协议（资产边界/配置优先/产物本地化/模式不可切换/不越权/目录所有权/状态交接/主线程调度）
│   ├── architect.md                #   方案先行、调研顺序、方案边界、execution-plan YAML 格式、API 文档任务强制
│   ├── developer.md                #   方案遵循、最小修改（白名单制）、编码规范、防覆写
│   ├── code-review.md              #   P0/P1/P2 三级判定、SQL 审查要点、报告格式、Plan 完成度检查
│   ├── tester.md                   #   按风险选测试层级、沿用项目体系、真实执行、产物输出
│   ├── knowledge-engineer.md       #   必经 skill、追加不覆盖、触发时机
│   ├── leader.md                   #   只做最终汇总、读取真实产物路径、不审核不越权
│   ├── sql-standard.md             #   SQL 参数化/索引/分页/事务/DDL/数据安全 7 组规范
│   └── lang-golang.md              #   Go 语言规范（格式化/错误处理/命名/控制结构/单测）
├── agents/                         # 角色层：7 个 subagent 定义（含 frontmatter: model, permissionMode）
│   ├── devflow-solo-developer.md
│   ├── devflow-architect.md
│   ├── devflow-developer.md
│   ├── devflow-code-reviewer.md
│   ├── devflow-test-engineer.md
│   ├── devflow-knowledge-engineer.md
│   └── devflow-leader.md
├── commands/                       # 命令层：12 个 slash 命令（启动/单阶段/状态/恢复/中止/git）
├── workflows/devflow.md            # 入口说明：规则包边界 + Claude Code 运行方式 + 恢复检查
├── runtime/
│   ├── start-workflow.md           # 启动协议（Step 0-7 完整流程）
│   └── workflow-state-spec.md      # 状态文件 schema + 读写权限 + 操作规范 + 中断恢复
├── checklists/
│   ├── gate-task-03.md             # TASK-03 门禁参考件（运行时由 CODE-REVIEW Step 0 一次校验）
│   └── gate-code-review.md         # CODE-REVIEW 硬门禁清单
├── assets/
│   ├── devflow.defaults.yaml       # 核心配置：routing_table / manual_gates / 并行度 / token 优化开关
│   ├── workflow-state-template.json# 状态文件模板（v1.3）
│   └── sub-developer-prompt.md     # sub-developer 派发 prompt 模板（硬约束 + 工作流程 + 局部报告格式）
├── skills/
│   ├── brainstorming/              # 需求澄清（TASK-01 必经）
│   ├── tech-design/                # 技术方案撰写（TASK-02 调用）
│   ├── writing-plans/              # 通用实现计划（devflow 路径下不调用）
│   ├── knowledge-distillation/     # 知识沉淀（TASK-05 必经，禁止手写替代）
│   └── agent-observability/        # 可观测性：hook 埋点收集工具延迟/token/成本，devflow-aware 发射 stage_transition
├── docs/devflow-handbook.md        # 本文
└── settings.local.json             # 最小权限示例
```

**资产边界规则（G1）**：工作流启动时从 `.claude/` 读取配置、规则与角色定义；
运行期产物只写 `artifacts/`，不把 `.claude/` 当作业务代码的运行期依赖。

---

## 3. 核心设计理念

### 3.1 单一事实源：workflow-state.json 是唯一通道

角色之间**不直接通信**。所有交接通过"写回 JSON + 返回紧凑事件"完成：

- 每个角色完成阶段后向主线程返回 ≤500 字的结构化报告
  （必含 `event / stage / status / next_target / artifact_paths` + 1-3 条关键决策摘要）；
- 主线程按 `routing_table` 决定下一步；
- `decisions[]` 数组是只增不改的审计日志（每次派发、降级、门禁裁决都追加一条）。

### 3.2 职责隔离：目录所有权 + 角色不越权

产物目录按阶段划分，只有对应角色可写正式产物（global.md 的 G6.4 表格）：

| 目录 | 所属阶段 | 允许写入者 |
|------|---------|-----------|
| `01-requirement/` | TASK-01 | main |
| `02-design/` | TASK-02 | architect |
| `03-code/` | TASK-03 / CODE-REVIEW | developer、code-reviewer |
| `04-e2e/` | TASK-04 | test-engineer |
| `05-knowledge/` | TASK-05 | knowledge-engineer |

跨阶段要传素材，必须写到 `03-code/*-draft.md` / `*-source.md`，由下游阶段转正。
这条规则同时出现在 global.md、developer.md（Step 2 校验 4）和 gate-code-review 里——
**同一约束在三处冗余声明**，是这套设计有意为之的"多守门人"模式。

### 3.3 白名单制文件边界

architect 产出的 `execution-plan.md` 里，每个并行任务（PT）带 `files_whitelist`
（允许改的文件列表）。后续所有环节做三层校验：

1. **developer Step 2**：所有 PT 的 whitelist 互斥（无重复路径）→ 否则打回 TASK-02；
2. **developer Step 4.1**：实际变更文件 ⊆ 全部 whitelist 并集 → 越界即撤销 + PT 标记 fail；
3. **code-reviewer Step 0.1**：审查前再独立重做一遍越界检查 → 越界直接 FAILED。

### 3.4 门禁、模式锁与自动裁决

- `run_mode`（auto/manual）在 Phase 0 判定后**不可中途切换**（G4），无法确认时默认回退 manual；
- 三个 `manual_gates` 是显式卡点：方案、审查、测试。人工模式下逐门等待确认；自动模式下
  由主线程与自动裁决器按证据裁决：`auto_pass`（证据齐全，放行）、`auto_bounce`
  （证据缺口，带原因打回且 `retry_count < 2`）、`escalate`（重试超限或命中红线，
  升级 `waiting_confirmation` 并通知人）；
- 自动裁决器安装在主线程七步协议的第 5 步「检查产物」之后、第 6 步「写回并派发」之前，
  每次裁决向 `decisions[]` 追加 `gate_decision`（门名、结论、原因、证据路径）；
  未放行不得进入下一步；
- TASK-01 有**硬性澄清门禁**：即使需求看起来足够完整，也必须向用户发起一次澄清或确认
  （无人值守场景以工单书面验收 + 可审计裁决作为放行依据），没有明确边界不得进入 TASK-02。

### 3.5 经验库自我迭代

仓库里的 `LESSONS.md` 是这套流程的上层进化机制：每晚复盘当天 commit，
"seen 3 次"的经验升级进 `docs/code-standards.md`，再被 guard test 固化成会红的测试。
工作流本身管"一个需求怎么走完"，LESSONS 管"流程为什么会走错"。

### 3.6 降级要留痕

只有 `Agent` 工具确实不可用时才允许主线程内联执行某阶段，且必须在 `decisions[]`
写 `codex_agent_spawn_unavailable` 记录原因。降级是例外，必须可审计。

---

## 4. 阶段模型与状态机

### 4.1 阶段定义（状态模板 v1.3 的 stages）

| 阶段 | executor | 说明 | 产物 |
|------|----------|------|------|
| PHASE-0 | main | 初始化 + 大小判定（不经过任何角色） | `01-requirement/phase0-scan.md`（m/l）或 `requirement-report.md`（s） |
| SOLO | solo-developer | 仅 small 启用，否则保持 skipped | `01-solo/solo-report.md` + `workflow-summary.md` + 全局知识 |
| TASK-01 | main | 需求分析 + brainstorming 澄清（主线程亲自做，禁止委托） | `01-requirement/requirement-report.md` |
| TASK-02 | architect | 技术方案 + 执行计划（双产物） | `02-design/tech-design.md` + `execution-plan.md` |
| TASK-03 | developer | 并行派发 sub-developer 落地代码 | `03-code/change-report.md`（+ 条件性的 `api-docs.md`） |
| CODE-REVIEW | code-reviewer | 前置硬校验 + 逐文件审查 | `03-code/review-report.md` |
| TASK-04 | test-engineer | 按项目现有测试体系补测并执行 | `04-e2e/test-report.md` + `added-cases.md` |
| TASK-05 | knowledge-engineer | 调 skill 提炼知识，阶段摘要 + 全局知识双落盘 | `05-knowledge/knowledge-report.md` + `{ARTIFACTS_ROOT}/knowledge/{task_slug}.md` |
| summary | leader | 仅 medium/large：最终汇总 | `workflow-summary.md` |

### 4.2 状态流转（单阶段）

```
pending → in_progress → completed → passed / failed
pending → skipped            （不适用的阶段，如 medium 路径的 SOLO）
failed  → in_progress        （retry_count < 2 时重试，否则暂停报用户）
```

每个阶段可携带的字段（模板 + spec 定义）：`status / executor / description /
artifact_path / artifact_http / review_result / review_comment / retry_count /
started_at / completed_at / self_check`；TASK-02 额外有 `execution_plan_path`；
TASK-03 额外有 `parallel_tasks_summary / api_docs_path / api_docs_generated`。

### 4.3 顶层事件（last_event 取值）

```
workflow_initialized（Phase 0 结束）
TASK-01_completed → architect
TASK-02_completed → developer
TASK-03_completed → code-reviewer
CODE-REVIEW_passed → test-engineer
CODE-REVIEW_failed → developer（带 P0+P1 问题摘要作 last_error）
TASK-04_completed → knowledge-engineer
TASK-05_completed → leader
workflow_completed → main
SOLO_overflow → main（强制重新判定为 medium/large）
*_failed → 原执行角色（retry）
```

---

## 5. 逐阶段详解

### 5.0 Phase 0（main 直接执行）

`runtime/start-workflow.md` Step 1-2：

1. 读三份配置：`devflow.defaults.yaml`、`workflow-state-spec.md`、`rules/global.md`；
2. 从需求生成 `TASK_SLUG`，创建 `artifacts/{slug}/` 及五个阶段目录 + `01-solo/`；
3. 从模板创建 `workflow-state.json`，填 `task_id / task_slug / workspace_root / artifacts_dir / created_at / updated_at`；
4. 解析需求、扫代码/协议/文档/测试入口，按**改动量 + 影响模块数 + 风险等级**判 `size_class`；
5. **关键防误判细节**：small 直接写 `requirement-report.md`；medium/large 只写
   `phase0-scan.md`——因为下游用"requirement-report.md 是否存在"判断 TASK-01 完成度，
   提前创建会让 TASK-01 被误判已完成；
6. `last_event = "workflow_initialized"`。

### 5.1 TASK-01 需求分析（main 亲自做，两步走）

这是整套设计里对"上下文经济学"最讲究的一步（start-workflow.md Step 3.5 + 3.6）：

**Step 0 — 调研外派**：主线程不亲自大规模读代码，而是派发一个 explorer 只读 agent，
回收 ≤500 字的结构化摘要（四段：相关模块与文件 / 影响面 / 技术约束与风险 / 初步实现方向 1-2 条）。
约束：read/search 合计 ≤15 次；单文件只读关键片段 ≤200 行；禁止回传大段源码。
——目的是避免一次性调研结果在后续 6+ 次派发中被反复重放。

**Step 1 — brainstorming 必经**：调用 `superpowers:brainstorming` skill；
宿主没有注入时，读取 `.claude/skills/brainstorming/SKILL.md` 执行，并由主线程注入项目覆盖约束：
- 输出固定到 `01-requirement/requirement-report.md`（不写 `docs/superpowers/specs/`）；
- 不提交 git、不调用 `writing-plans`；
- 报告必含：AI 代码/上下文分析、澄清 Q&A、收敛结论、纳入范围、排除范围、成功标准、风险、待确认问题。

**Step 2 — 一次明确的澄清或确认（硬门禁）**：
- 有歧义 → 提一个具体问题，等回答；
- 无歧义 → 复述边界/成功标准/排除范围，问"是否确认"；
- 用户明确确认前，禁止写 `TASK-01_completed`。无人值守场景下，若工单已给出可验收的
  期望行为与边界，则由自动裁决器按证据决定放行或升级，并写入 `gate_decision`。

**Step 3.6 — 上下文压缩检查点（进派发循环前必做）**：
`multi.compact_after_brainstorming`（默认 true）触发时：
- 支持 `/compact` 的运行时 → 显式压缩，只留【派发交接卡】；
- 不支持 → 显式输出并锚定交接卡（≤200 字：task_id/slug/size_class、两个路径、
  需求报告路径、当前 last_event/next_target）。
- 此后派发循环只依赖「交接卡 + workflow-state.json + requirement-report.md 按需回读」，
  不再引用调研/对话原文。

### 5.2 TASK-02 架构（architect）

- 启动协议：读派发 prompt → 读 state-spec → 读 JSON → 校验 `size_class != small` →
  加载 `global + architect + lang-golang`（Go 项目）→ **rules 审计**：把实际加载的规则
  列表写进 `workflow-state.json.rules_loaded.architect`；`last_error` 非空则据此改进。
- 双产物：
  1. `tech-design.md`：调用 `tech-design` skill（Mermaid 图、方案取舍要说明"为什么选 A 不选 B"、
     估算数据要标来源）；
  2. `execution-plan.md`：**格式强制**（architect.md Rule 4）——`parallel_tasks` 扁平 YAML
     列表，PT 之间无依赖、`files_whitelist` 互斥；禁止串行步骤式 plan。
- **Rule 5（API 文档任务强制）**：方案涉及新增/修改 HTTP API 时，`parallel_tasks` 中
  必须含一个 API 文档子任务（产物 `03-code/api-docs.md`，列全路由/方法/请求响应/鉴权/错误码）。
- 完成 → `TASK-02_completed` → routing 到 developer；`manual_gates` 含 TASK-02_completed，
  人工模式等待确认，自动模式由自动裁决器按证据放行、打回或升级。

### 5.3 TASK-03 编码（developer，最复杂角色）

启动协议同 5.2，加载 `global + developer + lang-golang + sql-standard`。

工作流程（`agents/devflow-developer.md`）：

1. **读方案 + 计划**：tech-design.md（语义锚）+ execution-plan.md（派发驱动）。
2. **files_whitelist 互斥校验**（含阶段目录所有权检查：whitelist 出现 `04-e2e/`、
   `05-knowledge/` → 打回 TASK-02 让 architect 改成 `03-code/*-draft.md`）。
3. **并行派发 sub-developer**（核心机制 ⭐⭐）：
   - **单条 assistant message 内并行 spawn 全部 PT**（N 个 sub-developer，
     N ≤ `max_parallel_sub_developers`，默认 6）；
   - 每个 sub-developer 的 prompt 来自 `assets/sub-developer-prompt.md` 模板，
     硬约束四条：只能改 whitelist 文件 / 严禁读写 workflow-state.json /
     不得再 spawn / 不得 dispatch；
   - sub-developer 干完活输出**局部变更摘要**（文本：files_changed / acceptance_check /
     self_check: compile,lint,security / notes），然后自然结束 turn；
   - sub-developer **不写回 JSON**，只有主 developer 有 JSON 写权。
4. **汇总 + 三重硬校验**（Step 4，全部必做）：
   - 4.1 越界检查：实际变更 ⊆ whitelist_union，越界文件撤销 + 对应 PT 标 fail + 写 last_error；
   - 4.1.1 阶段目录检查（TASK-03 产物不得进 04/05 目录）;
   - 4.2 **acceptance 完成度验证**：逐 PT 逐 acceptance 项 `verify(criterion)`
     （读代码/跑命令）→ FAIL 先尝试修复 → 仍 FAIL 则 PT 标记 incomplete，
     整体发 `TASK-03_failed` 自行打回重试。验证结果写进 change-report 的
     **Acceptance 验证结果表格**（PT × 验收点 × PASS/FAIL × 说明）。
5. 主 developer 自检：整体编译 + 安全自检 + 变更范围确认。
6. **change-report.md**：并行任务摘要 / 变更文件清单 / 方案映射 / Acceptance 表格 / 自检结果 / 遗留事项。
7. **Step 6.5 条件产物 api-docs.md**：涉及 HTTP API 增删改时必须生成。
   质量硬要求 5 条：枚举值全列、所有场景覆盖（正常+边界+错误）、字段说明完整、
   错误码全覆盖、前端集成友好（调用示例 + 认证配置 + 分页示例）。
   写 `stages.TASK-03.api_docs_generated`。
8. **Step 6.9 产物完整性自检**（dispatch 前硬校验）：change-report 缺失 → TASK-03_failed；
   `api_docs_required=true` 但 api-docs 缺失 → 立即执行 Step 6.5，禁止跳过。
9. 写回 JSON：`TASK-03_completed` → next_target = code-reviewer，直接进入审查。

**处理 CODE-REVIEW 打回**：读 review-report 问题列表 → P0+P1 全修（P2 可选）→
更新 change-report（附修复前后对比）→ **同步校验 api-docs**（接口契约变了必须更新，
没变则注明"API 文档无需变更"）→ 重新发 `TASK-03_completed`。

### 5.4 CODE-REVIEW（code-reviewer）

前置 Step 0 一次完成三项硬校验：越界检查（实际变更 ⊆ whitelist 并集）、
acceptance 完成度（验证表无 FAIL）、产物完整性（涉 API 变更时 api-docs.md 必须存在非空，
缺失 = P0，直接 FAILED）。

审查维度（对照 `rules/code-review.md` 的优先级表）：

| 级别 | 内容 |
|------|------|
| P0 严重 | 安全漏洞（SQL 注入/XSS/CSRF/硬编码凭证/未授权）、数据安全 |
| P1 一般 | 性能（N+1/缺索引/全表扫描/内存泄漏）、错误处理、功能缺陷、Plan 完成度 |
| P2 建议 | 规范、可维护性 |

判定：**任一 P0 或 P1 → FAILED**；仅 P2 或干净 → PASSED。

R6 特殊条款：对照 execution-plan 每个 PT 的 acceptance 检查 change-report 的验证表——
缺失、FAIL、项数不一致，都算 P1。
API 文档质量也是审查维度（路径/字段/枚举/错误码与实际代码一致性；
打回重提交时重点校验 api-docs 是否随修复同步）。

产物 `03-code/review-report.md`（PASSED/FAILED + 统计 + 按 P0/P1/P2 分组的问题清单，
每条含 文件:行号/类别/描述/建议修复）→ `CODE-REVIEW_passed/failed`。

审查门上的裁决器读取 `review-report.md`、`review_result` 与 P0/P1/P2 清单：
存在 P0/P1 必须打回；结论与产物矛盾、或命中 P0 安全红线时升级人工。

### 5.5 TASK-04 测试（test-engineer）

设计哲学（`rules/tester.md`）：**按风险选层级，不造形式**：

- 函数/分支/边界 → 单元；模块边界/数据访问/HTTP 合同 → 集成/API；关键旅程/跨服务 → E2E；
- 纯文档/注释/配置变化可以不新增测试，但**必须说明理由**；
- 必须发现并沿用项目现有测试体系（目录/框架/fixture/runner），不强行引入新框架；
- 只许改测试和测试支持文件，**禁改生产代码**，发现生产缺陷 → 记录证据打回 developer；
- 执行分两步：先跑最窄（新增/受影响范围），再按项目要求扩到静态检查/构建/集成/E2E；
- 报告严格区分 `passed / failed / blocked / not-run`——**静态检查不得记为集成或 E2E 已通过**；
- 缺真实服务/凭据/设备时，写清缺失条件 + 替代检查 + 人工运行命令 + 剩余风险；
- 存在必需测试失败或关键验证阻塞 → 不得把阶段标记 completed → `TASK-04_failed`。

产物：`04-e2e/test-report.md`（范围/实际命令/真实结果/未运行项/阻塞/剩余风险）
+ `added-cases.md`（新增测试文件/场景覆盖矩阵/运行前提）。

测试门上的裁决器读取 test-report 与 added-cases：放行必须有必需用例的真实执行结果；
关键验证阻塞且无法替代时升级人工；`blocked` 不等于 `passed`。

### 5.6 TASK-05 知识沉淀（knowledge-engineer）

- 前置：TASK-02~04 + CODE-REVIEW 全部 completed；small 路径直接报错终止。
- **必经 `knowledge-distillation` skill，禁止手写替代**；skill 文件缺失才允许
  标 TASK-05 failed，不许"没有 skill 指令就手写"。
- 提炼标准四要素：可复用 + 具体明确（含模块/函数名）+ 结论导向 + 精简（1-3 句）。
- **重复检测**（伪码内置）：新条目标题 token 与已有章节标题 token 重合 ≥60% →
  合并进既有章节追加子条目，不新建；否则追加新章节。
- **双落盘**：
  1. 阶段摘要 `{artifacts_dir}/05-knowledge/knowledge-report.md`（本任务沉淀摘要，链接全局知识文件）；
  2. 全局知识 `{ARTIFACTS_ROOT}/knowledge/{task_slug}.md`（跨需求共享，与单需求 artifacts 目录分离）。
  **追加不覆盖**，严禁删改已有条目；`artifact_path` 指向阶段摘要。
- 知识章节模板：`业务知识 / 技术决策 / 改造模式 / 踩坑记录 / 流程改进`。

### 5.7 Leader 汇总（仅 multi 路径）

Leader 只做最终汇总（`agents/devflow-leader.md` + `rules/leader.md`）：
- **触发**：收到 `TASK-05_completed`；每次唤醒只做汇总这一件事。
- **只读**：从 `workflow-state.json` 各阶段的 `artifact_path` 与 `api_docs_path` 读取真实路径，
  汇总任务信息、产物链接、变更摘要、审查结论、测试结论、知识要点与 API 文档链接。
- **只写**：`{artifacts_dir}/workflow-summary.md`、`summary{}` 相关字段、
  `current_stage = "summary"`、`last_event = "workflow_completed"`、`next_target = "main"`。
- **不做**：不审核阶段产物、不执行门禁、不代写方案/代码/测试/知识条目、不修改他人产物、
  不写阶段评审记录。
- 细节要求：产物路径**必须从 JSON 的 artifact_path 读**，禁止硬编码；
  时间戳必须现取 `date -u`，禁止复用旧值。

---

## 6. 路由表与事件驱动

`devflow.defaults.yaml` 的 `routing_table`（主线程据此调度）：

| 触发事件 | 目标 |
|----------|------|
| workflow_initialized (small) | solo-developer |
| workflow_initialized (other) | main（进 TASK-01） |
| TASK-01_completed | architect |
| SOLO_failed | solo-developer（重试） |
| SOLO_overflow | main（重新走 Phase 0，强制 medium/large） |
| TASK-02_completed | developer |
| TASK-02_failed | architect（重试） |
| TASK-03_completed | code-reviewer |
| TASK-03_failed | developer（重试） |
| CODE-REVIEW_passed | test-engineer |
| CODE-REVIEW_failed | developer（带 P0+P1 摘要） |
| TASK-04_completed | knowledge-engineer |
| TASK-04_failed | test-engineer（重试；生产缺陷则打回 developer） |
| TASK-05_completed | leader |
| TASK-05_failed | knowledge-engineer（重试） |
| workflow_completed | main（最终交付） |

配套配置：

```yaml
manual_gates: [TASK-02_completed, CODE-REVIEW_passed, TASK-04_completed]
max_parallel_sub_developers: 6
multi.compact_after_brainstorming: true   # token 优化开关
solo.auto_mode / multi.auto_mode: true
runtime_mode: ide                          # 宿主兼容字段，Claude Code 中固定保留
```

主线程调度协议（global.md G8 + start-workflow.md 4.5）：每个阶段执行同一七步——
读 JSON（只读需要的字段）→ 标 in_progress → Agent 派发 → 等 ≤500 字报告 →
检查产物并完成门禁裁决（人工模式逐门确认；自动模式按证据给出 `auto_pass / auto_bounce / escalate`，
每次裁决写 `gate_decision`）→ 写回阶段状态/last_event/next_target/updated_at →
按路由表继续。**仅在三种情况才回读全量 JSON**：报告与状态校验不符、失败重试计数判断、中断恢复。

---

## 7. workflow-state.json 状态规范

- 位置：`{artifacts_root}/{task_slug}/workflow-state.json`（root 默认 `{project_root}/artifacts`）。
- 生命周期：Phase 0 创建，流程结束后**保留作审计**。

**读写权限矩阵**（spec 明确）：

| 谁 | 可写 |
|----|------|
| main | 顶层字段、Phase 0、TASK-01、current_stage、updated_at、decisions[] 追加 |
| 各角色 | 自己阶段的状态/产物/自检/完成时间 + `rules_loaded.{role}` |
| code-reviewer | CODE-REVIEW 的 review_result / review_comment |
| leader | summary 相关字段与最终汇总报告 |
| sub-developer | **什么都不能写**（只有主 developer 写 JSON） |

**不可变字段**：`version / task_id / task_slug / runtime_mode / created_at`。
**禁止行为**：写越权字段、跳过读写、修改 decisions 历史、删除 JSON、删除既有阶段产物。

**中断恢复算法**（spec + `/resume-devflow`）：读 JSON → 按 `current_stage` 与各阶段 status：
`pending` 从头执行；`in_progress` 有完整产物则进下一阶段，否则重跑本阶段；
`completed` 按路由进下一阶段；`failed` 且 `retry_count < 2` 重试，否则暂停报用户。
恢复时**保留现有产物和 task_slug**，不重置。

**`decisions[]` 记录种类**：
- `codex_agent_spawned`：每次派发成功（stage / role / agent_type / agent_id）；
- `codex_agent_spawn_unavailable`：宿主 `Agent` 不可用时的降级记录（stage / role / reason）；
- `gate_decision`：每次经过方案门、审查门、测试门时的裁决
  （门名、结论、原因、证据路径）；
- `requirement_analysis_completed`：单阶段命令 `/analyze-requirement` 完成需求分析时的记录。

**_failed 事件的载荷约定**：developer 的打回写具体 P0/P1 摘要；自动裁决器打回时写明
缺口与证据路径——恢复角色时"若 last_error 非空则据此改进"是每个角色启动协议的固定一条，
使重试带有方向性。

---

## 8. 角色（Agent）详解

每个 agent 文件统一结构：frontmatter（`name / description / model: inherit /
permissionMode: acceptEdits`）→ 角色定义 → 路径常量 → **启动协议 ⭐**（8 步，
含 rules 审计写 `rules_loaded.{role}`）→ 工作流程 → 行为规则 → dispatch 协议。

三个共性的工程化细节值得注意：

1. **rules 审计**：每个角色启动时把实际加载的规则列表写进
   `workflow-state.json.rules_loaded.{role}`——审查时可以回答"这个角色到底遵守了哪些规则"。
2. **dispatch 目标唯一指向 main**：每个角色文件末尾都有 ⚠️ 警告
   "target=main（team lead），严禁发给 leader"——leader 是角色名，main 是调度者，
   两个概念分离。
3. **常驻 subagent 语义**：角色发完事件后"自然结束 turn（保持阶段 subagent 常驻，
   等待下次唤醒）"——打回重做（CODE-REVIEW_failed → developer）时靠同一个 subagent
   被再次唤醒、带着 `last_error` 继续，而不是重新冷启动。

| 角色 | 一句话职责 | 关键硬约束 |
|------|-----------|-----------|
| solo-developer | small 路径 7 步串行全流程 | 强制校验 small；files_whitelist ≤5 文件；自检失败 ≥2 次或越界 → 回滚代码 + SOLO_overflow 升级回退 |
| architect | 方案 + 执行计划双产物 | 调研顺序（报告→知识库→组件→代码）；execution-plan 必须 parallel_tasks YAML；API 变更必须排 API 文档任务 |
| developer | 并行编码 + 汇总 | whitelist 互斥/越界/acceptance 三重校验；P0+P1 打回全修；api-docs 条件产物 |
| code-reviewer | 前置门禁 + 逐文件审查 | P0/P1 → FAILED；只做审查不改码；Plan 完成度是 P1 检查项 |
| test-engineer | 按风险补测并真实执行 | 只动测试文件；四态结果记录；静态检查不算 E2E |
| knowledge-engineer | 知识沉淀到全局目录 | 必经 skill；标题 token 重合 ≥60% 合并进既有章节；阶段摘要 + 全局知识双落盘；追加不覆盖 |
| leader | 最终汇总 | 不审核不代写不写阶段评审记录；产物路径从 JSON 读；时间戳现取 |

---

## 9. 命令（Commands）详解

12 个命令分四组：

**流程控制组**：

| 命令 | 作用 |
|------|------|
| `/start-devflow [标题] [描述]` | 完整启动协议（即 start-workflow.md 全文 + frontmatter） |
| `/resume-devflow TASK_SLUG` | 按状态文件找到首个未完成阶段，spawn 全新 subagent 续跑；不扫其他任务、不删产物、不得把失败阶段标完成 |
| `/status-devflow {SLUG 或 TASK_ID}` | 只读：一行进度摘要 + 各阶段状态简表；SLUG 优先，TASK_ID 时扫描全部状态文件匹配 |
| `/abort-devflow {SLUG 或 ID}` | 标 `summary.status=aborted` + 记录原因 + 停止派发；保留状态与产物供审计 |

**单阶段组**（每个都是"环境检查 → spawn 对应 devflow-<role> → 等完成 → 提示下一步"）：
`/analyze-requirement`（TASK-01 单独跑，可预生成需求报告）、`/design-solution`（TASK-02）、
`/develop-code`（TASK-03）、`/review-code`（CODE-REVIEW）、`/run-tests`（TASK-04）、
`/distill-knowledge`（TASK-05）。各有前置条件校验（上游阶段 completed + 产物存在 +
size_class 合法），未传 TASK_SLUG 时从 JSON 读。

**Git 组**（独立于主流程，前后使用）：
- `/git-prepare [分支名] [基准分支]`：检查工作区（脏则给 stash/commit/abort 三选项）→
  fetch + 自动检测基准分支（origin/HEAD → main → master，**不猜测**）→ pull → 建分支。
  只做本地，不 push。
- `/git-commit [信息]`：status + diff --stat → 未传信息则读 diff 和 workflow-state 的
  task_slug 自动生成 Conventional Commits 格式并展示确认 → add -A + commit +
  push（push 用 `requires_approval: true`，add/commit 免审批——**审批粒度拆开**）。

---

## 10. 门禁（Checklists）详解

**gate-code-review.md（现行）**，CODE-REVIEW 阶段执行，分三块：

- 前置硬校验：越界检查（实际变更 ⊆ whitelist 并集）、
  acceptance 完成度（验证表无 FAIL）、API 文档产物校验（涉 API 变更则 api-docs.md
  必须存在非空，缺失直接 FAILED）；
- 代码质量审查 10 项必过：SQL 参数化、无硬编码凭证、输入校验、权限控制、
  无 N+1、大查询分页/流式、索引支持、与设计一致、错误不吞、关键逻辑有日志；
- 建议项（不强制）：函数 ≤80 行、命名、注释、无 dead code、事务合理、并发安全。

判定表：必过项全勾 + 无严重问题 → PASSED；任一未勾或发现严重安全/性能问题 → FAILED。

**gate-task-03.md（TASK-03 门禁参考件）**：与 CODE-REVIEW 的前置硬校验同口径，列明
产物存在性、YAML front matter、越界检查、acceptance 完成度、API 文档产物校验与软门禁。
TASK-03 完成后不单独设门，直接流转到 code-reviewer；运行时由 CODE-REVIEW Step 0 一次校验，
主线程与自动裁决器在该门写入 `gate_decision`。

---

## 11. Skill 依赖

| Skill | 在流程中的位置 | 关键行为 |
|-------|--------------|---------|
| `superpowers:brainstorming` | TASK-01 必经 | 主线程亲自用（多轮对话不能委托）；devflow 路径下输出改道 requirement-report.md、跳过 writing-plans 与 git 提交 |
| `tech-design` | TASK-02 调用 | 通用方案模板（references/general.md）；Mermaid 图；"为什么选 A 不选 B"；估算数据标来源 |
| `writing-plans` | devflow 下**不调用** | 属 superpowers 通用流程，brainstorming 的项目覆盖约束显式跳过它；devflow 用自己的 execution-plan YAML |
| `knowledge-distillation` | TASK-05 必经，禁止手写替代 | 四标准筛选（可复用/具体/结论导向/精简）+ 五类组织（业务/决策/模式/踩坑/流程改进）+ 追加不覆盖 + 幂等安全 |
| `agent-observability` | 可观测层（hook 埋点） | 通过 settings hook 收集 tool 延迟 / transcript token / 会话成本 / AgentLens 多 agent trace；`core/devflow.py` 识别 devflow 团队后读 workflow-state.json 发射 `stage_transition` 事件——非 devflow 项目完全 no-op；hook 永不阻塞主流程（exit 0，timeout 5-10s） |

Skill 加载协议（统一模式）：优先用宿主已发现的 `$skill`；没注入就
`Read .claude/skills/<name>/SKILL.md` 完整执行；`brainstorming` 未注入时读
`.claude/skills/brainstorming/SKILL.md` 并由主线程注入项目覆盖约束；
文件缺失/不可读才允许按失败处理。

---

## 12. 上下文工程：这套设计如何省 token

这是整套配置里最"聪明"的部分，共四处：

1. **调研外派**（Step 3.5.0）：代码调研派给 explorer，只回收 ≤500 字摘要，
   "结果不进主线程上下文"——避免大段调研结果随 6+ 次派发反复重放。
2. **压缩检查点**（Step 3.6）：brainstorming 结束即 `/compact`（或锚定 ≤200 字
   交接卡），派发循环从轻量上下文起步；下游角色本来就要自读 requirement-report.md，
   主线程无需保留对话原文。
3. **角色报告 ≤500 字**：所有角色返回的紧凑结构化报告禁止内联大段源码/完整日志，
   关键决策"引用而非内联"。
4. **JSON 只读不囤**：workflow-state.json 每次"读→局部改→写"；decisions[] 只增不减、
   越读越大，写完不保留全量在上下文；仅校验不符/重试判断/中断恢复时才回读全量。

---

## 13. 产物目录与审计模型

```
artifacts/
├── knowledge/                       # 全局知识（跨需求）
│   └── {task_slug}.md
└── {task_slug}/
    ├── workflow-state.json         # 唯一状态 + 审计日志（decisions[]）
    ├── workflow-summary.md          # 最终汇总（solo-developer 或 leader）
    ├── 01-requirement/
    │   ├── phase0-scan.md          # medium/large：Phase 0 扫描
    │   └── requirement-report.md   # TASK-01 需求报告（small：Phase 0 直接写）
    ├── 02-design/
    │   ├── tech-design.md
    │   └── execution-plan.md       # parallel_tasks YAML（PT + files_whitelist + acceptance）
    ├── 03-code/
    │   ├── change-report.md        # 含 Acceptance 验证结果表格
    │   ├── api-docs.md             # 条件产物
    │   ├── review-report.md
    │   └── *-draft.md / *-source.md   # 给下游阶段的素材（唯一合法跨阶段通道）
    ├── 04-e2e/
    │   ├── test-report.md
    │   └── added-cases.md
    ├── 05-knowledge/
    │   └── knowledge-report.md     # TASK-05 阶段摘要（链接全局知识文件）
    └── 01-solo/                   # small 路径
        ├── solo-report.md
        └── api-docs.md            # 条件产物
```

所有 Markdown 产物带统一 YAML front matter（`task_id / stage / author / date / run_mode`），
front matter 缺项本身是门禁检查点（gate 硬校验第 1-2 项）。

`decisions[]` 记录的种类：`codex_agent_spawned`（每次派发）、
`codex_agent_spawn_unavailable`（降级）、`requirement_analysis_completed`（单阶段需求分析）、
`gate_decision`（三扇门的裁决结论，含门名、结论、原因、证据路径）。

---

## 14. 两条路径的完整时序图

### medium/large（multi 路径）

```
main:  /start-devflow
       ├─ Step0 读三份配置
       ├─ Step1 建目录 + 建 state.json + Phase0 判 size_class=medium
       │        (last_event=workflow_initialized)
       ├─ Step3.5 TASK-01:
       │   ├─ explorer 调研 → ≤500字摘要
       │   ├─ brainstorming 一问一答 → 用户确认（硬门禁）
       │   ├─ 写 requirement-report.md
       │   └─ compact → 锚定【派发交接卡】(last_event=TASK-01_completed)
       ├─ Step4 派发循环（每阶段同一七步协议）:
       │   architect → TASK-02_completed ──[方案门: auto_pass / auto_bounce / escalate]──┐
       │   developer(并行 N 个 sub-developer) → TASK-03_completed
       │   code-reviewer(前置3校验+审查) → CODE-REVIEW_passed ──[审查门]──┐
       │   test-engineer → TASK-04_completed ──[测试门]──┐
       │   knowledge-engineer(skill) → TASK-05_completed
       │   leader(汇总) → workflow_completed → main 交付
       └─ 任一段 failed: retry_count<2 原角色重试(带 last_error)，否则暂停报用户

小循环：CODE-REVIEW_failed → developer 修 P0+P1(+同步 api-docs) → 重新 TASK-03_completed
每扇门：无论 auto_pass、auto_bounce 还是 escalate，均向 decisions[] 追加 gate_decision
```

### small（solo 路径）

```
main:  Phase0 判 small (直接写 requirement-report.md)
solo-developer: 7 步串行
   1 需求理解(通读报告+search, 不走 brainstorming)
   2 简化设计(files_whitelist ≤5 文件, 超限 → 升级回退)
   3 编码(read→apply_patch, 白名单外严禁)
   4 自检(go build+vet 等, 失败≥2次 → 升级回退)
   5 solo-report + 全局知识追加 + (条件)api-docs
   6 workflow-summary.md
   7 写 JSON → workflow_completed → main
升级回退时: 回滚业务代码 → last_error=[solo_overflow 原因] → main 重判 medium/large 走 multi
```

---

## 15. 落地边界与检查要点

从规则包到生产运行，下面八项需要在部署时逐条确认：

1. **`manual_gates` 的接线**：YAML 是门禁声明，不是可执行逻辑。部署时把三扇门接到主线程
   第 5 步「检查产物」与第 6 步「写回并派发」之间，由自动裁决器按证据给出
   `auto_pass / auto_bounce / escalate`，并把结论写入 `decisions[]` 的 `gate_decision`；
   人工模式下逐门等待确认。只保留声明而不接入裁决器，三扇门会在运行时被跳过。
2. **自动裁决器的证据规则**：放行、打回、升级都要有写死的证据条件；没有落到规则里的
   模型判断不能当作放行依据。每次裁决保留门名、结论、原因与证据路径，便于审计与复盘。
3. **重试上限与升级出口**：`retry_count < 2` 时带 `last_error` 打回原角色；超限或命中红线
   升级为 `waiting_confirmation` 并通知人。升级后保持现场、产物与证据不动。
4. **`runtime_mode: ide` 的宿主边界**：规则包面向交互式 IDE 宿主。放到 cron 无人值守时，
   由外层调度器负责会话启动、超时、恢复与通知，并通过转译器把工单转成任务、通过收口器
   把 `queue=done` 映射到 L1～L4 完成证据。
5. **sub-developer 的上下文**：PT 数量逼近 6 且单个 PT 摘要变长时，主 developer 的上下文
   压力靠「≤500 字局部摘要 + `03-code/*-draft.md` / `*-source.md` 落盘」控制，
   禁止把大段源码回传进主 developer 上下文。
6. **TASK-05 双落盘**：阶段摘要 `05-knowledge/knowledge-report.md` 与全局知识
   `{ARTIFACTS_ROOT}/knowledge/{task_slug}.md` 缺一不可；`artifact_path` 指向阶段摘要，
   汇总与审计通过链接回溯全局条目。
7. **Skill 兜底路径**：宿主未注入 `superpowers:brainstorming` / `knowledge-distillation`
   时，读取 `.claude/skills/brainstorming/SKILL.md` 或
   `.claude/skills/knowledge-distillation/SKILL.md` 执行，并由主线程注入项目覆盖约束；
   只有文件缺失或不可读才允许按失败处理。
8. **可观测性不阻塞主流程**：`agent-observability` 的 hook 以 exit 0 结束、timeout 控制在
   5～10 秒；日志与看板数据涉及路径、token 与成本，对外使用前按需脱敏。

---

## 附：一份需求的"最小可用"执行清单（速查）

```
1. /git-prepare feat/xxx                # 干净分支
2. /start-devflow 标题 描述              # Phase0 + TASK-01（用户确认澄清）
3. [方案门] 自动裁决 / 人工确认 (TASK-02_completed)
4. 自动: TASK-03 → CODE-REVIEW
5. [审查门] 自动裁决 / 人工确认 (CODE-REVIEW_passed)
6. 自动: TASK-04
7. [测试门] 自动裁决 / 人工确认 (TASK-04_completed)
8. 自动: TASK-05 → leader 汇总 → workflow_completed
9. /git-commit "feat: ..."              # 推送
全程: /status-devflow <slug> 看进度; 中断: /resume-devflow <slug>
```
