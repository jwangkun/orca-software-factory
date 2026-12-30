---
name: tapd-autodev
description: 从 TAPD 自动领取并实现分配给当前用户的需求/Bug 的完整开发闭环，由服务器 cron 每小时触发 Agent 执行。仓库目录 /home/ai/kylin，skill 目录 automation/tapd-autodev。多任务队列逐一实现；部署驱动闭环；需求不明回退给发起人。
---

# TAPD 自动开发 · tapd-autodev（服务器版 /home/ai/kylin）

## 1. 职责与数据流
每小时由 cron 启动一次：抓取 TAPD 分配给我的全部待办 → **本地任务队列逐一实现** → 每条走**部署驱动闭环**（实现→提交→部署→验证→出错修复→再部署→再提交→推送合入）→ **强制回写 TAPD（标记状态 + 添加评论）** → 聚合云推通知用户。多任务串行；单条失败按「第 7 节」处置后继续下一条；需求不明**指回给发起人**，回复前不处理。

## 2. 固定配置
- 仓库根：`/home/ai/kylin`（GitLab `gitlab.example.internal/qilin-ai/kylin.git`，默认分支 `main`）
- **TAPD**：工作区 `67742289`（麒麟AI）；access_token `<TAPD_ACCESS_TOKEN>`
- **聚合云推**：ServiceID `<JUHE_SERVICE_ID>`，Token `<JUHE_PUSH_TOKEN>`（通过环境变量或运行用户私有配置注入）
- 本 skill 目录：`/home/ai/kylin/automation/tapd-autodev/`
- tapd CLI：服务器安装于 `~/.local/bin/tapd`（setup-server.sh 负责）
- 任务队列：`/home/ai/kylin/automation/tapd-autodev/queue.json`（跨小时恢复现场）
- 运行日志：`/home/ai/.tapd-autodev/logs/`
- 分支策略：每条 TAPD 条目一个 `feature/<taId>-<slug>` 分支；合并 `MERGE_MODE=auto_main`（rebase 后快进合回 main）
- 每轮最多处理条目数：`MAX_ITEMS_PER_RUN=1`

## 3. 多任务队列（本地 todo list）
多条需求/Bug：本地先列 todo list，逐一实现，绝不并行改多需求。
- 文件 `queue.json` 结构：
  ```json
  {"workspace_id":"67742289","queue":[
    {"tapd_id":"...","type":"story|bug","title":"...",
     "status":"queued|implementing|building|deploying|verifying|done|failed|waiting_confirmation|waiting_clarification",
     "branch":"feature/...","started_at":"...","finished_at":null,"result":"...","error":null,"asked_to":null,"asked_at":null}
  ]}
  ```
- 入队：每轮把开放条目按 tapd_id 去重合并；排序：未开始优先，同状态按创建早的优先。
- 出队：一次只处理队首一条；终态后才处理下一条；`waiting_clarification` 见阶段 3.1。

## 4. 主代理协议（优先级最高）
1. **主代理只做编排与监控，绝不在自己的上下文里写实现代码。**
2. 重活一律派 `general-purpose` 子代理去干（通过 Agent 工具）。
3. 上下文快满/任务很深：断点写入 queue.json，派自包含简报的新子代理接手；**不用主上下文硬扛**。
4. 需要用户拍板：推送通知，标记 `waiting_confirmation` 停下等待；未答复不重复打扰。
5. 子代理汇报 → 主代理轻量核验（diff、构建结论、日志）→ 决定下一步。

## 4.1 主代理巡检与多任务管理协议（强制，勿等用户来纠正）
**记住：用户不可能永远盯着你。你要主动汇报、主动巡检，所有管理职责自己做，不要等用户问“进展呢？”才想起。**

### A. 主动巡检（定时 + 按需）
- 只要有待办正在推进（implementing/queued），主代理应**定期巡检**（建议每 15–30 分钟，或在每次被唤醒/对话时）：
  - `ps` 看子代理进程是否存活；
  - `tail` 子代理 dispatch/run 日志、`git log --oneline -3` 看是否有新提交；
  - `docker images`/`docker ps` 看构建/部署是否推进；
  - 读 `queue.json` 核对每条状态是否与真实一致。
- **巡检结果要及时给用户同步**：有进展说进展，卡住说卡住+你做了什么，切不可让任务“无声地跑很久”。
- 教训：曾因主代理未主动汇报，导致用户误以为某条长期无进展。**永远不要“静默推进”。**

### B. 长任务超时治理（过度占用/超时就要介入，不要硬耗）
- 给每类任务设**超时心理阈值**：普通实现 ≤30–40 分钟派完；构建/部署（镜像 build 等）≤1–2 小时。
- 超过阈值仍无实质推进（无新提交、无镜像产出、日志长时间无增长且非 CPU 密集阶段）→ **主代理接管**：
  - 查根因（卡在网络？卡在依赖？卡在平台变量？）→ 给出更优路径（换方式/换网络/用预准备文件/换方案）；
  - 停止走错方向的子代理，明确交代后重新派。

### C. 多子代理冲突治理（共享工作区/queue.json 时必须协调）
- **共享 `queue.json` 是最易踩踏的点**：多个子代理同时读写会把 A 的状态写成 B。规则：
  - 只有 **主代理** 权威更新 queue.json；子代理实作期间只更新 TAPD 评论，不写回 queue.json，由主代理统一归并。
  - 若队列有并发，主代理应**串行调度**：一条完成后才推进下一条（`MAX_ITEMS_PER_RUN`），除非文件边界明确隔离（如不同前端目录）才可并行。
- **别让两个子代理同学改同一前端/同一分支**成冲突；主代理派发前先看当前工作区分支与在改文件。
- 同一条目不要同时派多个子代理（会互相踩 TAPD 状态/queue.json）。

### D. 诚实汇报 + 严禁误报（高优先级）
- **只有你自己实测验证通过才能说“完成”/置 resolved**：
  - 网页/接口类：必须 curl 实测返回 200、无死循环、关键资源可访问；
  - 构建类：确认镜像/产物真正产出。
- 教训：曾因“只测了 nginx 返回 301 就以为成功”而误报完成，实际 `/langfuse` 是死循环重定向。**301/302/308 重定向不等于成功，要跟踪到最终 200。**
- 误报后必须：回滚 TAPD 状态、加澄清评论、向用户说明真相。

### E. 评论留痕纪律（动手前/认领/思路/进度）
- 动工前先加 TAPD 评论（回复用户+声明在做了+开发思路）——见阶段 3。
- 认领、每轮实现完、每轮进展都应在该条目评论留痕，让用户/其他 agent 看得见。

## 5. 通知协议（每小时 ≤50 次，非必要不打扰）
| 场景 | 标题 | 内容要点 |
|---|---|---|
| 开始处理某条 | 麒麟AI-开始 | 类型/ID、标题、分支、队列位置 |
| 需用户确认 | 麒麟AI-需确认 | 摘要、影响、处理方案、请回复 |
| 需求不明，回退发起人 | 麒麟AI-已回退 | 条目、回退给谁、缺什么 |
| 条目失败 | 麒麟AI-失败 | 条目、原因、证据、已做处置 |
| 完成合入 | 麒麟AI-完成 | 条目、commit、合并结果、TAPD 状态与评论已更新 |
| 部署异常 | 麒麟AI-部署异常 | 现象、替代验证、建议 |
| 无待办 | 不发 | 静默写日志 |

## 6. 工作流

### 阶段 0：现场恢复
读 `queue.json`：非终态条目优先恢复；`waiting_confirmation` 用户未答复 → 静默结束；`waiting_clarification` → 按阶段 3.1 检查发起人是否回复。

**0.1 未完成闭环督办（防“点了开始就没了下文”）**：凡是 `owner` 仍是自己、TAPD 状态非终态（in_progress/developing 等）的条目，都必须**持续推进到闭环全部走完**（发版部署 + 验证 + 合入 main + 回写 TAPD 状态与评论）才算结束；任何一轮/任何一次对话结尾，都不得把这类条目留在中间态而没有下一步。
- 每轮开始先核对该条目真正推进到哪一步：实现 commit 有了吗 → 前端/后端是否真的发版（见阶段 5 的“发版位置核对”）→ 合入 main 了吗 → TAPD 状态与评论写了吗。
- 漏掉任一环（如“代码 commit 了但前端没发版 / 没回写 TAPD”）都视为未完成，本轮补齐；补齐不了的记录明确原因并通知用户。
- 教训：`#105403 MCP调用记录`曾出现“点了开始 + 实现 commit + 后端容器升级了，但前端根本没发版、没合入、没回写 TAPD”的半途状态，用户因此找不到完成。认领即对结果负责，不许半途停在中间态。

### 阶段 1：拉取远端最新代码（每次开始前必做）
```bash
cd /home/ai/kylin
git status --porcelain
```
- 干净 → `git fetch origin && git pull --ff-only origin main`。
- 有未提交改动：上次自动开发残留 → 继续；否则 `git stash push -m "tapd-autodev: <日期>"`。绝不丢弃工作。

### 阶段 2：抓取并合并进队列
```bash
tapd story todo --limit=50; tapd bug todo --limit=50; tapd task todo --limit=50
tapd story list --limit=50; tapd bug list --limit=50; tapd task list --limit=50
```
依据 `todo`（分配给我的）+ `list`（全量，用于核对他人是否有改动）把 story/bug/**task** 三类条目按第 3 节去重合并；已 resolved/done 的从队列剔除，被他人认领的跳过。全空 → 静默结束。

### 阶段 3：认领队首条目（认领即必须评论，不允许只流转状态不做评论）
```bash
tapd story update <id> --current-user
tapd bug update <id> --current-user
tapd bug update <id> --status=in_progress      # 流转失败则保留 owner 变更
```
**队列置 `implementing`，通知"开始"，并且必须立即加认领评论（这是硬要求，领了任务就先评论，不许等实现完才写）**：
```bash
tapd comment add --entry-type=stories|bug --entry-id=<id> --description="已认领：<该条标题一句话>。开发思路：<拟改模块+验收口径+计划步骤>。完成后回写状态与完成评论。"
```
> 铁律：**认领即评论**。任何一轮只要开始处理某条（置 implementing / 派子代理 / 动手改代码之前），就必须先 `tapd comment add` 留一条认领/思路评论，让发起人与用户第一时间看到已接手。做完每一步进展（实现完、合入、部署）也应按 E 节继续评论留痕。漏认领评论 = 未完成认领，后续流程不许继续。

### 阶段 3.0：认领评论自检（防止再次漏掉）
动手做任何实现**之前**，先 `tapd comment list --entry-id=<id> --entry-type=stories|bug --limit=20` 核对：最近一条评论是否是我已发出的认领/进展评论。若没有（或只有发起人自己的需求描述）→ 回到阶段 3 先补认领评论，再继续。**先评论，后动手，再提交，最后回写完成评论。**

### 阶段 3.1：需求判读——描述不清就回退给发起人
读完 `tapd story show <id>` / `tapd bug show <id>` 后，若描述不明确、缺实现必需信息（验收标准、复现步骤、业务背景、数据口径等），**不要猜，直接指回需求发起人**：
1. 找发起人：story 取详情 JSON 的 `creator`，bug 取 `reporter`。
2. 指回：`tapd story update <id> --owner=<发起人>` 或 `tapd bug update <id> --owner=<发起人>`。
3. 加澄清评论（列出缺什么）：
   ```bash
   tapd comment add --entry-type=stories|bug --entry-id=<id> --description="自动开发退回：需求信息不足，请补充——1)...；2)...。补充后会自动恢复处理。"
   ```
4. 队列置 `waiting_clarification`，记 `asked_to=发起人`、`asked_at=时间`、`question=问题清单`。
5. 通知"麒麟AI-已回退"。
**回复前不再处理**：每轮查 `tapd comment list --entry-id=<id> --entry-type=stories|bug --limit=20`——发起人在 `asked_at` 后无新评论 → 跳过该条（不处理、不通知）；有新评论 → 重读：信息够 → 置回 `queued`；仍不够 → 再回退一次并更新 `asked_at`（同一问题最多 2 次，之后挂起并通知用户人工介入）。

### 阶段 4：派子代理实现 + 构建验证
子代理简报必须含：仓库根、目标分支、TAPD 条目 id/标题/**完整详情**、验收标准（真实数据/只用相关模块）、构建命令、只实现不 commit 不 push、汇报格式。

### 阶段 5：部署驱动闭环
1. **提交实现代码**（含 TAPD 关键字，见 9.3）。
2. **部署——分两类，都要做，缺一不可**：
   - **后端/容器类**：`cd /home/ai/kylin/deploy/docker-compose && ./start.sh`（Docker 可用时）；不可用按异常 #1/#22。
   - **前端静态目录类**：本项目前端(admin/skillhub/client/landing)不在 Docker，而是宿主机 nginx 静态目录 `/opt/kylin/frontend/<项目>/`，改源码后**必须**重新 build 并部署才会生效：
     `cd /home/ai/kylin && bash scripts/deploy-frontends.sh <admin|skillhub|client|landing|all>`（脚本会用 docker 容器以 root 挂载写入，无需宿主 root）。
     **发版位置核对（防“本地 build 了但线上没发上去”）**：改哪个前端就查对应目录产物时间是否更新、且关键资源文件（如含新功能的 hash 产物）已出现在线上目录。
     - 教训：`#105403` 曾在本地 `npm run build` 生成了含 MCP 功能的 dist，但 `/opt/kylin/frontend/client/` 仍是旧产物，用户访问到的是旧页面——**本地 build ≠ 已发版**，线上目录未更新必须视为未部署。
   - **漂移自动对账（推荐，人工直推 main 也能覆盖）**：`bash scripts/deploy-drift.sh --check` 比对「main 各模块最后提交时间」与「容器 StartedAt / 线上前端目录 mtime」，列出落后模块；`--apply` 增量重建/重发。每轮收尾前跑一次 `--check`，有漂移必须处理完再置 done。
3. **验证**：`docker compose ps` 全 healthy + 关键端口（网关 9000 等）+ 改动效果确认；前端再 curl 线上 URL 见部署脚本自带的接口断言。
4. **出错 → 修复 → 再部署 → 再验证**：子代理修复 → 提交 → 再部署 → 再验证，循环上限 3 次，仍不过按第 7 节。
5. **验证通过 → 再提交**（若有未提交修复）→ 阶段 6。

### 阶段 6：推送与合并
```bash
git push origin <branch>
git switch main && git pull --ff-only origin main && git merge --ff-only <branch> && git push origin main
```
被拒 → fetch → rebase → 重试，绝不 force push；rebase 冲突：无关保留远端、相关合并逻辑，`git add` + `git rebase --continue`。

### 阶段 7：回写 TAPD（强制两步，缺一不可）
1. **标记状态**：
   ```bash
   tapd bug update <id> --status=resolved --resolution=fixed
   tapd story update <id> --status=resolved        # story 完成态 = resolved（已实现）
   ```
2. **添加评论**：
   ```bash
   tapd comment add --entry-type=stories|bug --entry-id=<id> --description="已实现并合入 main：<改动模块+要点>；分支=<...>；commit=<sha>。部署验证：<通过/未执行及原因>。状态已更新。"
   ```
3. 通知"完成"（失败条目发"失败"评论与通知）。

### 阶段 8：收尾与下一条
更新 queue.json（done/failed）、写 run.log；`MAX_ITEMS_PER_RUN` 未满且有 `queued` → 回阶段 1；输出回执。

## 7. 任务失败处理
**失败定义**：重试后仍无法完成，或硬障碍。
**处置**：停止该条 → queue.json 置 `failed` 记 error → TAPD 加"失败"评论 → 通知"麒麟AI-失败" → 继续下一条，不阻塞队列。
**重试策略**：构建/部署/TAPD 接口失败重试 1 次；rebase 冲突必须确定性解决；push 被拒拉取对齐重试（非 force）。
**硬失败（通知用户，不自动重试）**：Docker 反复无法启动、编译缺关键依赖、GitLab/TAPD 凭据失效、需求歧义（走回退流程）、破坏性/外向性操作待拍板。

## 8. 异常情况全枚举
| # | 异常 | 检测 | 处置 |
|---|---|---|---|
| 1 | Docker daemon 未运行 | `docker info` 失败 | `sudo systemctl start docker`（或 service）后重试；仍不可用 → 通知"部署异常"并记录 `L3=conditional`，不得自动写 `queue=done`，待环境恢复后补部署与线上验证 |
| 2 | compose 起不来/端口冲突 | `docker compose ps`、日志 | 代码问题走修复循环；环境问题通知用户按 #1 |
| 3 | 构建失败 | mvn/npm 非 0 | 子代理修复 → 重试 1 次 → 按第 7 节 |
| 4 | 前端依赖缺失 | npm install 报错 | 按 lock 安装；registry 不可达 → 记录+通知 |
| 5 | rebase 冲突 | git status 冲突 | 确定性解决；无法判断 → 停下通知"需确认" |
| 6 | push 被拒 | push 非 0 | fetch→rebase→重试 ≤3 次；禁止 force；仍失败通知 |
| 7 | GitLab 凭据失效 | 认证失败 | 通知用户 + 停止本轮 |
| 8 | TAPD 认证失效 | token 报错 | `tapd auth login --access-token <TAPD_ACCESS_TOKEN>`；通知；停止 |
| 9 | TAPD 接口报错 | 非 200/error | 重试 1 次；仍失败记录不阻塞 |
| 10 | 状态流转被拒 | update 报错 | 保留 owner 变更；完成时用 last-steps 允许的完成态 |
| 11 | 评论/commit-msg 失败 | 命令非 0 | 重试 1 次；commit 正文手写 `--story/--bug=<id>@tapd-67742289` |
| 12 | 通知推送失败 | notify.sh 非 0 | 写 run.log 不阻塞；连续 3 次在回执提示 |
| 13 | 子代理失败/卡死 | 汇报异常 | 断点入 queue.json → 派新子代理 |
| 14 | 子代理上下文满 | 汇报"近满" | 写断点 → 派新子代理接管 |
| 15 | 主代理上下文快满 | 自我评估 | 断点入 queue.json → 派新子代理 → 只监控 |
| 16 | 需求不明确 | 读完仍歧义 | 按阶段 3.1 回退给发起人 + 澄清评论 + `waiting_clarification`；回复前不处理 |
| 17 | 条目被他人改动 | 与队列不一致 | 重拉详情；done 移除；被认领跳过 |
| 18 | 网络超时 | 命令超时 | 重试 1 次 |
| 19 | 无待办 | todo 空 | 静默结束 |
| 20 | 意外未提交改动 | git status | 残留则继续；来源不明 → 通知确认 |
| 21 | 只有示例条目 | 标题含"示例" | 跳过记录 |
| 22 | 未安装 Docker | 找不到 docker | 同 #1；回执建议装 Docker |
| 23 | cron 重叠 | flock 锁 | 本轮跳过写 skip.log |
| 24 | 前端静态目录未发版/产物不一致 | 线上 `/opt/kylin/frontend/<项目>/` 无新构建产物 | 必须 `bash scripts/deploy-frontends.sh <项目>` 部署后再验证；禁止以“本地 build 过了”代替发版。另跑 `bash scripts/deploy-drift.sh --check` 核对是否有整体漂移 |

> 原则：先记录与通知再决策；重试有上限；不确定就停下问；绝不臆造、绝不覆盖他人工作。

## 9. 命令速查
```bash
# 抓取/详情/筛选
tapd story todo --limit=50; tapd bug todo --limit=50; tapd task todo --limit=50
tapd story show <id>;  tapd bug show <id>;  tapd task show <id>   # 详情，--json 抽字段
tapd story list --status=<值> --owner --limit=20
tapd workflow last-steps --system story             # story 完成态 resolved(已实现)

# 认领/指回/完成/评论
tapd story update <id> --current-user
tapd story update <id> --owner=<创建人>               # 回退给发起人(story=creator, bug=reporter)
tapd bug update <id> --owner=<上报人>
tapd story update <id> --status=resolved             # 完成标记状态（强制）
tapd bug update <id> --status=resolved --resolution=fixed
tapd comment add --entry-type=stories|bug --entry-id=<id> --description="..."   # 评论（强制）
tapd comment list --entry-id=<id> --entry-type=stories|bug --limit=20           # 查是否回复

# 提交关键字（放 commit 信息末尾，TAPD 靠它关联）
tapd commit-msg get --object-id=<id> --type=story|bug

# 认证
tapd auth login --access-token <TAPD_ACCESS_TOKEN>
tapd workspace info

# 部署 / 构建
cd /home/ai/kylin/deploy/docker-compose && ./start.sh && docker compose ps   # 后端/容器类
cd /home/ai/kylin && bash scripts/deploy-frontends.sh <admin|skillhub|client|landing|all>  # 前端静态目录（必做，本地 build ≠ 发版）
cd /home/ai/kylin && bash scripts/deploy-drift.sh --check   # 对账：main 已改但线上未部署的模块
cd /home/ai/kylin && bash scripts/deploy-drift.sh --apply   # 对账并自动增量部署漂移模块（人工直推 main 兜底）
cd /home/ai/kylin && mvn -pl <模块> -am compile -DskipTests
cd /home/ai/kylin/<前端目录> && npm install && npm run build   # 或 vue-tsc --noEmit

# 通知
/home/ai/kylin/automation/tapd-autodev/scripts/notify.sh "麒麟AI-完成" "条目 #xxx 已实现并合入 main，TAPD 状态与评论已更新" markdown
```

## 10. 项目速查（麒麟AI中台 / kylin）
- 示例公司企业级 AI 平台：大模型 API 统一网关/中继、MCP 协议网关、Agent、技能市场、知识库、可观测、认证授权（Sa-Token）。Java(pom 17)+Spring Boot 3.2.5+WebFlux；Maven 多模块（无 mvnw）；前端多个独立 Vue3+Vite。
- 模块：gateway(9000)、ai-relay(8000)、auth(8086)、mcp-gateway(8081)、agent(8082)、skill-market(8083)、knowledge-base(8084)、observability(8085)、admin(smart-admin)、common(共享)。
- 提交规范：Conventional Commits + 中文 `<type>(<scope>): <标题>`；scope 例 skill/mcp/ui/billing/api-gateway/docs；分支 `feature/<taId>-<slug>`。
- 无根级 CI：完成线 = 相关模块编译通过 + 相关单测 + 变更范围自检（+部署冒烟，环境可用时）。
- `skillhub/`、`chat-legacy` 独立仓库不动；`.gitignore` 忽略 target/、node_modules/、logs/、.env。

## 11. 通知通道（聚合云推）
- `POST https://tui.juhe.cn/api/plus/pushApi`，form 参数：`token`、`service_id`、`title`(≤20)、`content`(≤4000)、`doc_type`(默认 txt)
- 响应 `{"code":200,...,"reason":"success"}`；错误码：101 token / 102 service_id / 103 服务关闭 / 104 标题长 / 105 内容长 / 106 服务异常 / 107 路径错 / 108 系统错
- 限流每小时 ≤50 次。

## 12. 安全红线
- TAPD 与聚合云推凭据只通过环境变量或运行用户私有配置注入，不写入代码、文档或日志；任何对外副本发布前都要完成密钥轮换与脱敏。
- 不 force push、不 `git reset --hard`、不删他人提交/文件；部署只动项目自有 docker-compose 栈。
- 需求重大不明/破坏性/外向性操作 → 先通知用户拍板。
