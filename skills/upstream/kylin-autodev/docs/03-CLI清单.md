# CLI 清单

## 1. Agent 执行引擎

| CLI | 路径 | 版本 | 角色 |
|---|---|---|---|
| pi | /home/ai/.local/bin/pi | 0.85.1 | 默认执行引擎，非交互模式 |
| opencode | /home/ai/.opencode/bin/opencode | - | 备选引擎（机器上存在） |
| zcode / claude / codebuddy | - | - | 备选引擎（未安装，脚本探测后跳过） |

run-autodev.sh 按顺序检查命令是否可用，取第一个命中的作为执行引擎，可通过环境变量覆盖。

## 2. TAPD CLI

| 项 | 值 |
|---|---|
| 命令 | tapd |
| 路径 | /home/ai/.local/bin/tapd |
| 版本 | 1.0.0 |
| 仓库 | `tapd-ai-cli`（GitHub 开源仓库） |

主要命令组（tapd --help 实测）：
- story：count / create / list / show / todo / update / batch-update / copy / link 等
- bug：count / create / list / show / todo / update / batch-update 等
- task：CRUD 与 todo
- comment：add / count / list / update
- auth：login
- workspace：info / list / switch
- workflow：last-steps / status-map / transitions
- 其他：iteration / release / wiki / tcase / timesheet / relation / attachment / custom-field / story-field / category / commit-msg get / image get / qiwei send / skill init / url

技能文档中使用的关键调用：
- tapd bug todo 与 tapd story todo：拉取待办
- tapd bug show 与 tapd story show：读取详情
- tapd comment add：认领评论与回写评论
- tapd bug update：设置 status=resolved 与 resolution=fixed 回写 Bug
- tapd story update：设置 status=resolved 回写需求

## 3. 构建与部署 CLI

| CLI | 用途 |
|---|---|
| git | 版本控制：fetch / pull / commit / push / merge，严禁 force |
| mvn | 后端多模块构建，产出 jar |
| npx vite | 前端生产构建，指定 base 与 production 模式 |
| docker / docker compose | 构建服务镜像并启停容器 |
| curl | 健康验证与通知 API 调用 |
| flock | 互斥锁 |
| jq | 解析 JSON 输出 |

## 4. 通知通道

通过 curl 调用聚合云推 HTTPS API，无独立 CLI；脚本 automation/tapd-autodev/scripts/notify.sh 封装。
