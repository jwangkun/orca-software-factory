# 新建 / 改造 Bot 时的提示词装配模板

> 用法：创建新 Bot 前先复制本文件，填完再调用 `orca bot create --offer`。**不可自行创建**，需库主点「Create bot」。

## 1. 角色定位（先回答）

- Bot 名称：
- 角色层：协调者 / 实现者 / 独立验证者 / 其他（写清不可兼任项）
- 对应 `bots/manifest.json` 的 `bot_id`：
- 是否已有同类 Bot（`orca bot list` 输出粘贴）：

## 2. Prompt 包（从 `docs/BOT-ALLOCATION.md` 抄，不自由发挥）

- 核心 Prompt ID：
- 按需 Prompt ID（on_demand）：
- 明确禁止加载的 Prompt：

## 3. `orca bot create --offer` 命令模板

```bash
orca bot create --offer \
  --name '<Bot 名>' \
  --purpose '<职责一句话> ｜ prompt-pack: <bot-id>' \
  --watches '<它读什么：分派卡 / 证据 / 信号 / 队列>' \
  --does '<它做什么：写路径隔离、验证边界>' \
  --reports '<PASS | ISSUES | BLOCKED + 证据路径>'
```

## 4. SOUL / AGENTS 拼装片段（创建后写入 `~/.orca/bots/<dir>/prompts/SOUL-PACK.md`）

```markdown
# <Bot 名> · Prompt Pack

> 来源：orca-software-factory / bots/<bot-id>.md（已安装，勿手改）

## 必读协议
- [ ] ../orca-software-factory/SKILL.md（Step 0–6、权限表、质量闸门）
- [ ] prompts/core/orca-factory/dispatch-card.md（分派卡四件事）

## 本角色 Prompt 包
<逐条列出已分配的 Prompt ID 与路径，每条附一句话「何时用」>

## 验证与回报
- 判据可观测；证据落点；PASS / ISSUES / BLOCKED + 证据路径
- 独立验证者不得由实现者兼任；绿 CI 不自动授权合并

## 权限边界
- 自动：<可逆、不对外>
- 需库主确认：<合并主分支 / 改规则画像 canonical / 改自动化 prompt>
- 禁止：<对外发布 / 批量删除 / 写密钥 / git push>
```

## 5. 创建后验收

```bash
./scripts/install-prompts.sh --bot <bot-id> --check
./scripts/install-prompts.sh --bot <bot-id>
orca bot list
./scripts/verify-repo.sh
```

- [ ] `orca bot list` 出现新 Bot
- [ ] `prompts/INDEX.md` 列出已安装 Prompt
- [ ] 三角色分离（独立验证者 ≠ 实现者）
- [ ] `scripts/verify-repo.sh` 0 错误
