# 角色就绪检查与最小建队（Step 0）

> 默认读者本机可能没有现成的多 Bot 体系。先检查、后补齐、再执行六步；角色未就绪前不启动 worker。
> 本步是六步闭环的前置，不是可跳过的建议。

## 0.1 查现有角色

```bash
orca bot list
```

`orca bot list` 输出的每一行是一个可用 Bot（`bot:<名字>`，附 agent 与职责）。把它与 §0.2 的角色矩阵对照，标出「已有 / 缺位」；缺位角色不得由实现者兼任，也不得默认由协调者代劳。

## 0.2 最小角色矩阵

| 角色 | 不可兼任 | 缺失时的最小替代 |
| --- | --- | --- |
| 协调者（Chief / 调度与串行合并） | 不兼任实现者与独立验证者 | 由发起人或当前主控 Bot 承担 |
| 实现者（FullStack 工程师 / 专项 worker） | 不兼任独立验证者 | 用 `orca orchestration worker-start` 起一次性 worker，无需常驻 Bot |
| 独立验证者（Test&Verifier / PR 评审） | **不得由实现者兼任** | 必须是另一个 Bot 或另起一个只读验证 worker；这一项无降级 |
| 运维校验（可选，涉及部署时需要） | 不兼任实现者 | 并入独立验证者的检查清单 |
| 记忆回流审批（库主 / 审批人） | 提议者不自审 | 由库主本人审批；浅层任务可降级为变更提案 + 人工确认 |

最小可运行集合：**协调者 + 实现者 + 独立验证者**。三者角色分离即可开工，其余按场景补齐。

## 0.3 缺角色时怎么建

### 方式 A：向库主提议常驻 Bot（`orca bot create --offer`）

```bash
orca bot create --offer \
  --name 'Test&Verifier' \
  --purpose '独立验证交付物：只依据真实运行产物与机器闸门判通过，不实现代码' \
  --watches '分派卡完成判据、verify-<app> 证据、机器闸门输出' \
  --does '按独立验证流程复核证据并给出 PASS / ISSUES / BLOCKED' \
  --reports '验证结论与证据路径'
```

`--offer` 只在聊天里弹出卡片，**需库主点「Create bot」后才创建**，Agent 不可自行绕过确认。可用 `--template` 查看内置模板（`pr-review`、`release`、`security-check` 等），用 `--agent <id>` 指定运行 agent。创建后重跑 `orca bot list` 确认出现。

### 方式 B：不建常驻 Bot，用一次性 worker 顶上

实现者与独立验证者都可以按任务临时起，不常驻：

```bash
# 实现 worker（独立写路径）
orca orchestration worker-start --worktree new-child --repo <project> --agent <agent-id> --spec '<分派卡>'

# 独立验证 worker（只读、另一上下文、非实现者）
orca orchestration worker-start --worktree current --agent <agent-id> --spec '<验证卡：只读复核 + 证据路径 + PASS/ISSUES/BLOCKED>'
```

`<agent-id>` 用当前 Orca 已知的 agent（如 `claude`、`codex`）；不确定时先跑 `orca bot list` 看已有 Bot 用的 agent，不要凭空写。

### 方式 C：没有 Orca 的宿主

按上述最小角色矩阵在所用平台里指派三个人/三个独立会话：协调者、实现者、独立验证者；保持「写路径隔离 + 验证者与实现者分离 + 串行合并」三条不变，把 `orca` 命令换成等价操作。

## 0.4 建队验收清单

- [ ] `orca bot list` 已跑，已有角色与缺位角色有记录
- [ ] 协调者、实现者、独立验证者三者分离，独立验证者不是实现者
- [ ] 若新建了 Bot，已得到库主确认且 `orca bot list` 能看到它
- [ ] 每个并行 worker 的写路径互不重叠
- [ ] 完成判据里写明「谁判」，且判据可观测

任一不满足 → 停在 Step 0，不进入 Frame 之后的分派。
