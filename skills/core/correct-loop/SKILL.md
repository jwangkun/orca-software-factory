---
name: correct-loop
description: "归属：全体 Bot（发现与提议）、Chief（落闸门）、库主（改规则/画像确认）。"
---

# Correct 阶梯：把重复纠正固化成结构

> 归属：全体 Bot（发现与提议）、Chief（落闸门）、库主（改规则/画像确认）。

触发条件：**同一类纠正出现第二次**。第一次可以在聊天里改；第二次必须落到结构，不许再写一段 SOUL 提醒。

## 最高可行层（从高到低）

1. **结构消除**：单一数据源、删错误示例、权限归位、让错误无法表达（对应 `principle-subtract-before-you-add`、`principle-migrate-callers-then-delete-legacy-apis`）。
2. **lint / 脚本 / CI 闸门**：报错信息直接说出正确做法（`vault_lint.py`、`check_refs.py`、`kb_lint.py`、仓库 lint）。
3. **行为测试**：覆盖真实错误路径，不只测 mock（`principle-test-behavior-not-implementation`）。
4. **文档或 SOUL 提示**：最后手段，且必须注明「为何更高层不可行」。

## 验收

每条新闸门必须在一个**真实的历史错误**上验证「当时会失败」；保留「规则 ↔ 执行者」对照表，能由结构保证的规则不再靠文字提醒。

## 记忆回流

- 第一次摩擦 → `signals/YYYY-MM/SIG-…`（只追加）
- 需改 facts/skills/guidance/decisions → `proposals/PROP-…`，库主审阅；Chief 不自审
- 批准后按 `_SOP.md` §4 六步发布，并跑 `build_bootstrap.py --all` 与 `vault_lint.py --quiet`

原话：「The instruction is the symptom.」
