---
type: decision
id: DEC-2026-10-21-05-Agent不git提交-规则画像需人确认
title: "Agent 不执行 git commit/push；规则与画像的改动需库主确认"
description: "有人让 Agent 提交代码、push 到 GitHub 或改规则/画像时引用：2026-10-21 已定 Agent 不执行 git commit/push，规则与画像的改动只有库主能确认；Agent 只能提修订建议"
status: active
decided_at: 2026-10-21
decided_by: owner
domain: 架构
outcome: validated
consequences:
  - 写入 AGENTS.md 与 仓库规则.md
  - 误改会被所有后续任务放大的风险被阻断
  - v2.0 迁移的提交与 tag 属库主明确授权的例外
trust: owner
confidence: high
observed_at: 2026-10-21
last_confirmed: 2026-10-21
review_after: null
derived_from:
  - 00_底座/记忆/决策日志.md
  - 00_底座/规则/仓库规则.md
supersedes: null
pinned: true
tags: [决策]
---

# DEC-2026-10-21-05｜Agent 不执行 git 版本动作；规则与画像需库主确认

- **背景**：规则和画像的错误会被所有后续任务放大；版本动作应由库主决定节奏与粒度。
- **最终决定**：Agent 不执行 `git commit / push / reset`；`00_底座/规则` 与 `00_底座/画像` 的既有结论改动需库主确认。
- **当时约束**：仓库有 GitHub remote，且有 obsidian-git 自动提交。
- **实际结果**：写入 `AGENTS.md` 与 `00_底座/规则/仓库规则.md`；成为 `GUID-规则画像改动需库主确认` 的来源。
- **验证状态**：已验证
- **来源**：`00_底座/记忆/决策日志.md`；`00_底座/规则/仓库规则.md`
- **关联行动**：无
