---
type: decision
id: DEC-YYYY-MM-DD-NN-<slug>
title: <决策标题>
description: <当有人提议 <旧做法> 或要改 <这个主题> 时引用：<YYYY-MM-DD 决定了什么，放弃了什么>>
status: active
decided_at: YYYY-MM-DD
decided_by: <owner | curate-on-behalf>
domain: <架构|记忆|内容|选题|工具|安全|迁移>
outcome: pending
consequences:
  - <后果 1：从此以后……>
  - <后果 2>
trust: owner
confidence: high
observed_at: YYYY-MM-DD
last_confirmed: YYYY-MM-DD
review_after: null
derived_from:
  - <触发这次决策的文档/对话/signal>
supersedes: null
pinned: false
tags: [决策]
---

# DEC-YYYY-MM-DD-NN｜<决策标题>

- **背景**：<发生了什么，为什么需要选>
- **备选方案**：<A：… / B：… / C：…>
- **最终决定**：<选了哪个，具体到什么程度>
- **当时约束**：<当时只有这些信息、这些资源、这些时间>
- **放弃原因**：<被放弃的方案为什么不行>
- **原本预期**：<当时预期会发生什么>
- **实际结果**：<事后回填；未验证就写待验证>
- **验证状态**：待验证 | 已验证 | 已推翻
- **来源**：<链接 / 对话 / 文档>
- **关联行动**：<A-00x / 无>

> 决策被推翻时：不改正文历史，把 `outcome` 改 `reversed`，加一段 `## 复盘（YYYY-MM-DD）`，并新建一条 `supersedes` 的决策。
