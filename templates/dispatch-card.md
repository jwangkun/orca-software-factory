# 分派卡 · <任务名>

## 0. 身份与来源
- 工单来源：`<tapd | github-issues | linear | jira | gitlab-issues | manual>`，条目：`<id>`，链接：`<url>`
- 仓库 / 分支 / 主分支：`<repo url>` / `feature/<id>-<slug>` / `main`
- 任务等级：`small | medium | large`（small 走单人闭环；medium/large 走多角色）
- 谁判：独立验证者 `<bot>`；实现者不得判通过

## 1. Frame（写死四件事，缺一不进下一步）
- 目标：`<一句话，不写「优化一下」>`
- 完成判据（done predicate，必须可观测，覆盖 L1–L4）：
  - L1 代码：`<实现 + 构建/单测命令与期望输出>`
  - L2 合并：`<ff-only 合入 main 并推送，禁止 force>`
  - L3 部署与线上验证：`<drift check + 真实 URL 200（跟随 30x），本地 build ≠ 已发版>`
  - L4 回写与通知：`<工单状态 resolved + 完成评论 + 通知通道>`
- 权限边界：
  - 自动：只读检查、独立 worktree 写入、本地测试、写 signals、取证
  - 需库主确认：合并主分支、改规则/画像/canonical、改 automation prompt、生产部署、数据库迁移、登录支付
  - 禁止：对外发布、force push、reset --hard、删他人提交、写密钥进产物、无证合并
- 证据落地：`artifacts/verify-<date>/`（截图/录屏/响应体/日志 + sha256 manifest + 复跑命令）

## 2. Fan out
- 并行子任务与落地写路径（互不重叠）：`<…>`
- 子代理边界（briefing）：只实现白名单文件；不得 commit/push、不得操作工单、不得改 `queue.json`/`workflow-state.json`
- 回报格式：`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令

## 3. Verify（无证不合）
- 真实验证路径：`<verify-<app> 特性文件 / 手工路径>`；不接受「能编译」「单测过了」
- 独立验证者：`<Test&Verifier | PR 评审>`（非实现者）
- 机器闸门：`<lint / test / vault_lint / check_refs / kb_lint>`
- 决策轨迹：`decisions.tsv`（长任务/无人值守必填）

## 4. Merge
- 串行队列顺序：`<…>`；合并前重跑验证，合并后跑全量闸门
- 冲突处理：停下判断，不强 rebase 覆盖；push 被拒 ≤3 次，禁 force

## 5. Writeback
- 工单：`<适配器> update <id> <type> resolved` + `comment` 写实际做法/commit/证据
- 记忆：`signals/` → `proposals/`（提议者不自审；guidance 仅库主批）
- 通知：通道 `<juhe|feishu|slack|wecom|doubao|stdout>`；**豆包只发纯文本 + 证据路径，不发视频/图片**

## 6. Correct
- 本次重复纠正：`<第二次出现？选最高可行层：结构消除 > lint/CI > 行为测试 > 文档>`
- 新闸门须在历史错误上验证「当时会失败」

## 7. 失败与升级
- 重试上限：构建/部署/接口 1 次，push ≤3 次，验证修复循环 ≤3 次
- 硬失败通知人、不自动重试：Docker 反复起不来、凭据失效、需求歧义、破坏性/外向性操作
