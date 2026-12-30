# 详细功能架构

> 配套主文档见 `../README.md`，协议正文见 `../SKILL.md`，逐步操作见 `WORKFLOW.md`。
> 本文档回答四个问题：系统分成哪几层、每层由什么组件承担、组件之间的契约是什么、任务与记忆如何流转。

## 1. 架构定位

Orca 软件工厂不是一个新的调度器，而是**覆盖在现有 Orca 能力之上的一层交付契约**：

```
已有能力（不改造）                        本包新增（纯 Markdown 协议 + 模板）
─────────────────────                    ──────────────────────────────
orca orchestration worker-start/send  ←── 分派契约、隔离规则、回报格式
orca bot item / worktree ps           ←── 完成判据、权限三栏、证据落点
已有 Bot 角色分工                      ←── 角色矩阵、独立验证约束
Obsidian 记忆工厂 4 层 + _SOP.md       ←── Writeback 六步、Correct 固化阶梯
```

核心约束：**Skill 不发明能力**。没有新增守护进程、没有新增 Bot、没有修改 SOUL 与自动化 prompt；安装本包等于给团队增加一份可复核的协作协议与三份空白模板。

## 2. 分层拆解

### L-1 · 角色就绪层（Step 0 Bootstrap）

默认读者本机可能没有现成的多 Bot 体系。开工前用 `orca bot list` 对照最小角色矩阵（协调者 / 实现者 / 独立验证者），缺位时二选一补齐：

- `orca bot create --offer --name ... --purpose ...`（需库主确认后才创建常驻 Bot）；
- 或按任务用 `orca orchestration worker-start` 起一次性 worker，不常驻。

独立验证者不得由实现者兼任，这一约束无降级；无 Orca 宿主时用三个独立角色/会话等价实现。角色未就绪则不进入 L0。完整模板见 `templates/bootstrap-roles.md`。

### L0 · 契约层（Frame Contract）

输入是一句话目标，输出是一张分派卡（`templates/dispatch-card.md`）。四件事写死在开工前：

| 字段 | 类型 | 约束 | 判据 |
| --- | --- | --- | --- |
| 目标 | 文本 | 一句话、可指认 | 不含「优化一下」类模糊动词 |
| 完成判据（done predicate） | 可观测状态 | 代码仓必须含 `verify-<app>` 与特性地图自证通过 | 第三方读到判据能独立判定真假 |
| 权限边界 | 三栏枚举 | 自动 / 需确认 / 禁止 | 每栏显式列举，不留白 |
| 证据落点 | 路径 / 命令 | 具体可复跑 | 不是「有需要再说」 |

与「时长不是完成条件」配对：跑了半小时、开了 N 个 worker、CI 变绿，都不构成完成。

### L1 · 调度层（Chief / 协调者）

职责：写分派卡、启动/续做 worker、维护串行合并队列、判定冲突、把重复纠正送进记忆回流。

关键机制 `separate-before-serializing-shared-state`：

- **先隔离**：每个并行 worker 拿独立 worktree（代码仓）或独立输出路径（知识库/文档任务）；禁止同时写同一主分支或同一 canonical 卡片。
- **再串行化**：涉及共享状态的合并只由协调者按队列逐个落盘，一次一个，合并前后各跑全量闸门。

命令：
```bash
orca orchestration worker-start --worktree new-child --repo <project> --agent claude --spec '<分派卡>'
orca orchestration send --to dispatch:<id> --subject '<标题>' --body '...'
orca worktree ps
orca bot item show <n>
```

### L2 · 实现层

承担者：FullStack 工程师 / 迁移或专项 worker。拿到的是自带目标、范围、验证方法、回报格式的完整 brief，不靠上下文猜测。

回报契约严格三选一加证据：`PASS` / `ISSUES` / `BLOCKED` + 证据路径。**没有证据路径的 `PASS` 视为无效回报**。

### L3 · 独立验证层

承担者：Test&Verifier + PR 评审。硬约束：**不得由写这段代码的同一角色判通过**。

验证证据优先级（高 → 低）：

1. **真实运行产物**：启动应用、发真实请求、抓响应体 / 截图 / 日志 / 落库行，或重跑脚本对比前后计数；dry-run 要观察它实际跳过了什么。
2. **机器闸门**：lint、类型检查、测试、`vault_lint.py --quiet`、`check_refs.py`、`kb_lint.py --limit 0`。
3. **决策轨迹**：`decisions.tsv` 六列 `ts / phase / decision / why / evidence / result`，只追加不改写，evidence 写指针不写长文。

代码仓的强制组件是 `verify-<app>` 验证 skill + 特性地图（见 §3）。证据必须走真实用户路径，「能编译 / 单测过了」不算完成判据；绿 CI 不自动授权合并。

### L4 · 运维校验层

承担者：运维管家。负责部署漂移对账、环境检查、端口与鉴权核对；在涉及部署的交付中与 L3 共同构成独立验证，不代替实现者写业务代码。

### L5 · 合并层

协调者按队列逐个合并：合并前重跑验证证据 → 落一个 worktree → 合并后再跑一次全量闸门 → 下一个。发现冲突先停下来判，不强行 rebase 覆盖他人提交。

权限约束：无库主明确指示，Agent 不执行 `git commit/push`。

### L6 · 记忆回流层

四层结构：`signal（缺口/矛盾/摩擦/过期）→ proposal（改动提议）→ review（非提议者审阅）→ canonical（facts/skills/guidance/decisions）`。

发布六步（源自 `_SOP.md` §4）：写卡片 → proposal `published` + 旧条目 `superseded` → signal `resolved` + `resolves` → 更新 `_索引.md` → 追加 `_变更日志.md` → 跑 `build_bootstrap.py --all` 与 `vault_lint.py --quiet`。

审批约束：**提议者不能自审**；guidance 类只能库主本人批；只有得到库主授权才代审普通条目。

没有记忆工厂的仓库把本层降级为「变更提案 + 人工审批」，其余五步不受影响。

### L7 · 结构固化层（Correct）

同一类纠正出现第二次时，按阶梯从高到低选**最高可行层**：

1. 用结构消除（单一数据源、删旧路径、权限归位）；
2. 加 lint / 脚本 / CI 闸门，报错里直接说出正确做法；
3. 补行为测试；
4. 最后才写文档或 SOUL 提示。

每条新闸门必须在**一个真实的历史错误**上验证「它当时会失败」；保留「规则 ↔ 执行者」对照表，能由结构保证的规则不再靠文字提醒。

## 3. 代码仓强制组件：`verify-<app>` 与特性地图

落点：Claude Code `.claude/skills/verify-<app>/SKILL.md`，Cursor `.cursor/skills/verify-<app>/SKILL.md`。骨架见 `templates/verify-app-index.md`。

六节全部由仓库实况写出，不留占位符：

| 节 | 内容 | 反例 |
| --- | --- | --- |
| Launch | 从空数据目录启动到可用状态的精确命令 + ready 判据 + teardown | 「进程活着就算 ready」 |
| Doctor | 一条只读检查：进程、版本/构建、端口归属、鉴权是否有效 | 只 `ps aux` |
| Drive | 真实用户路径的稳定句柄：ARIA label / data 属性 / 路由 / 命令提示串 | 靠坐标和 tab 顺序 |
| Evidence | 抓响应体、截图、日志、落库行、退出码；保存位置；副作用一并验证 | 只看退出码 |
| Cleanup | 只杀自己启动的实例，不按进程名；清理临时状态但保留证据 | `pkill -f node` |
| Helpers | 随 skill 提供的可执行脚本及调用命令 | 隐式依赖外部工具 |

特性地图：`features/README.md` + 每个用户可见特性 1 文件（起步 3–5 个），每篇四节 `Sub-features` / `How to get to it (user POV)` / `Driving it with <harness>` / `Gotchas`。

两条铁律：
- **生成即自证**：写完必须按自己的说明端到端跑一次（启动 → doctor → 驱动至少 1 个 mapped 特性 → 抓证据 → 清理 → 确认清理后证据仍在）。未执行过的验证 Skill 是草稿，不是交付物。
- **不许弱化判据**：种子数据不满足前置条件时报告失败原因，不许为让 journey 通过而改低判据。代码变更后按 `maintain-verification-skill` 同步地图，不许地图与实现漂移。

## 4. 角色矩阵

| 环节 | 承担者 | 可否兼任实现者 | 主要输入 | 主要输出 |
| --- | --- | --- | --- | --- |
| 调度 / 分派 / 串行合并 | Chief（协调者） | 否（协调角色不持有执行） | 一句话目标、权限表 | 分派卡、合并队列、冲突记录 |
| 方案与边界 | Architect / PM&Design | 否 | 目标与现有资产 | 范围与边界 |
| 实现 | FullStack 工程师 / 专项 worker | — | 分派卡 | 代码 / 文档 + 三态回报 + 证据 |
| 独立验证 | Test&Verifier / PR 评审 | **禁止** | 实现产物 + `verify-<app>` | 验证证据、闸门结果 |
| 运维校验 | 运维管家 | 否 | 部署与环境 | 漂移对账 |
| 记忆回流 | Chief（curator）→ 库主 | 否（提议者不自审） | 缺口、矛盾、重复纠正 | signal / proposal / canonical 更新 |

## 5. 数据流

```
一句话目标
   │ Frame
   ▼
分派卡（目标 / done predicate / 权限三栏 / 证据落点）
   │ Fan out                         ┌─────────────────────────────────┐
   ├──────────► worker A（worktree A） │ 各自独立写路径，禁止共享状态并行写 │
   ├──────────► worker B（worktree B） │ 回报：PASS / ISSUES / BLOCKED    │
   └──────────► worker C（输出路径 C） └────────────────┬────────────────┘
                                                      │
                                     Verify（独立验证者 + 真实产物 + 机器闸门）
                                                      │ decisions.tsv 追加
                                                      ▼
                                     Merge（串行队列，合并前后各跑全量闸门）
                                                      │
                                                      ▼
                                     Writeback（signal → proposal → review → canonical）
                                                      │
                                                      ▼
                                     Correct（结构 / 闸门 / 测试，历史错误上验证会失败）
```

记忆回流与执行流解耦：执行中发现缺口、矛盾、摩擦或过期时只追加 signal，不在执行过程中顺手改 canonical。

## 6. 任务状态机

| 状态 | 进入条件 | 出口条件 | 失败回退 |
| --- | --- | --- | --- |
| DRAFT | 收到一句话目标 | — | — |
| FRAMED | 分派卡四字段齐全、权限三栏无留白 | 启动 worker | 判据模糊 → 重写 |
| FANNED_OUT | worker 启动且写路径互不重叠 | 收集三态回报与证据 | 路径重叠 → 拆开重启 |
| VERIFYING | 收到回报 + 证据 | 非实现者复核通过 | ISSUES / BLOCKED → 退回实现或停手问人 |
| MERGING | 验证通过 | 合并前后全量闸门均绿 | 冲突 → 停下来判，不强 rebase |
| WRITTEN_BACK | canonical / 索引 / 变更日志 / bootstrap 一致 | lint ERROR 0 | `INDEX-PINNED` 等 → 修来源后重跑 |
| CORRECTED | 新闸门在真实历史错误上验证会失败 | 当前实现通过 | 否则退回选更高结构层 |

## 7. 权限模型（同一张表贯穿所有层）

| 自动（可逆、不对外） | 需人工确认 | 禁止 |
| --- | --- | --- |
| 读文件、查清单、只读检查、dry-run、写自己的 notes / signals | 合并到主分支、改规则 / 画像 / canonical 记忆、改自动化 prompt、启用无人值守发布或合并 | 对外发布、群发外部消息、批量删除、动 `.obsidian/`、写密钥进 vault 或配置、`git push` |

`never-block-on-the-human` 的边界：可逆工作不停下来问「要不要做」；不可逆动作（force-push、删生产数据、发外部消息）仍必须确认。

## 8. 扩展点

- **换宿主**：把 L1 的 `orca orchestration` 换成其他调度 API，只需保持分派卡契约、回报契约和隔离规则不变。
- **换验证工具**：L3 的真实产物与机器闸门可替换为任意项目自带检查，但「独立验证者」与「证据优先于编译」两条不可放宽。
- **换记忆后端**：L6 可降级为普通变更提案；L7 的闸门思想不依赖记忆工厂。
