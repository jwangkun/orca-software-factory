# 适配器层：任务源、代码仓、通知、部署

本目录把「外部系统」与 Orca 软件工厂的六步协议接起来。每条适配器都遵守同一契约，换平台只换适配器，不改协议。

## 1. 任务源（`adapters/tasks/`）

统一契约见 `lib/common.sh`：`list / show <id> / claim <id> / comment <id> <type> <text> / update <id> <type> <status> / whoami`。

| 来源 | 适配器 | 认证 / 依赖 | 备注 |
|---|---|---|---|
| TAPD | `tasks/tapd.sh` | `tapd-ai-cli` v1.0.0；`~/.tapd.json`（`access_token`, chmod 600）+ 仓库根 `.tapd.json`（`workspace_id`） | 支持 bug / story / task；`认领即评论` 铁律写进流程 |
| GitHub Issues | `tasks/github-issues.sh` | `gh auth login` 或 `GITHUB_TOKEN`；`GH_REPO=owner/repo`（默认取当前仓库） | 分配给我且 open；完成后 close |
| Linear | `tasks/linear.sh` | `LINEAR_API_KEY`（GraphQL）；`LINEAR_USER_NAME` 用于认领 | 状态回写需按团队 stateId 调整 |
| Jira | `tasks/jira.sh` | `JIRA_URL` + `JIRA_EMAIL` + `JIRA_API_TOKEN`（Cloud）；Server 用 `JIRA_PAT` | `JIRA_JQL` 默认 assignee=currentUser() AND Unresolved；流转名用 `JIRA_RESOLVED_TRANSITION` 覆盖 |
| GitLab Issues | `tasks/gitlab-issues.sh` | `GITLAB_TOKEN`（api scope）、`GITLAB_PROJECT`（数字 ID 或 URL-encoded 路径）、`GITLAB_URL`（默认 gitlab.com，自建填实例地址） | 公共与私有实例通用 |
| 手工 / 本地 | `tasks/manual.sh` | 无；`ORCA_TASK_FILE`（默认 `todos.jsonl`） | JSONL 一行一条 |

清单与能力声明：`tasks/sources.json`。所有适配器共享 `ORCA_ADAPTER_DRY_RUN=1`（只打印命令，不产生副作用——用于测试与演练）。

## 2. 代码仓（`adapters/codehosts/`）

契约：`clone / checkout <branch> <base> / commit <msg> / push <branch> / merge-request|pr <branch> <title> / merge <branch> / status`。

| 平台 | 适配器 | 认证 / 依赖 | 私有仓库 |
|---|---|---|---|
| GitHub | `codehosts/github.sh` | `gh auth login` 或 `GITHUB_TOKEN` + git 凭据 | https（PAT / `~/.git-credentials`）或 SSH |
| GitLab | `codehosts/gitlab.sh` | `GITLAB_TOKEN`（api）+ `GITLAB_PROJECT` + `GITLAB_URL` | 自建实例直接改 `GITLAB_URL`；PAT / deploy token / SSH key 均可，MR 走 REST |
| 通用 Git | `codehosts/generic-git.sh` | 任意 git 远端（含 Gitee / Bitbucket / 自建裸仓） | SSH key 或 HTTPS 凭据；无 MR API |

**安全红线**（与 Kylin 一致）：绝不 `git push --force`、绝不 `git reset --hard`、绝不删除他人提交；合并主分支默认走 `ff-only` 且需库主确认。

## 3. 通知（`adapters/notify/`）

```bash
./adapters/notify/notify.sh --list
./adapters/notify/notify.sh stdout "标题" "内容" markdown
./adapters/notify/notify.sh juhe   "麒麟AI-完成" "条目 #xxx 已合入 main" markdown
```

- `capabilities.json` 声明每个通道**支持与拒绝**的载荷类型；`notify.sh` 在发送前拦截不支持的 `video/image/file/card`，返回 2 并提示改用「文本摘要 + 证据路径/链接」，**不做静默降级**。
- **豆包（`doubao`）**：纯文本通道，明确拒绝视频/图片/文件。实现为 `DOUBAO_NOTIFY_CMD`（自定义命令）或 `DOUBAO_WEBHOOK_URL`；都未配置时降级写 `~/.orca-software-factory/notify-doubao.log` 并在 stderr 说明未真正发送。  
  Kylin 文档包中**没有任何豆包/视频发送代码**（已 grep 核实）；这里按「豆包不支持视频 → 找一个 Bot 专职负责此事」的决策，把「视频证据生成」交给 `ops-steward`（Recorder 角色），豆包只收文本摘要与链接。
- 其它通道：`juhe`（聚合云推，每小时 ≤50）、`feishu`、`slack`、`wecom`、`stdout`。

## 4. 部署与漂移（`adapters/deploy/` + `adapters/hooks/`）

- `deploy/drift.sh`：通用漂移对账，读项目根 `deploy.spec.json`（模板 `templates/deploy.spec.json`）比对 `main` 最后提交时间与 docker 容器 `StartedAt` / 线上目录 mtime；`--check` 只报告，`verify` 检查 `verify_urls` 真 200（`curl -L` 跟随重定向）。
- `hooks/post-merge`：`git config core.hooksPath adapters/hooks` 后，`main` 合并/拉取自动后台跑漂移检查。
- `lib/evidence.sh`：统一证据落盘（`artifacts/verify-<date>/` + sha256 manifest）。

## 5. 运行环境变量

| 变量 | 作用 |
|---|---|
| `ORCA_ADAPTER_DRY_RUN=1` | 所有适配器只打印不执行 |
| `ORCA_REPO_DIR` / `ORCA_BASE_BRANCH` | 代码仓工作树 / 主分支 |
| `ORCA_TASK_FILE` | 本地任务源 JSONL |
| `GH_REPO` / `GITLAB_PROJECT` | 目标仓库 |
| `ORCA_DEPLOY_SPEC` | 漂移对账规格文件 |
| `ORCA_FACTORY_LOG` | 适配器日志（默认 `~/.orca-software-factory/adapters.log`） |

## 6. 自检

```bash
./adapters/notify/notify.sh --list
./adapters/notify/notify.sh --supports doubao video; echo "exit=$?  # 应为 1（拒绝）"
ORCA_ADAPTER_DRY_RUN=1 ./adapters/tasks/manual.sh list
ORCA_ADAPTER_DRY_RUN=1 ./adapters/codehosts/generic-git.sh status
./scripts/verify-repo.sh
```
