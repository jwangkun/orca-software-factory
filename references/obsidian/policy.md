---
type: policy
title: "记忆工厂 schema 与策略"
domain: 记忆
status: 生效
source: internal
created: 2026-12-25
updated: 2026-12-25
tags:
  - 记忆
  - 规则
---

# 记忆工厂 schema 与策略

## 角色

| 角色 | 默认承担者 | 可捕获 | 可直接写 canonical | 可审阅 | 最大 trust |
| --- | --- | --- | --- | --- | --- |
| owner | 库主（owner） | 是 | 是 | 是 | owner |
| curator | Chief 整理角色；授权的 Chief 可代审普通条目 | 是 | 否（走 proposal） | 普通条目（非 guidance / 口径 / 价格） | agent |
| executor | 其余 Agent（Claude Code / Cursor / 豆包工作 / 插件 / bot） | 是（仅 signals） | 否 | 否 | agent |

## 命名空间

| 命名空间 | 目录 | 前缀 | 允许提议者 | 审批 |
| --- | --- | --- | --- | --- |
| facts | `facts/` | `F-` | curator, owner | 库主 / 授权 Chief 代审普通 |
| skills | `skills/` | `SKL-` | curator, owner | 库主 / 授权 Chief 代审普通 |
| guidance | `guidance/` | `GUID-` | curator, owner | **仅库主** |
| decisions | `decisions/` | `DEC-` | curator, owner | 库主（架构 / 对外 / 价格类仅库主） |
| signals | `signals/YYYY-MM/` | `SIG-` | 所有 Agent | 不适用（只追加） |

## `description` 写法（最重要）

检索先匹配 `description` 与 `triggers`。用「Agent 正要犯错之前脑子里在想什么」的词汇写。

| 层 | 搜不到 | 会命中 |
| --- | --- | --- |
| guidance | `关于写作规范的说明` | `写任何对库主的回复/文档前必须看：结论先行、动词开头、标状态、给数字，句长 ≤40 字，不用 emoji 与感叹号` |
| skill | `收件箱流程` | `要把 01_输入/收件箱/待分类/ 里的文件分流到 03_知识 或选题库时加载：先判层再判域，拿不准留在待分类，48 小时清一次` |
| fact | `内容现状` | `有人问库主有没有发过作品/粉丝多少时引用：内容仍在输入与对标阶段，自有作品为零，作品库只有示例数据（as_of 2026-12-25）` |
| decision | `去重规则` | `有人提议删除重复笔记时引用：2026-10-21 已决定去重只归档、不删除，重复件移入 99_归档/重复文件/` |

## 字段（公共，必填除注明外）

`id`（=文件名主干）、`type`、`title`、`description`、`status`（active / superseded / retired）、`trust`（owner / agent / external）、`confidence`（high / medium / low）、`observed_at`、`last_confirmed`、`derived_from`（≥1，真实存在的路径或 URL）、`supersedes`（可空）、`review_after`（可空）、`pinned`（可空）、`tags`（可空）、`locked`（可空）。

分层专有字段见 `02_方法/模板/T-事实.md`、`T-技能.md`、`T-指导.md`、`T-决策.md`。

## 硬约束（`vault_lint.py` 会查）

- `id` 必须等于文件名主干；`confidence: high` 时 `derived_from` ≥2。
- `pinned: true` 总数 ≤25 且必须在 `_索引.md` 出现。
- `supersedes` 指向的旧条目必须存在且 `status: superseded`。
- 占位符 `<...>` / `{{...}}` 只许出现在模板（`02_方法/模板/`）。
