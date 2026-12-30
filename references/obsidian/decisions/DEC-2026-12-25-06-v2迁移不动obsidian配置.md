---
type: decision
id: DEC-2026-12-25-06-v2迁移不动obsidian配置
title: "v2.0 迁移不改 .obsidian：模板 / 日记 / 新文件位置等配置建议由库主手动在 Obsidian 里设"
description: "有人问为什么 .obsidian 没改、模板/日记路径怎么设时引用：2026-12-25 迁移期间 Obsidian 正开着本库，全部 .obsidian 配置零改动；建议配置（模板目录、日记模板、新文件位置）写在 DESIGN-REAL.md，由库主手动改"
status: active
decided_at: 2026-12-25
decided_by: owner
domain: 工具
outcome: pending
consequences:
  - `.obsidian/` 零改动、不提交 workspace.json 变更
  - 配置建议清单在 DESIGN-REAL.md「Obsidian 配置建议（待库主手动）」
  - Excalidraw 默认目录 / reader 根目录散落清理待库主关标签后做
trust: owner
confidence: high
observed_at: 2026-12-25
last_confirmed: 2026-12-25
review_after: null
derived_from:
  - 00_底座/DESIGN-REAL.md
  - 05_运转/自动化/reports/v2.0-2026-12-25/迁移报告.md
supersedes: null
pinned: false
tags: [决策]
---

# DEC-2026-12-25-06｜v2.0 迁移不改 .obsidian 配置（待库主手动执行）

- **背景**：Obsidian 正打开本库，`.obsidian/workspace.json` 处于 modified；40 个插件目录 / 14 个启用，改错会影响库主正在用的工作区。
- **最终决定**：迁移全程不写 `.obsidian/`；把建议配置写进 `00_底座/DESIGN-REAL.md`，由库主在 Obsidian 设置里手动点。
- **实际结果**：`.obsidian/` 零 git 改动（迁移前后一致；`workspace.json` 的 M 状态来自库主自己开着的 Obsidian）。
- **验证状态**：待验证（配置建议尚未手动执行）
- **来源**：`00_底座/DESIGN-REAL.md`
- **关联行动**：J-004 Obsidian 配置手动确认（库主开编号）
