---
name: verify-gate
description: "归属：Test&Verifier / PR 评审。任何时候都不得由写这段代码的人判通过。"
---

# 验证铁律（Verify Gate）

> 归属：Test&Verifier / PR 评审。任何时候都不得由写这段代码的人判通过。

## 四问（先回答再动手）

1. 用户能在这个应用里做什么？
2. 怎么到达那个功能？
3. 用什么驱动它并看到可观测终态？
4. 哪里最容易骗人（编译过、单测绿、只测了 mock、坐标脆断）？

## 代码仓硬要求

每个项目仓必须有 `.claude/skills/verify-<app>/SKILL.md`（Cursor 用 `.cursor/skills/`）与 `features/README.md` + 3–5 个特性文件，六节填实：

- **Launch / Doctor / Drive / Evidence / Cleanup / Helpers**
- 稳定句柄，不用坐标和 tab 顺序
- **生成即自证**：写完按自己的说明端到端跑通至少 1 个 mapped 特性，清理后证据仍在
- 代码变更同步更新特性地图

## 证据优先级

1. 真实运行产物（响应体、截图/录屏、日志、落库行、前后计数）
2. 机器闸门（lint / typecheck / test / `vault_lint.py --quiet` / `check_refs.py` / `kb_lint.py --limit 0`）
3. 决策轨迹（`decisions.tsv`：`ts/phase/decision/why/evidence/result`，只追加）

## 判据原文（可直接引用）

- `Green CI alone never authorizes a merge.`
- `'It compiles' is not evidence.`
- `the agent that judges a change is never the one that wrote it`

## 回报格式

`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令。任何一项缺失 → `ISSUES`，不进入串行合并队列。
