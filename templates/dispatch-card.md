# 分派卡 · <任务名>

## 1. Frame（写死四件事）
- 目标：<一句话，不写「优化一下」>
- 完成判据（done predicate）：<可观测状态；代码仓须含 verify-<app> 与特性地图自证通过>
- 权限边界：
  - 自动：<可逆、不对外>
  - 需库主确认：<合并主分支 / 改规则画像 canonical / 改 automation prompt / 启用无人值守发布合并>
  - 禁止：<对外发布、报价定价、批量删除、动 .obsidian/、写客户名或密钥进 vault、git push>
- 证据落地位置：<具体路径>

## 2. Fan out
- worker 数：<N>；各自独立 worktree / 输出路径：<…>
- 回报格式：`PASS` / `ISSUES` / `BLOCKED` + 证据路径

## 3. Verify（无证不合）
- 真实验证路径：<真实用户路径，不接受「能编译 / 单测过了」>
- 独立验证者：<非实现者>
- decisions.tsv：<长任务/无人值守任务必填>

## 4. Merge
- 串行队列：<顺序>；合并前重跑验证、合并后跑全量闸门
- 冲突处理：停下来判，不强 rebase 覆盖

## 5. Writeback
- signal / proposal 落点：00_底座/记忆工厂/{signals,proposals}/
- 审批：提议者不自审；guidance / 对外口径 / 报价仅库主批

## 6. Correct
- 本次重复纠正：<若第二次出现，选最高可行结构层并给出能在历史错误上失败的闸门>
