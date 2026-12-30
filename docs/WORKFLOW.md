# 详细流程手册

> 配套主文档见 `../README.md`，架构见 `ARCHITECTURE.md`，协议正文见 `../SKILL.md`。
> 本文按一次完整任务的时间顺序写清每一步「做什么、用什么命令、产出什么、什么条件才放行、不通过怎么办」。

## 总览

```
0 Bootstrap    → 角色清单（缺角色先提议补建或起一次性 worker）
1 Frame        → 分派卡
2 Fan out      → N 个隔离 worker（三态回报 + 证据）
3 Verify       → 真实验证证据 + decisions.tsv
4 Merge        → 串行落盘 + 全量闸门
5 Writeback    → signal → proposal → review → canonical
6 Correct      → 结构 / 闸门 / 测试（在历史错误上验证会失败）
```

Step 0 是前置建队，之后六步是**放行链**：上一步出口条件不满足，不进入下一步。命中权限表「需人工确认 / 禁止」时随时停手列选项，不先做后报。

---

## 步骤 0 · Bootstrap：角色就绪检查与最小建队

默认读者本机可能没有这些 Bot。先跑 `orca bot list`，与最小角色矩阵对照：

| 角色 | 可否兼任 | 缺位时 |
| --- | --- | --- |
| 协调者（Chief / 调度与串行合并） | 不兼任实现者、验证者 | 发起人或当前主控 Bot |
| 实现者 | 不兼任验证者 | `orca orchestration worker-start` 起一次性 worker |
| 独立验证者 | **绝不可由实现者兼任** | 另一个 Bot 或另起只读验证 worker；无降级 |
| 运维校验（可选） | 不兼任实现者 | 并入独立验证检查清单 |
| 审批人（库主） | 提议者不自审 | 人工审批 / 变更提案 |

缺常驻 Bot 时向库主提议，确认后才算就绪：

```bash
orca bot create --offer \
  --name 'Test&Verifier' \
  --purpose '独立验证交付物：只依据真实运行产物与机器闸门判通过' \
  --watches '分派卡完成判据、verify-<app> 证据、机器闸门输出' \
  --does '按独立验证流程复核并回报 PASS / ISSUES / BLOCKED' \
  --reports '验证结论与证据路径'
```

只需一次性执行时用 `worker-start`，不必常驻：

```bash
orca orchestration worker-start --worktree new-child --repo <project> --agent <agent-id> --spec '<分派卡>'
orca orchestration worker-start --worktree current --agent <agent-id> --spec '<验证卡：只读复核 + PASS/ISSUES/BLOCKED>'
```

**出口条件**：`orca bot list` 已查；协调者 / 实现者 / 独立验证者三者分离；新建 Bot 已获库主确认；写路径互不重叠。未满足则停在本步，不进入 Frame。

详见 `templates/bootstrap-roles.md`。

## 步骤 1 · Frame：写完成判据与权限表

**输入**：一句话目标；已有 bot / automation / worktree / canonical 记忆清单。

**操作**：
1. 把目标改写成可指认的一句话。
2. 写 `done predicate`：必须是可观测状态，不是「做完」「优化好」「跑通即可」。代码仓场景把 `verify-<app>` 与特性地图自证通过写进判据。
3. 复制 `templates/dispatch-card.md`，填权限三栏（自动 / 需人工确认 / 禁止）与证据落点。
4. 按 `separate-before-serializing-shared-state` 划写路径：并行 worker 各占独立 worktree / 独立输出路径。

**产出**：一份填完的分派卡（`orca bot item` 或 worker spec）。

**出口条件**：四项齐全，done predicate 含可观测状态，权限三栏无留白，写路径互不重叠。

**失败处理**：判据模糊（命中质量闸门 1）→ 退回重写，不启动 worker；写路径重叠（闸门 3）→ 先拆开再启动。

---

## 步骤 2 · Fan out：分派到独立 worktree

**操作**：

```bash
# 新任务：开独立 child worktree
orca orchestration worker-start --worktree new-child --repo <project> --agent claude --spec '<分派卡>'

# 续做进行中的 work：不要新开重叠 worker
orca orchestration send --to dispatch:<id> --subject '<标题>' --body '...'

# 查当前 worktree 状态
orca worktree ps
```

每个 brief 必须自带：目标、范围、验证方法、回报格式（`PASS` / `ISSUES` / `BLOCKED` + 证据路径），不依赖上下文猜测。

**产出**：N 个 worker 与各自的隔离写路径。

**出口条件**：全部 worker 已启动；写路径互不重叠；每个 brief 含回报格式。

**失败处理**：已有同名/重叠任务 → 用 `send` 续做，不重复开；worker 报 `BLOCKED` → 记录阻塞点，停手或调整分派卡，不自行放宽权限。

---

## 步骤 3 · Verify：无证不合

### 3.1 代码仓硬要求（完成判据的一部分，不是可选项）

每个项目仓必须建 `verify-<app>` 验证 skill 与特性地图：

```bash
mkdir -p .claude/skills/verify-<app>/features     # Claude Code
# 或 .cursor/skills/verify-<app>/features          # Cursor
cp <本包>/templates/verify-app-index.md .claude/skills/verify-<app>/SKILL.md
```

按仓库实况填满六节（Launch / Doctor / Drive / Evidence / Cleanup / Helpers），不留占位符；在 `features/` 下为每个用户可见特性写 1 文件（起步 3–5 个），每篇四节 `Sub-features` / `How to get to it (user POV)` / `Driving it with <harness>` / `Gotchas`。

**生成即自证**：启动 → doctor → 驱动至少 1 个 mapped 特性 → 抓证据 → 清理 → 确认清理后证据仍在。未执行过的是草稿，不是交付物。代码变更后按 `maintain-verification-skill` 同步地图。

Drive 用稳定句柄（ARIA label / data 属性 / 路由 / 命令提示串），不用坐标和 tab 顺序。种子数据不满足前置条件时报告失败原因，**不许为让 journey 通过而弱化判据**。

### 3.2 证据优先级

1. **真实运行产物**：启动应用、发真实请求、抓响应体/截图/日志/落库行，或重跑脚本对比前后计数；dry-run 观察它实际跳过了什么。
2. **机器闸门**：lint、类型检查、测试；知识库场景示例：
   ```bash
   python3 05_运转/自动化/scripts/vault_lint.py --quiet
   python3 05_运转/自动化/scripts/check_refs.py --quiet
   python3 05_运转/自动化/scripts/kb_lint.py --limit 0
   python3 05_运转/自动化/scripts/build_bootstrap.py --all
   ```
3. **决策轨迹**：长任务或无人值守任务在工作目录维护 `decisions.tsv`（复制 `templates/decisions.tsv`），六列 `ts / phase / decision / why / evidence / result`，只追加不改写，evidence 是指针不是长文。

### 3.3 独立复核

判据里写明「谁判」：实现者自报不算，由 Test&Verifier 或 PR 评审独立复核；绿 CI 不自动授权合并。

**产出**：真实验证证据路径 + 独立复核结论 +（长任务）`decisions.tsv`。

**出口条件**：非实现者复核通过；证据可复跑；代码仓 `verify-<app>` 已端到端自证；长任务有决策轨迹。

**失败处理**：只有「能编译 / 单测过了」（闸门 2）→ 补齐真实路径并换独立验证者；`ISSUES` → 退实现层修复后重验。

---

## 步骤 4 · Merge：串行合并

**操作**：
1. 按队列一次只落一个 worktree。
2. 合并前重跑该 worktree 的验证证据。
3. 落盘后跑一次全量闸门（含依赖下游的检查，如知识库场景的 `build_bootstrap.py --all`）。
4. 记录冲突与处理决定，再处理下一个。

**权限**：无库主明确指示，Agent 不执行 `git commit/push`。

**产出**：合并结果 + 冲突记录 + 合并后闸门输出。

**出口条件**：全部 worktree 串行落盘；合并前后闸门均绿；冲突有记录。

**失败处理**：闸门报错（如 `INDEX-PINNED`）→ 当场修来源后重跑至 ERROR 0，不跳过；冲突 → 停下来判，不强 rebase 覆盖他人提交（闸门 4）。

---

## 步骤 5 · Writeback：回流记忆

**触发**：执行中发现缺口 / 矛盾 / 摩擦 / 过期，或产生了值得固化的新决策与事实。

**操作**：
1. 追加 `00_底座/记忆工厂/signals/YYYY-MM/SIG-YYYY-MM-DD-<kind>-<slug>.md`（只追加，不改 canonical）。
2. 要新增或修改 facts / skills / guidance / decisions → 写 `00_底座/记忆工厂/proposals/PROP-YYYY-MM-DD-NN-<slug>.md`，写全卡片正文、依据与影响面；提议者不自审。
3. 由库主审阅；只有得到库主授权才由 Chief 代审普通条目；guidance 类只能库主本人批。
4. 批准后按 `_SOP.md` §4 六步串行发布：
   - 写 canonical 卡片（新卡 `supersedes: <旧id>`；旧卡 `status: superseded`、`supersedes: null`、`pinned: false`）
   - proposal `status: published`，写审阅记录 `reviews/REV-…`
   - signal `status: resolved`、`resolves: PROP-…`
   - 更新 `_索引.md`（注意 ≤8192 bytes，pinned 条目必须在索引里，否则 `INDEX-PINNED`）
   - 追加 `_变更日志.md`
   - 跑 `build_bootstrap.py --all` 与 `vault_lint.py --quiet`

**产出**：新/替换的 canonical 卡片、审阅记录、索引与变更日志、重建后的 bootstrap。

**出口条件**：canonical、索引、变更日志、bootstrap 一致；`vault_lint` ERROR 0；死链 0。

**失败处理**：`INDEX-PINNED` → 检查是否漏把旧卡 `pinned` 改 `false` 或漏加索引行；`DEC-FIELD` / `MEM-HIGH-SRC` 等字段错误 → 按 `vault_lint.py` 提示补齐枚举与 `derived_from` 路径后重跑。

无记忆工厂的仓库：把本步降级为「变更提案 + 人工审批」，其余五步照常。

---

## 步骤 6 · Correct：重复纠正固化为结构

**触发**：同一类纠正出现第二次（例如第二次出现「协调者亲自接执行任务」或「重复纠正只写进对话」）。

**操作**：按阶梯从高到低选**最高可行层**：

| 层 | 手段 | 例子 |
| --- | --- | --- |
| ① 结构消除 | 单一数据源、删旧路径、权限归位 | 把「执行归运营 bot」写进角色矩阵与权限表 |
| ② 闸门 | lint / 脚本 / CI，报错里直接说出正确做法 | `INDEX-PINNED` 要求 pinned 条目必须在索引里 |
| ③ 行为测试 | 自动化用例覆盖该错误 | 验证 skill 的端到端 journey |
| ④ 文档 / 提示 | 最后手段 | SOUL 或 README 的一段提醒 |

每条新闸门必须在**一个真实的历史错误**上验证「它当时会失败」；维护「规则 ↔ 执行者」对照表，能由结构保证的规则不再靠文字提醒。

**产出**：闸门 / 脚本 / 测试 + 历史错误上的失败证据 + 对照表更新。

**出口条件**：闸门在历史错误上确实失败，当前实现通过。

---

## 附录 A · 首轮真跑对照（2026-12-30）

| 步 | 实际动作 | 证据 |
| --- | --- | --- |
| 1 Frame | 按 owner「沉淀 + 强烈整合优化 + 用起来 + 打包可复用」写权限表与 done predicate | `SKILL.md` 权限表 |
| 2 Fan out | 按独立输出路径交接专项执行者（独立 Home Chat，不改既有文件） | `msg_88861261ad21`、item 6 |
| 3 Verify | 三套 linter + bootstrap 重建；`decisions.tsv` 7 行逐条对应真实动作 | `examples/decisions-首轮实跑.tsv` |
| 4 Merge | 三条事实修订按 SOP §4 六步串行发布；当场修 `INDEX-PINNED` 并重跑至 ERROR 0 | `_变更日志.md` |
| 5 Writeback | 缺口 signal → PROP-2026-12-30-01 → owner 授权代审 → 新卡 + 旧卡 superseded + 索引 + bootstrap | `REV-PROP-2026-12-30-01.md` |
| 6 Correct | 「Chief 不持有执行」「重复纠正须结构化」固化为权限表与第 6 步阶梯 | `SKILL.md` |

完整机器证据与 4 个真实踩坑见 `examples/首轮实跑-2026-12-30.md`。

## 附录 B · 快速检查清单

- [ ] 已跑 `orca bot list`；协调者 / 实现者 / 独立验证者三者分离，新建 Bot 已获确认
- [ ] 分派卡四项齐全，done predicate 有可观测状态
- [ ] 并行 worker 写路径互不重叠
- [ ] 代码仓已有 `verify-<app>` 且端到端自证过（含至少 1 个 mapped 特性）
- [ ] 验证者是独立角色，不是实现者
- [ ] 证据是真实运行产物或机器闸门，不是「能编译」
- [ ] 长任务有追加式 `decisions.tsv`
- [ ] 合并前后各跑一次全量闸门
- [ ] 记忆回流提议者不自审；发布后 `vault_lint` ERROR 0
- [ ] 重复纠正按最高可行结构层固化，并在历史错误上验证闸门会失败
- [ ] 未执行任何权限表「禁止」动作，未先做后报
