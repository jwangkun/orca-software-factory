---
name: autonomy-loop
description: "基于 Kylin 无人值守流水线（`skills/upstream/kylin-autodev/`）与 `core/overnight/` 整合。归属：Chief、运维管家。"
---

# 无人值守循环契约（Autonomy Loop）

> 基于 Kylin 无人值守流水线（`skills/upstream/kylin-autodev/`）与 `core/overnight/` 整合。归属：Chief、运维管家。

## 1. 触发与防重入

- 定时：cron 每小时一轮（示例 `0 * * * *`），每轮最多处理 `MAX_ITEMS_PER_RUN` 条（默认 1）。
- 防重入：`flock` 锁；上一轮未结束 → 写 `skip.log` 正常退出，不排队。
- 引擎：`AGENT_CMD` 可覆盖，默认探测 `pi → zcode → claude → opencode → codebuddy`；**cron 环境必须显式 `export PATH`**。
- 限流：识别 `concurrency_limited` / `rate_limit_error`，按 60s → 120s → 240s 退避，最多 3 次；仍失败则发「失败」通知并退出。
- 日志保留 30 天自动清理。

## 2. 两本账

| 账本 | 文件 | 管什么 | 9 态机 |
|---|---|---|---|
| 队列账 | `queue.json`（跨轮恢复） | 任务间状态 | `queued → implementing → building → deploying → verifying → done`；异常 `failed / waiting_confirmation / waiting_clarification` |
| 阶段账 | `artifacts/<task_slug>/workflow-state.json` v1.3（任务内恢复） | 阶段交接、审计、恢复 | `pending → in_progress → completed → passed/failed`；可 `skipped` |

两本账的映射：`queue` 的 `implementing/building/deploying/verifying` 对应 `workflow-state` 的 `TASK-01..TASK-05/CODE-REVIEW`；只有 L1–L4 全部达成才写 `queue=done`。

## 3. 八阶段（每轮从断点继续）

0. **现场恢复**：读 `queue.json`，非终态优先恢复；`waiting_confirmation` 未答复则静默结束；`waiting_clarification` 检查发起人是否回复。
1. **拉代码**：`git status --porcelain`；干净则 `git pull --ff-only origin main`；有残留则继续或 `git stash`，绝不丢弃工作。
2. **取待办并去重**：`<任务源适配器> list`；已在队列且未终结的跳过；被他人认领的跳过。
3. **认领即评论**：状态置 `implementing`，**先** `comment` 写「已认领 + 打算怎么做」，再动手。认领评论自检：`comment list` 确认最近一条是自己发的。
   3.1 **需求判读**：描述不清 → 回退给发起人（`update owner=reporter` + 澄清评论 + `waiting_clarification`），最多问 2 次，之后挂起并通知人工。
4. **派子代理实现**：主代理不写业务代码；派工单（template: `templates/briefing.md`）含仓库、分支、工单详情、验收标准、构建命令、必须不 commit/push/改队列。或其子任务受 `files_whitelist` 约束。
5. **部署驱动闭环**：提交 → 部署（后端容器 / 前端静态目录都做）→ 验证（真 200，跟随 30x）→ 失败回阶段 4，循环 ≤3 次 → 漂移对账 `--check`。**本地 build ≠ 已发版**。
6. **推送与合并**：`git push origin <branch>`；`merge --ff-only` 到 main；绝不 force push；冲突停下报告。
7. **回写工单**：`update` 置 resolved（Bug 带 `resolution=fixed`）+ `comment` 写「实际怎么做的 + commit + 部署验证」。缺一不可。
8. **收尾**：`queue=done/failed`，写 run.log，未满配额则回阶段 1；无待办静默。

## 4. 主代理治理 A–E

- **A 主动巡检**：定期查子代理进程、日志、`git log -3`、容器状态；有进展说进展，卡住说卡住 + 做了什么。
- **B 超时治理**：普通实现 ≤30–40 分钟，构建/部署 ≤1–2 小时；无实质推进则接管、查根因、重派。
- **C 冲突治理**：`queue.json` 只由主代理写；共享文件/分支串行；同一条目不双派。
- **D 诚实汇报**：只有实测通过才能置完成；**301/302/308 不算成功**，必须跟到最终 200；误报后回滚状态、加澄清评论、说明真相。
- **E 评论纪律**：认领、进展、完成、失败都留痕；**认领即评论**是铁律。

## 5. L1–L4 完成标准（缺一不可）

| 层 | 定义 | 证据 |
|---|---|---|
| L1 代码完成 | 实现 + 相关编译/单测通过 | commit、构建日志、`verify-<app>` 证据 |
| L2 合入 main | `ff-only` 合并并推送 | `git log` / MR 状态 |
| L3 部署并线上验证 | 后端容器 healthy + 前端静态目录已更新 + 线上 URL 真 200 | `docker compose ps`、`curl -L` 结果、前端目录 mtime |
| L4 工单回写与通知 | 状态 resolved + 完成评论 + 通知 | 工单评论链接、通知返回 |

## 6. 24 类异常（摘要，完整表见 `skills/upstream/kylin-autodev/source/automation/tapd-autodev/SKILL.md` §8）

Docker 不可用（记 `L3=conditional`，**不得**自动 `done`）· 端口冲突 · 构建失败 · 前端依赖缺失 · rebase 冲突 · push 被拒（≤3 次，禁 force）· 凭据失效（停轮 + 通知）· 任务源接口报错（重试 1 次）· 状态流转被拒 · 评论/commit-msg 失败 · 通知失败（不阻塞）· 子代理卡死/上下文满 · 主代理上下文快满（断点写入后派新子代理）· 需求不明（回退）· 条目被他人改动 · 网络超时 · 无待办（静默）· 未提交残留 · 示例条目（跳过）· 未装 Docker · cron 重叠（flock 跳过）· **前端未发版/产物不一致**。

## 7. 安全红线

凭据只走环境变量或私有配置（`chmod 600`），不入代码/文档/日志；不 force push、不 `reset --hard`、不删他人提交；源码与部署目录分离；破坏性操作先备份并确认；生产部署、数据库迁移、登录支付永远需库主批准；无验证证据不写完成。
