---
type: sop
title: "记忆工厂 SOP"
domain: 记忆
status: 生效
source: internal
created: 2026-12-25
updated: 2026-12-25
tags:
  - 记忆
  - SOP
---

# 记忆工厂 · SOP

> 给所有 Agent 与库主：四层活记忆怎么读、怎么写、怎么复核。规则摘要见 `00_底座/规则/记忆工厂协议.md`；字段策略见 `_schema/policy.md`。

## 1. 文件布局

```
00_底座/记忆工厂/
  _索引.md                 常驻索引（≤8 KB；pinned 条目必须出现；常驻警示置顶）
  _SOP.md                  本文件
  _变更日志.md             发布 / ingest / 迁移的追加日志
  facts/                   F-<entity>-<predicate>.md
  skills/                  SKL-<slug>.md
  guidance/                GUID-<slug>.md
  decisions/               DEC-YYYY-MM-DD-NN-<slug>.md
  signals/YYYY-MM/         SIG-YYYY-MM-DD-<kind>-<slug>.md（只追加）
  proposals/               PROP-YYYY-MM-DD-NN-<slug>.md
  reviews/                 REV-<proposal id>.md
  queue/graduation-queue.md
  _schema/policy.md        角色与命名空间策略
```

## 2. 读（所有 Agent）

1. 先读 `_索引.md`（bootstrap 已含）。常驻警示置顶，逐条遵守。
2. 要细节：按索引链接读对应卡片；`grep -rl "<关键词>" 00_底座/记忆工厂/` 兜底。
3. 卡片里的 `description` 是检索路由；`derived_from` 指向权威原文（`00_底座/画像/`、`00_底座/规则/`、`03_知识/`）。
4. 冲突优先级：库主当次指令 > `00_底座/规则/` > `00_底座/画像/` > decisions / guidance（新者优先）> `03_知识/` 已验证笔记 > `00_底座/记忆/` 旧三件 > 自己的记忆或推断。

## 3. 写（谁怎么写）

| 想写什么 | 谁 | 怎么写 | 审批 |
| --- | --- | --- | --- |
| 缺口 / 矛盾 / 摩擦 / 过期 / 观察 | 任何 Agent | 在 `signals/YYYY-MM/` 新建（模板 `02_方法/模板/T-信号.md`） | 无（只追加） |
| 事实 / 技能 / 指导 / 决策 新增或修改 | Curator（内容创作官 / Chief 整理角色）或库主 | `proposals/PROP-…`（模板 `T-提议.md`）；写全「改哪个文件 + 新内容 + 依据 + 关闭哪些 signal」 | Reviewer = 库主；普通条目可由授权的 Chief 代审；**guidance、对外口径、报价类只能库主本人批**；提议者不能自审 |
| 库主本人的直接决定 | 库主 | 直接写 canonical（等于自批） | — |
| 跨场景规则候选 | 任何 Agent | `queue/graduation-queue.md` 加 `watching (new)` 行或 `count+1` | 只有库主改 `approved` 才可晋升 `guidance/` |
| 跨天行动状态 | 库主 / 授权 Curator | 直接改 `05_运转/行动/行动总览.md` | — |

## 4. 发布步骤（proposal 被 approve 后）

1. 把卡片写入 `facts|skills|guidance|decisions/`（新文件或更新旧文件）。
2. proposal `status: published`；若动到旧条目：旧条目 `status: superseded`、新条目 `supersedes: <旧 id>`。
3. 关联 signal：`status: resolved`、`resolves: <proposal id>`。
4. 更新 `_索引.md`：新增或修改对应一行；`pinned: true` 的必须出现。
5. 追加 `00_底座/记忆工厂/_变更日志.md`：`## [YYYY-MM-DD] decision | <描述> — <proposal id>`。
6. 跑 `python3 05_运转/自动化/scripts/build_bootstrap.py --all` 与 `python3 05_运转/自动化/scripts/vault_lint.py --quiet`。

## 5. 每周节奏（Curator，约 30 分钟；可放周日晚）

- 清 signals：按 kind 分组 → 能合成 proposal 的合成；重复 / 无效的写 dismissed / rejected + 理由。
- 到期复核：`vault_lint.py` 列出的 `review_after` 过期条目 → 确认后只改 `last_confirmed`；真过期发 `stale`。
- 看 `queue/`：count 增长的候选提醒库主批。
- 更新 `_索引.md` / 重跑 bootstrap。

## 6. 写作要点

- 一条事实一个文件；一条不写「另外 / 还有 / 顺便」。
- `description` 按「犯错前会想什么」写（见 `_schema/policy.md` 的例子）。
- `confidence: high` 至少 2 条 `derived_from`；单源用 medium。
- 不写能从 `00_底座/画像/`、`00_底座/规则/`、`03_知识/` 原文读到的内容——只写一句话规则 + 指针。
- 不编造：缺来源写 `待确认`，进 signal。
