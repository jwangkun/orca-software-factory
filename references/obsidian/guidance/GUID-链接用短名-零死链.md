---
type: guidance
id: GUID-链接用短名-零死链
title: "链接规范：用 [[短名]]，不留死链；未建的写普通文字 +（链接待建）"
description: "写任何笔记、索引、内容卡需要加链接时加载：库内链接用 [[短名]]（不写路径、不写 .md、不包网址）；目标不存在的写普通文字 +（链接待建）或（附件未入库）；新笔记至少一条出链或入链；收尾跑 kb_lint / vault_lint 不让死链增加"
scope: all
priority: normal
policy_rule: "库内链接一律 [[短名]]；禁止指向不存在文件的 [[链接]]；未建的写纯文本并标注；每次任务收尾死链不得增加。"
anti_patterns:
  - 写 [[03_知识/运维与基础设施/xxx]] 带路径
  - 写 [[xxx.md]] 带扩展名
  - 为了「以后会建」先造一条死链
  - 用 [[...]] 包外部网址
status: active
trust: owner
confidence: high
observed_at: 2026-12-25
last_confirmed: 2026-12-25
review_after: 2027-06-25
derived_from:
  - 00_底座/规则/命名与元数据规范.md
  - 05_运转/自动化/scripts/README.md
supersedes: null
pinned: false
locked: false
tags: [规则, 记忆]
---

# 链接规范：用 [[短名]]，零死链

## 必须
- 基础：`[[笔记名]]`；别名：`[[笔记名|显示名]]`；小节：`[[笔记名#小节]]`。
- 目标不存在：写普通文字 + `（链接待建）`（附件写 `（附件未入库）`），不要制造死链。
- 新笔记至少一条出链或入链；文末加 `## 相关` 列 2–5 条真正相关的笔记。
- 收尾跑 `python3 05_运转/自动化/scripts/kb_lint.py --limit 0` 与 `check_refs.py`，死链不得比上次多。

## 禁止
- 带路径或 .md 的 wikilink；`[[https://…]]`；指向不存在文件的 `[[…]]`。
- 沿用 Notion 导出的百分号编码相对链接。

## 边界
- `99_归档/` 里的旧链接不算断（kb_lint 允许命中归档）；v2.0 已把 95 条不可解析的旧 wikilink 改为纯文本（见迁移报告）。
