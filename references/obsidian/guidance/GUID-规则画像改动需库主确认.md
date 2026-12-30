---
type: guidance
id: GUID-规则画像改动需库主确认
title: "规则 / 画像 / 已发布原文 / .obsidian 只读：改动需库主确认；Agent 不执行 git commit/push"
description: "要改 00_底座/规则、00_底座/画像、99_归档、已发布原文、.obsidian 配置或准备 git commit/push 前必须看：这些只有库主能改；Agent 只能在回报里提修订建议；git 版本动作由库主做（库主明确指示除外）"
scope: all
priority: high
policy_rule: "禁止 Agent 自行改规则 / 画像 / 已发布原文 / 99_归档 / .obsidian；禁止 git commit/push（库主明确指示除外）。"
anti_patterns:
  - 自动「优化措辞」改规则文件
  - 帮库主 commit 并 push 到 GitHub
  - 改 .obsidian/community-plugins.json 或 workspace.json
status: active
trust: owner
confidence: high
observed_at: 2026-12-25
last_confirmed: 2026-12-25
review_after: 2027-06-25
derived_from:
  - 00_底座/规则/仓库规则.md
  - 00_底座/记忆/决策日志.md
supersedes: null
pinned: true
locked: true
tags: [规则, 记忆]
---

# 规则 / 画像改动需库主确认；Agent 不执行 git 版本动作

## 必须
- 发现规则有问题：照规则做完当次任务，在回报里写「建议修改第 X 条，理由是 Y，证据是 Z」。
- 库主确认后由库主改规则 / 画像，并更新 `updated`、记 `00_底座/记忆/决策日志.md`、同步 `AGENTS.md` 摘要（库主授权 Agent 代笔时除外）。

## 禁止
- 改 `00_底座/规则/`、`00_底座/画像/` 的既有结论；改 `.obsidian/`、`.smtcmp_*`、`.story-map*`。
- 执行 `git commit`、`git push`、`git reset`（库主明确指示除外）。
- 把同一篇内容复制到两个域。

## 边界
- 可写区见 `AGENTS.md` §2–§4 与 `00_底座/规则/目录职责.md`。
- 本次 v2.0 迁移的提交与 tag 是库主明确授权的例外（见 `00_底座/DESIGN-REAL.md`）。
