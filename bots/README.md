# Bot Prompt 分配清单

本目录是**建 Bot 时分配提示词的唯一入口**：

- [`manifest.json`](manifest.json) — 机器可读：`bot_id → core / on_demand / 权限边界`，供 `scripts/install-prompts.sh` 与校验脚本读取。
- `<bot-id>.md` — 每个 Bot 一张分配卡，由 manifest 生成，列出 Prompt 路径、何时用、权限三栏。
- 角色矩阵与新建流程见 [`../docs/BOT-ALLOCATION.md`](../docs/BOT-ALLOCATION.md)，装配模板见 [`../templates/bot-creation-prompt.md`](../templates/bot-creation-prompt.md)。

## 11 个真实 Orca Bot

| bot_id | Orca 名称 | 角色层 |
|---|---|---|
| `chief` | Chief | 协调者 / 串行合并 / curator |
| `fullstack-engineer` | FullStack 工程师 | 实现者（独立 worktree） |
| `test-verifier` | Test&Verifier | **独立验证者（无降级）** |
| `pr-reviewer` | PR 评审 | 独立复核（第二验证者） |
| `bug-investigator` | Bug 调查 | 复现与根因定位 |
| `architect` | Architect | 方案与边界判断 |
| `pm-design` | PM&Design | 需求 → spec / PRD / UX |
| `ops-steward` | 运维管家 | 部署校验 / 服务器 / worktree |
| `content-officer` | 内容创作官 | 内容运营闭环 |
| `ai-opportunity` | AI 商机情报 | 每日情报日报 |
| `support-team` | Suport Team | Slack 分发与初筛 |

最小可运行集：`chief` + `fullstack-engineer` + `test-verifier`。独立验证者不得由实现者兼任，`verify-*` 与 `core/verify-gate` 只分配给验证角色。

## 安装

```bash
./scripts/install-prompts.sh --check
./scripts/install-prompts.sh
./scripts/verify-repo.sh
```
