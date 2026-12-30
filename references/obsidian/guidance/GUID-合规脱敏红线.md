---
type: guidance
id: GUID-合规脱敏红线
title: "合规脱敏红线：任何输出不得出现客户名、内网 IP、账号口令、连接串、未公开监管材料"
description: "写草稿、对外内容、分享稿、Skill、报告或往任何 Markdown 写内容前必须看：客户名、内网 IP、账号口令、连接串、未公开监管材料一律不出现；看到明文口令只记录位置、不扩散、先报库主"
scope: all
priority: high
policy_rule: "禁止把客户名、内网 IP、账号口令、连接串、未公开监管材料写进任何对外或新增文本；发现已有明文密钥只记录位置并上报库主。"
anti_patterns:
  - 把华能内网 IP、账号口令、Oracle 连接串贴进选题或内容卡
  - 把 `03_知识/工作/华能工作/` 的配置原样做成 Skill 或分享稿
  - 在 signal / 报告里复述密钥的具体值
status: active
trust: owner
confidence: high
observed_at: 2026-12-25
last_confirmed: 2026-12-25
review_after: 2027-06-25
derived_from:
  - 00_底座/规则/仓库规则.md
  - 00_底座/画像/审稿标准.md
supersedes: null
pinned: true
locked: true
tags: [规则, 记忆]
---

# 合规脱敏红线

## 必须
- 对外内容、分享稿、Skill、报告只使用脱敏占位符（`{{HOST}}`、`{{PASSWORD}}`）。
- 发现笔记里有明文口令 / 私钥 / API Key：只记录**文件位置**，发 signal 报库主，不在任何地方复述具体值。
- `03_知识/工作/华能工作/` 的笔记只留库内，不编译成对外卡片。

## 禁止
- 客户名、公司内部系统名、内网 IP、账号口令、数据库连接串、未公开监管材料进入任何对外文本。
- 为了「完整」把生产配置贴进笔记。

## 边界
- 已知风险位置（2026-10-21 决策日志记录，库主尚未授权清理）：`03_知识/工作/华能工作/k8s/基本信息.md`、`03_知识/工作/华能工作/信保基金/` 下 SQL 脚本、`03_知识/工作/华能工作/VPN/华能openvpn.md`；2026-12-25 体检另发现 `03_知识/工作/华能工作/AI/AI配置信息.md` 与 VPN 笔记有疑似密钥 —— 见 `../signals/2026-12/SIG-2026-12-25-observation-历史明文口令与密钥待清理.md`。
