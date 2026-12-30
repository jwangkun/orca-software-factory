# 无人值守 AI 自动化开发工作流 — 完整文档包

作者：鲲鹏 Talk　｜　接受咨询：VibeCoding 落地咨询、VibeCoding 项目管理咨询

本目录是一套完整的无人值守 AI 自动化开发文档包：以 Kylin 业务平台为对象，说明从 TAPD 待办到线上验证的「调度—执行—闭环」流水线，配套完整教程、14 张图表、脱敏脚本和 DevFlow 规则包。

项目背景：这是在示例公司企业级 AI 平台「麒麟AI（Kylin）」上搭建的无人值守自动研发流水线。系统稳定运行三个多月，研发到上线 0 人工干预，累计完成近百余次自动上线投产；运行台账为 3,025 条任务（2,275 个 Bug、750 个需求），3,024 条完成，1 条待澄清。产品经理在 TAPD 提需求、测试人员提 Bug 并指派给 Agent；Agent 不抢单、先认领，认领后评论「已认领 + 打算怎么做」，完成后补全「实际怎么做的」并回写状态；测试人员复测、关闭 Bug 后，系统打包上线、生产环境自动部署；人可继续在评论区与 Agent 交互，按反馈细化或再开发。

## 主教程（根目录）

**`无人值守AI自动化开发完整教程.md`**（2026-12-18）

- 规模：约 6.3 万汉字 / 15.4 万字符 / 2,977 行，**7 部 34 章 + 项目档案 + 附录 A/B + 后记**；
- 项目档案：平台架构与中间件全景（图 0-1）、三个多月运行实绩、任务与 Bug 画像、产品 / 测试 / Agent 的 TAPD 工单协作闭环（图 0-2）；
- 主线：围绕一条贯穿样例（TAPD Bug #1167742289001008607）讲清「一条需求的一生」——从取单、转译、Phase 0 / SOLO / TASK-01～05、CODE-REVIEW，到 L1～L4 四级完成、部署验证、漂移对账、TAPD 回写与通知；
- 架构核心：**三层架构 + 两本账（queue.json / workflow-state.json）+ 三条边界契约（进场转译 / 运行裁决 / 出场收口）**；
- 关键设计：三个人工门禁与自动裁决器、澄清 / 急停 / 恢复通道、白名单并行与三重硬校验、上下文经济学、安全红线与 agent-observability、成本与经验闭环、八步落地路线图；
- 落地检查：第 32 章把锁文件、引擎选择、角色命名、门禁接线、部署断言与观测入口收成十二类检查项。

**`无人值守AI自动化开发完整教程.pdf`**（2026-12-18）

- 共 131 页（封面 1 页 + 正文 129 页 + 封底 1 页），A4 排版，约 18.6 MB；
- 封面与封底采用 WorkBuddy 风格：近白与薄荷绿渐变、黑色胶囊标签、亮黄点缀与白色数据卡片；
- 含作者「鲲鹏 Talk」与咨询信息「VibeCoding 落地咨询、VibeCoding 项目管理咨询」；
- 208 个三级书签（部 / 章 / 节），目录 48 个条目全部可点击跳转，14 张图表高清嵌入。

另附 `Kylin-自动化开发系统完整教程.md`（约 3 万字、77 章）作为 Kylin 单系统参考资料。

## 配套图表

`diagrams/` 下共 14 张图，每张含暗色风格 SVG 源文件与 `@2x.png`（深色 `#0f172a` 网格、语义配色、中文标注）：

| 图号 | 文件 | 主题 | 所在章节 |
|---|---|---|---|
| 图 0-1 | `13-platform-architecture@2x.png` | 平台工程架构与中间件全景：4 前端 / 13 后端 / 8 类中间件 / 运行实绩 | 项目档案 |
| 图 0-2 | `14-ticket-collaboration-loop@2x.png` | TAPD 工单协作闭环：认领评论、开发部署、复测关闭、生产上线、评论区再交互 | 项目档案 |
| 图 2-1 | `01-architecture@2x.png` | 总体架构：三层、两本账、人、7 个资产 | 第 2 章 |
| 图 3-1 | `02-boundary-contracts@2x.png` | 三条边界契约：转译器 / 裁决器 / 收口器 + 三条不变量 | 第 3 章 |
| 图 5-1 | `03-dispatch-pipeline@2x.png` | 调度触发链路：外层守护 + 内层八阶段 + 旁路 | 第 5 章 |
| 图 9-1 | `04-two-level-state@2x.png` | 两级状态：queue 九态机 + 两本账映射 + 恢复算法 | 第 9 章 |
| 图 10-1 | `05-task-swimlane@2x.png` | 任务流转泳道：六泳道、T0～T10 十一拍 | 第 10 章 |
| 图 11-1 | `06-devflow-flowchart@2x.png` | DevFlow 完整流程：SOLO 旁路 / multi 七阶段 / 三道门 | 第 11 章 |
| 图 12-1 | `07-role-routing@2x.png` | 角色 × 阶段 × 路由 + 状态读写权限矩阵 | 第 12 章 |
| 图 15-1 | `08-task03-whitelist-parallel@2x.png` | TASK-03 白名单并行设计与三重硬校验 | 第 15 章 |
| 图 19-1 | `09-workflow-state-spec@2x.png` | workflow-state.json v1.3 字段、权限与恢复 | 第 19 章 |
| 图 21-1 | `12-context-economics@2x.png` | 上下文经济学：四根杠杆与成本结构 | 第 21 章 |
| 图 23-1 | `10-human-ai-collaboration@2x.png` | 人机协作：澄清、自动裁决、升级与人工通道 | 第 23 章 |
| 图 25-1 | `11-closure-l1-l4@2x.png` | L1～L4 完成标准、部署漂移、三个假完成陷阱 | 第 25 章 |

## DevFlow 资产（`claude/`，86 个文件）

完整宿主规则包：7 个 `devflow-*` 角色定义、12 个斜杠命令、9 个规则、3 个配置 / 模板、2 个 checklists、2 个 runtime 规程、5 套技能（brainstorming、tech-design、knowledge-distillation、agent-observability、writing-plans）以及 `workflows/`、`docs/` 手册。

## 专题文档（`docs/`，12 篇）

- `01-自动化系统完整分析.md` — 定位、触发链路、定时任务、CLI、工作流总览
- `02-定时任务清单.md` — 两条 cron 与一条 git hook（含锁文件与引擎选择说明）
- `03-CLI清单.md` — Agent 引擎、TAPD CLI、构建部署 CLI 全清单
- `04-任务获取.md` — TAPD 待办、`queue.json` 状态机、断点续跑、需求澄清
- `05-下载安装.md` — `setup-server.sh` 的 6 步幂等安装
- `06-任务开发工作流.md` — 8 阶段开发闭环
- `07-异常处理.md` — 限流退避、失败恢复、24 类异常
- `08-通知协议.md` — 聚合云推、6 类通知、静默规则
- `09-TAPD-CLI参考.md` — TAPD CLI 仓库、安装、命令组与用法
- `10-部署与漂移对账.md` — 后端 Docker、前端 Vite 部署、漂移检测
- `11-主代理治理.md` — 主子代理分工、派工单、巡检与断点治理
- `12-项目背景与协作闭环.md` — 项目背景、平台架构、工程与中间件清单、三个多月运行实绩、工单协作闭环与评论区交互

## 脱敏源码（`source/`，10 个文件）

`automation/tapd-autodev/`：`SKILL.md`、`README.md`、`run-autodev.sh`、`dispatch.sh`、`setup-server.sh`、`scripts/notify.sh`、`briefing-example.md`；`scripts/`：`deploy-drift.sh`、`deploy-frontends.sh`；`.githooks/post-merge`。所有真实密钥已替换为 `<占位符>`；公司名、人名、内网域名与工程模块前缀均按模拟名称脱敏（公司名「示例公司」、测试人员化名「测试人员A」、模块前缀统一为 `kylin-`）。

## 关键事实速查

- 项目定位：示例公司企业级 AI 平台「麒麟AI（Kylin）」上的无人值守自动研发流水线，稳定运行三个多月，研发到上线 0 人工干预，近百余次自动上线投产；
- 运行台账：3,025 条任务（2,275 个 Bug、750 个需求），3,024 条完成，1 条待澄清；
- 平台工程：后端 Java 17 + Spring Boot 3.2.5 + WebFlux + Maven 多模块，13 个后端服务 + `kylin-common`；前端 Vue 3 + Vite，4 个部署目标（admin / client / skillhub / landing）；中间件 8 类（Nacos / PostgreSQL / Redis / Kafka / Elasticsearch / etcd / Milvus / MinIO）；
- 协作闭环：TAPD 需求 / Bug 指派 Agent → 不抢单、先认领 → 认领即评论计划 → 自动开发部署验证 → 回写完成并补全实际做法 → Bug 指回测试复测 → 关闭后打包上线、生产自动部署 → 评论区持续交互、按反馈再开发；
- 自动开发入口：cron 每小时整点运行 `run-autodev.sh`，锁为 `/tmp/tapd-autodev.lock`，默认引擎 `pi -p`；
- 漂移对账：cron 每 10 分钟 + main 分支 `post-merge` 钩子；锁为 `/tmp/kylin-deploy-drift.lock`，支持 `--check / --apply / --force`；
- 前端部署四目标：`admin`、`client`、`skillhub`、`landing`，`all` 包含四者；
- 完成标准：L1 代码完成 + L2 合入 main + L3 部署并线上验证 + L4 TAPD 回写与通知，全部达成才写 `queue=done`；
- 安全底线：不 force push、不 `reset --hard`、不删他人提交；所有凭据只放环境变量，任何对外副本先轮换。
