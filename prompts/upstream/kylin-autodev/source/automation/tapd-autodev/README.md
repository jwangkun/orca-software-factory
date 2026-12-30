# tapd-autodev · 服务器部署与定时任务说明

本目录是**提交到 GitLab 的服务器版**自动化套件，服务器 `git pull` 后即可使用。
TAPD access_token、聚合云推 ServiceID/Token 等凭据只通过环境变量或运行用户私有配置文件提供；本目录副本不含真实值，统一以 `<占位符>` 展示。

## 一、服务器拉取与安装（一次性）

```bash
# 1) 同步代码（含本套件）
cd /home/ai/kylin && git pull origin main

# 2) 一键安装：装 tapd CLI + TAPD 认证 + 绑定工作区 + 写每小时 cron
cd /home/ai/kylin/automation/tapd-autodev && bash setup-server.sh
```

## 二、定时任务（装好后 crontab 里就是这个）

```
0 * * * * /home/ai/kylin/automation/tapd-autodev/run-autodev.sh >> /home/ai/.tapd-autodev/logs/cron.log 2>&1
```

- 每小时整点触发；`run-autodev.sh` 自动：`cd /home/ai/kylin` → flock 防重叠 → 读取 `AGENT_CMD`（默认 `pi -p`）→ 用一段提示词调用 Agent 执行 `SKILL.md` 一轮 → 写日志 → 失败推送"麒麟AI-自动化失败"。
- **限流退避重试**：模型平台并发档位有限，命中 429（`concurrency_limited`/`rate_limit_error`）时按 60s→120s→240s 退避重试，最多 3 次（`MAX_RATE_RETRIES` 可覆盖），避免一次限流打掉整轮。
- 改频率：`crontab -e`（`*/30 * * * *`=每30分钟、`0 */2 * * *`=每2小时）。
- 先手工试跑：`/home/ai/kylin/automation/tapd-autodev/run-autodev.sh`，日志 `tail -f /home/ai/.tapd-autodev/logs/run_*.log`。

## 三、定时任务如何"启动 pi agent 调用 skill"

cron 不会直接"调用 skill"——执行链路是：

```
cron (每小时)
   └─ run-autodev.sh
        ├─ flock 防重叠
        ├─ 使用 AGENT_CMD（默认 pi -p；可由运行环境覆盖）
        └─ 执行: <AGENT_CMD> "请按 /home/ai/kylin/automation/tapd-autodev/SKILL.md 执行一轮自动开发……"
              └─ pi agent 读取 SKILL.md，按其中的命令干活（tapd/git/mvn/npm/部署/通知）
```

如果你的 pi 启动命令不在自动探测列表里，编辑 `run-autodev.sh` 顶部这一行：

```bash
AGENT_CMD="${AGENT_CMD:-pi -p}"   # 按需通过环境变量覆盖，例如 AGENT_CMD="python3 /home/ai/pi/main.py"
```

前提：
- pi 能**非交互/无 TTY** 运行（cron 没有终端），并能读写 `/home/ai/kylin`；
- pi 登录凭据（它自己的模型 key 等）已配好；
- 服务器能访问 GitLab、TAPD(api.tapd.cn)、聚合云推；
- `tapd` 在 PATH（setup-server.sh 已装到 ~/.local/bin 并写入 ~/.bashrc；cron 是非登录 shell，若找不到，在 run-autodev.sh 顶部加 `export PATH="$HOME/.local/bin:$PATH"`）。

## 四、文件清单

```
automation/tapd-autodev/
├── SKILL.md            # 服务器版技能（cron 实际使用，凭据外置）
├── README.md           # 本文档
├── run-autodev.sh      # cron 入口（防重叠+调 pi+日志+失败通知）
├── dispatch.sh         # 交互/主代理入口（setsid 独立派发一轮，不阻塞主会话）
├── setup-server.sh     # 一键安装（tapd CLI+认证+工作区+cron）
└── scripts/
    └── notify.sh       # 聚合云推推送（凭据外置）
```

运行时产物（`queue.json`、`queue.json.bak*`、`briefing-*.md`、`.tapd.json`、日志）
由同目录 `.gitignore` 排除，不入库。
