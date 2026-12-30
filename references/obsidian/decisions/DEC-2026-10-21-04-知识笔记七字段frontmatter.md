---
type: decision
id: DEC-2026-10-21-04-知识笔记七字段frontmatter
title: "知识笔记统一七个 frontmatter 字段，status 默认「待整理」"
description: "有人要改知识笔记 frontmatter 字段或加字段时引用：2026-10-21 已定七字段 title/domain/status/source/created/updated/tags，status 默认 待整理；已有 frontmatter 不覆盖，补字段只补缺的"
status: active
decided_at: 2026-10-21
decided_by: owner
domain: 架构
outcome: validated
consequences:
  - kb_frontmatter.py 按此口径补字段
  - 已有 frontmatter 不覆盖
  - v2.0 新增文件类型在 00_底座/规则/v2-词表与枚举.md 扩表
trust: owner
confidence: high
observed_at: 2026-10-21
last_confirmed: 2026-10-21
review_after: null
derived_from:
  - 00_底座/记忆/决策日志.md
  - 00_底座/规则/命名与元数据规范.md
supersedes: null
pinned: true
tags: [决策]
---

# DEC-2026-10-21-04｜知识笔记七字段 frontmatter

- **背景**：没有元数据就无法按域、按状态、按来源筛选。
- **最终决定**：七字段 `title / domain / status / source / created / updated / tags`；`status` 默认 `待整理`，避免把抓来的东西伪装成已验证结论。
- **当时约束**：约 1300 篇存量笔记刚归位；批量写回不可控。
- **放弃原因**：不加 summary/description 两套口径（v2.0 仅对编译卡片加 description）。
- **实际结果**：`kb_frontmatter.py` 就绪未 `--apply`；存量 1262 篇已有七字段但多为 待整理。
- **验证状态**：已验证
- **来源**：`00_底座/记忆/决策日志.md`；`00_底座/规则/命名与元数据规范.md`
- **关联行动**：无
