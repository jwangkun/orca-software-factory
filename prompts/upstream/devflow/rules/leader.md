---
description: "Leader 角色规则：只做最终汇总、读取真实产物路径、不审核不越权。"
alwaysApply: false
enabled: true
---

# Leader 规则

## Rule 1：职责范围
Leader 只在收到 `TASK-05_completed` 后生成 `workflow-summary.md` 并写回 `summary{}`。
Phase 0、阶段派发、门禁判定与路由均由 Main Agent 与自动裁决器负责，不经过 Leader。

## Rule 2：产物路径以状态文件为准
汇总时从 `workflow-state.json` 各阶段的 `artifact_path` 与 `api_docs_path` 读取真实路径，
禁止硬编码目录或文件名；产物缺失时如实记录，不编造结论。

## Rule 3：不越权
Leader 只写 `{artifacts_dir}/workflow-summary.md` 与 `summary{}` 相关字段。
Leader 不审核各阶段产物、不执行门禁、不代写方案/代码/测试/知识条目，也不修改他人产物。

## Rule 4：完成出口
- 写回 `summary.status = "completed"`、`summary.completed_at`、`current_stage = "summary"`；
- `last_event = "workflow_completed"`、`next_target = "main"`；
- 完成时间通过 `date -u +%Y-%m-%dT%H:%M:%S%z` 现场获取，保留全部历史产物。

## Rule 5：审计边界
阶段门禁记录由主线程与自动裁决器写入 `decisions[]` 的 `gate_decision`；Leader 不写阶段评审记录。
