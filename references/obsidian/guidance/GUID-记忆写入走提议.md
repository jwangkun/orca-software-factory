---
type: guidance
id: GUID-记忆写入走提议
title: "不直改 canonical 记忆：执行型只发 signals，Curator 提 proposal，库主（或授权 Chief）批"
description: "想新增或修改 facts / skills / guidance / decisions 里的卡片时加载：执行型 Agent 只能往 signals/YYYY-MM/ 追加；Curator 写 proposals/PROP-…；Reviewer 在 reviews/ 批；提议者不能自审；guidance、对外口径、报价类只有库主本人批"
scope: all
priority: high
policy_rule: "禁止执行型 Agent 直改 canonical 记忆；走 signal → proposal → review → publish；提议者不能自审。"
anti_patterns:
  - 直接编辑 facts/ 里的卡片「顺手改个数字」
  - 提议者自己给自己 approve
  - 跳过 proposal 直接把经验写进 guidance/
status: active
trust: owner
confidence: high
observed_at: 2026-12-25
last_confirmed: 2026-12-25
review_after: 2027-06-25
derived_from:
  - 00_底座/规则/记忆工厂协议.md
  - 00_底座/记忆工厂/_SOP.md
supersedes: null
pinned: true
locked: false
tags: [记忆, 规则]
---

# 记忆写入走提议

## 必须
- 发现缺口 / 矛盾 / 摩擦 / 过期 / 观察 → 写 `00_底座/记忆工厂/signals/YYYY-MM/SIG-YYYY-MM-DD-<kind>-<slug>.md`（模板 `02_方法/模板/T-信号.md`）。
- Curator 写 `proposals/PROP-YYYY-MM-DD-NN-<slug>.md`；Reviewer 在 `reviews/REV-<proposal id>.md` 写 verdict；`approve` 后按 `_SOP.md` §4 六步发布。
- 口径变更：旧条目 `status: superseded`，新条目 `supersedes: <旧 id>`；旧文件不删。

## 禁止
- 直改 `facts/`、`skills/`、`guidance/`、`decisions/`（库主本人除外）。
- 提议者审自己的提议；绕过队列直接写 `guidance/`。
- 把同一事实另建 `-v2` 文件（同事实原地更新）。

## 边界
- 库主可直接写 canonical（等于自批）；旧三件 `00_底座/记忆/` 的偏好在库主确认后由 Curator 提 proposal 转正。
