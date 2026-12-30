---
name: memory-loop
description: "归属：Chief（curator）→ 库主审批。任何 Bot 不得直改 canonical。"
---

# 记忆回流（Memory Loop）

> 归属：Chief（curator）→ 库主审批。任何 Bot 不得直改 canonical。

## 链路

`signal → proposal → review → canonical → bootstrap → lint`

| 阶段 | 谁做 | 落点 | 约束 |
|---|---|---|---|
| signal | 任何 Bot（只追加） | `00_底座/记忆工厂/signals/YYYY-MM/SIG-…` | 不改 canonical；记录缺口 / 矛盾 / 摩擦 / 过期 |
| proposal | Chief（curator） | `proposals/PROP-…` | 提议者不自审；guidance 类只能库主批 |
| review | 库主或授权代审 | `reviews/REV-PROP-…` | 对外、规则、画像、canonical 需库主确认 |
| canonical | 批准后按 `_SOP.md` §4 六步 | facts / skills / guidance / decisions | 六层八目录结构、七字段 frontmatter、`[[短名]]` 零死链 |
| 分发 | `build_bootstrap.py --all` | `00_底座/分发/bootstrap-<角色>.md` | 四角色均在 token 预算内 |
| 闸门 | `vault_lint.py --quiet`、`check_refs.py`、`kb_lint.py --limit 0` | `05_运转/自动化/reports/` | 0 ERROR，死链 0 |

## 与 brainmaxxing 的映射

| brainmaxxing | Obsidian 记忆工厂 |
|---|---|
| `reflect` / `ruminate` / `meditate` | signal 捕获 → proposal 归纳 → review 审批 |
| `brain/` Markdown 库 | `00_底座/记忆工厂/`（Obsidian 兼容） |
| 静态规则写不下的经验 | guidance / decisions 卡片（带来源与生效范围） |

## 红线

脱敏、不编造数字（数字须有证据）、不替库主定位、能逆不删先证据、规则画像改动需库主确认、Agent 不 git 提交。
