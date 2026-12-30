# 子代理派工单（briefing）模板

> 来源：整合 Kylin 派工单实践（`prompts/upstream/kylin-autodev/source/automation/tapd-autodev/briefing-example.md`）。主代理写给子代理的最小充分契约。

```markdown
# Briefing · <工单 id> · <标题>

## 0. 角色规则（最高优先级，违反即终止）
- 你是实现子代理，不是主代理。
- 不得 git commit / git push / 操作工单系统 / 修改 queue.json 或 workflow-state.json。
- 只能修改以下文件（files_whitelist）：
  - <绝对路径 1>
  - <绝对路径 2>
- 不得自行派发其它子代理；不得重新设计方案（方案在 tech-design.md）。

## 1. 任务上下文
- 工单：<来源/ID/链接>
- 仓库与特性分支：<repo> / feature/<id>-<slug>（基于 main）
- 需求/复现步骤：<完整详情，不省略>
- 文件线索：<相关模块/文件>

## 2. 验收标准（必须逐条可验证）
- [ ] <验收点 1>
- [ ] <验收点 2>

## 3. 构建与验证命令
```bash
<构建命令>
<测试命令>
```

## 4. 交付格式（只回这段，≤500 字）
PT_ID: <id>
files_changed:
  - <abs_path>: <MODIFY|CREATE|DELETE>: <说明>
acceptance_check:
  - <验收点>: pass|fail
self_check:
  compile: pass|skip|fail
  lint: pass|skip|fail
  security: pass
notes: <风险与未决点>
```

## 5. 失败即上报
遇到需求歧义、依赖缺失、无法判断的冲突 → 立即回报 `BLOCKED + 原因`，不要自行猜测或扩大范围。
