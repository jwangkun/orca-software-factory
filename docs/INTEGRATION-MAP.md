# 集成映射：六步协议怎么把提示词、Bot 与证据接成一条链

> 这份文件回答「整合」而不是「收录」：每一步由谁触发、用哪几个提示词、产出什么证据、交给谁、什么条件下不能进入下一步。

## 六步 × Prompt × Bot × 证据

| 步骤 | 触发与动作 | 主责 Bot | 绑定的 Prompt 包 | 产出证据 | 闸门（不满足即停） |
|---|---|---|---|---|---|
| **0 入口与拆单** | 从 Linear / Items / Slack / TAPD / 手工分派卡接任务；拆成可独立验收的单；写清「完成条件、权限、证据落点」 | Chief | `core/orca-factory`、`pstack/skills/poteto-mode`、`vault/orca-software-factory`、`pstack/skills/principle-outcome-oriented-execution` | `templates/dispatch-card.md` 填实的分派卡、`decisions.tsv` 追加行 | 无完成条件或权限不明 → 不派工 |
| **1 方案与边界** | 仅非平凡改动：定架构边界、用户路径与风险面；不代替实现 | Architect / PM&Design | `pstack/skills/architect`、`pstack/skills/principle-boundary-discipline`、`pstack/skills/principle-model-the-domain`、`pstack/skills/principle-experience-first` | 方案说明 / spec / 状态图 | 不可逆改动未标出 → 不派工 |
| **2 隔离实现** | 在独立 worktree 写路径隔离，跑本地测试；不碰主分支、不自行合并 | FullStack 工程师 | `pstack/skills/principle-prove-it-works`、`principle-fix-root-causes`、`principle-type-system-discipline`、`pstack/skills/tdd`、`pstack/skills/how`、`upstream/noodle/skills/{execute,worktree,commit,debugging,testing}` | commit、测试输出、改动说明 | 自测绿 ≠ 完成；不得自判通过 |
| **3 独立验证（无证不合）** | 只读复核；按 `verify-<app>` 驱动真实用户路径并留证；属性测试补不变量 | Test&Verifier → PR 评审 | `core/verify-gate`、`pstack/skills/create-verification-skill`、`maintain-verification-skill`、`principle-test-behavior-not-implementation`、`upstream/noodle/skills/{adversarial-review,quality}` | `artifacts/verify-<date>/` 截图/录屏/响应体/复跑命令 + `PASS/ISSUES/BLOCKED` | 「Green CI alone never authorizes a merge.」「'It compiles' is not evidence.」 |
| **4 串行合并与回写** | 一个 PR 一个 owner、串行合并队列、回写 Linear/Items/TAPD；合并需库主确认 | Chief（串行合并） | `pstack/skills/principle-separate-before-serializing-shared-state`、`principle-never-block-on-the-human`、`show-me-your-work` | `git log`、`worktree` 清理记录、回写结果 | 无验证证据 / 待审批未批 → 不合 |
| **5 复盘与规则固化** | 同类纠正出现第二次 → 落到 lint/CI/测试/结构，而非再写一段提示词；无法静态化的经验走记忆提议 | Chief（curator）→ 库主 | `core/correct-loop`、`core/memory-loop`、`pstack/skills/correct`、`principle-encode-lessons-in-structure`、`upstream/brainmaxxing/{reflect,ruminate,meditate}`、`references/obsidian/policy.md` | `signals/SIG-…` → `proposals/PROP-…` → `reviews/REV-…` → canonical + `decisions.tsv` | 提议者不自审；guidance / 规则 / 画像仅库主批 |

## 权限表（全局生效）

| 类别 | 动作 | 谁可决定 |
|---|---|---|
| 自动 | 只读检查、独立 worktree 写入、本地测试、写 `signals/`、取证并报告 `PASS/ISSUES/BLOCKED` | 对应 Bot |
| 需库主确认 | 合并主分支、改规则 / guidance / 画像 / canonical、改自动化 prompt、部署 / 数据库迁移 / 登录支付相关、对外发布 | 库主 |
| 禁止 | 实现者判自己通过、跳过独立验证、绕过库主 git push、把密钥或内网 IP 写进产物 | 所有 Bot |

## 与土豆姐原始组合的逐项对应（有出处，不编数字）

土豆姐的公开材料不是一套「单一软件」，而是四个独立仓库加一份方法论串起来的链；下表是**核实过的真实对应**：

| 土豆姐公开的做法 | 公开出处 | Orca 中的整合方式 |
|---|---|---|
| 不写代码的调度者读 backlog 写 orders，`mode = supervised`，串行合并默认要人批 | `poteto/noodle` v0.1.5 `INSTALL.md`、`.noodle.toml` | Chief 承担调度与串行合并；`noodle` 保留为**可选执行后端**，不新增一层主管 |
| 60 个 Skill（24 原则 + 36 技能）、`/poteto-mode` 22 套 playbook、`/setup-pstack`、`/make-bot-ui` | `cursor/plugins/pstack` v0.15.51 `README.md` | 全量 vendored 到 `prompts/pstack/`，按 `prompts/ROUTING.md` 分配到 9 个 Bot |
| 读项目生成 `verify-<app>`（Launch/Doctor/Drive/Evidence/Cleanup）+ 功能地图；生成器先端到端证明一次 | `pstack/skills/create-verification-skill`、`poteto/verification-skill-example`（虚构形状示例） | Test&Verifier 独占；「无证不合」写入 Step 3 与 `core/verify-gate/PROMPT.md` |
| 修 Bug 后删除错误示例、写规则、把经验落到能生效的最高层；`reflect`/`ruminate`/`meditate` 处理写不成静态规则的经验 | `pstack/skills/correct`、`principle-encode-lessons-in-structure`、`poteto/brainmaxxing` | Step 5 Correct 阶梯；记忆以 Obsidian 记忆工厂 `signal → proposal → review → canonical` 为准，brainmaxxing 仅作方法对照 |
| 老代码先用 `how` 搞清逻辑再改 | `poteto/how` README 与 4 个 reference prompt | FullStack / Bug 调查的 `on_demand`，与 `pstack/skills/how` 正本一致 |
| 夜班指令与「A loop that can't verify its own work only makes unchecked work faster.」 | `pstack/docs/guide/07-overnight.md`、pstack README | `core/overnight/PROMPT.md` 四道信任门槛 + 过夜契约；不跳过 Step 3 |
| 浏览器驱动与属性测试 |  | `upstream/tools/` 两张用法卡；注意  是属性测试，不是「破坏性测试」 |

**不采用的说法**：`poteto/verific`（404 不存在）、「主管 Bot 叫 Matcha」（查无此仓库）、网传 809→10,926 PR 等战绩数字（未见公开原文，原帖 402 且链接截断）。逐项核查见 `references/obsidian/notes/poteto软件工厂网传说法核查表.md` 与 `docs/UPSTREAM-REPOS.md`。

## 我们自己的增量（同样有出处）

1. **三角色强分离**：协调者 / 实现者 / 独立验证者不得兼任，验证权只给 Test&Verifier 与 PR 评审（来自 `pstack` 的「the agent that judges a change is never the one that wrote it」与本库权限表）。
2. **记忆工厂治理链**：`signal → proposal → review → canonical → bootstrap → lint`，提议者不自审，guidance 仅库主批（来自 `references/obsidian/policy.md` 与 `_SOP.md`）。
3. **机器闸门**：`vault_lint.py --quiet`、`check_refs.py`、`kb_lint.py --limit 0` 与 `scripts/verify-repo.sh`（零无归属 Skill、独立验证者分离、密钥扫描）。
4. **证据格式统一**：所有来源（Linear / TAPD / Items / 手工）都落到同一份分派卡 + 验证证据 + `decisions.tsv`。

## 复杂度分流（Phase 0 → 路由）

- `prompts/core/size-routing/PROMPT.md`：按改动量 / 影响模块 / 风险判 `small / medium / large`；small 走 SOLO 旁路（Chief + 实现者 + Test&Verifier，≤5 文件，不拉 PM / Architect / PR 评审），medium/large 走 multi + 库主审批节点；SOLO 溢出回滚并强制重判。
- 保守规则：拿不准判大；登录、支付、迁移、权限、对外接口不得判 small；独立验证不随档位降级。
