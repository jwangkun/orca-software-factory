---
name: size-routing
description: "归属：Chief（判定与路由）、FullStack 工程师（执行与溢出上报）、Test&Verifier（按档位验证）。"
---

# Phase 0 · 复杂度分流（Size Routing）

> 归属：Chief（判定与路由）、FullStack 工程师（执行与溢出上报）、Test&Verifier（按档位验证）。  
> 目的：**不让所有需求都走同一套重型流程**。先判大小，再决定拉哪些角色；判定写进分派卡与 `workflow-state.json.size_class`。

## Phase 0 判定（Chief 直接做，不派角色）

1. 解析标题、描述、验收标准与评论，分开「已知事实」与「未知项」。
2. 扫描相关代码目录、接口协议、现有测试入口：改动可能落在哪些模块？有无可复用实现？有哪些约束（框架版本、兼容性、数据迁移、第三方接口）？
3. 按**改动量、影响模块数、风险等级**判 `size_class ∈ {small, medium, large}`。
4. 落盘：
   - `small`：直接写轻量 `requirement-report.md`（原始需求 + 轻量理解 + `files_whitelist ≤ 5`），供 solo 实现者使用；**不得提前创建空壳 medium/large 产物**。
   - `medium` / `large`：只写 `phase0-scan.md`；**不得提前创建 `requirement-report.md`**——文件存在本身就是进度信号，空壳占座会让下游误判 TASK-01 已完成。
5. 写 `last_event = workflow_initialized` 与 `size_class`，按路由表分流。

## 判定标尺

| 维度 | `small`（SOLO 旁路） | `medium`（multi） | `large`（multi + 强门禁） |
|---|---|---|---|
| 预期改动文件 | ≤5 个且均为局部改动 | 通常 6–15 个，跨少量目录 | 跨多个模块/服务，或改动面难以预估 |
| 影响面 | 单页文案、样式、局部逻辑、明确 Bug 修复 | 单服务多文件、需要联动测试 | 接口协议、数据库 schema、公共组件、权限或跨服务 |
| 风险 | 可快速回滚、无数据影响 | 有回归面，需审查与集成测试 | 高风险，需迁移方案、灰度或人工确认 |

**保守规则：拿不准就判大。** 误判 small 的代价是执行中溢出回滚重来；误判 medium 只是多走几个阶段。涉及登录、支付、数据迁移、权限、对外接口的需求，一律不得判 small。

## 路由表（不同档位拉不同角色）

| 档位 | 拉起角色 | 不拉起 | 验证门禁 |
|---|---|---|---|
| `small` | Chief + FullStack 工程师（solo）+ Test&Verifier（轻量独立核验） | PM&Design、Architect、PR 评审、Bug 调查 | 单特性真用户路径 + 产物证据 + 构建/单测；仍由非实现者判通过 |
| `medium` | Chief + PM&Design（需求澄清）+ Architect（方案）+ FullStack 工程师 + Test&Verifier + PR 评审 | Bug 调查（按需） | 全量 `verify-<app>` 特性地图 + 独立验证 + 第二复核 |
| `large` | 上述全部 + 运维管家（部署/漂移/录屏）+ 库主审批节点 | — | 全量验证 + 灰度/迁移方案 + 需库主确认清单 + 决策轨迹 `decisions.tsv` |

**关键融合决策**：原流程 small 由 solo 自验；这里保留「少拉角色」的效率，但**独立验证不可降级**——写这段代码的人不判自己通过。small 只是把验证收敛成「跑一个真实用户路径 + 留证」，不启动完整特性地图与多角色评审。

## SOLO 溢出（升级回退）

solo 实现者执行中遇到下列任一情况，立即停止并触发 `SOLO_overflow`：

- 白名单超出 5 个文件；
- 自检连续失败 ≥2 次；
- 发现跨模块/跨服务影响、schema 或权限变更。

处置：**回滚业务代码改动** → `workflow-state.json.last_error = "[solo_overflow] <原因>"`、`last_event = SOLO_overflow` → 通知 Chief 重新执行 Phase 0，**强制按 medium / large 路由**，不得再次判 small。

## 与分派卡的衔接

分派卡 §0 必须写 `size_class`，并按档位只列出被拉起的角色与对应验证要求。把小需求硬塞进大流程，和大需求误走旁路，都视为分派卡不合格。
