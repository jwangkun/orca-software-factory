---
type: decision
id: DEC-2026-10-21-10-补frontmatter只干跑
title: "对全库批量补 frontmatter 只做干跑，不直接写回"
description: "有人要批量给存量笔记补 frontmatter 字段时引用：2026-10-21 已定只干跑不写回；kb_frontmatter.py 已就绪未 --apply，补字段需库主确认后再执行"
status: active
decided_at: 2026-10-21
decided_by: owner
domain: 工具
outcome: pending
consequences:
  - kb_frontmatter.py 保持默认干跑
  - 补字段作为下一批任务待库主确认
trust: owner
confidence: high
observed_at: 2026-10-21
last_confirmed: 2026-10-21
review_after: null
derived_from:
  - 00_底座/记忆/决策日志.md
  - 05_运转/自动化/scripts/README.md
supersedes: null
pinned: false
tags: [决策]
---

# DEC-2026-10-21-10｜批量补 frontmatter 只干跑

- **背景**：写回会改动上千个文件，误写难回滚。
- **最终决定**：只做干跑，不直接写回。
- **实际结果**：`kb_frontmatter.py` 已就绪，尚未 `--apply`（2026-12-25 状态未变）。
- **验证状态**：待验证
- **来源**：`00_底座/记忆/决策日志.md`；`05_运转/自动化/scripts/README.md`
- **关联行动**：W-001 补 frontmatter 待库主确认
