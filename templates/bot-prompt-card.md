# Bot Prompt 分配卡（单 Bot 模板）

> 新增角色时先复制本文件到 `bots/<bot-id>.md`，同步在 `bots/manifest.json` 增加条目。

```markdown
# <Bot 名称> (`<bot-id>`)

- 角色层：<协调者 | 实现者 | 独立验证者 | 其他>
- 不可兼任：<...>
- Orca 命令：`orca bot list` 显示名称 / agent
- 入口信号：<读什么>
- 产出与证据：<写什么，落哪里>

## 必装 Prompt（core + 角色包）
| Prompt ID | 路径 | 何时用 |
| --- | --- | --- |
| | | |

## 按需 Prompt（on_demand）
| Prompt ID | 路径 | 触发条件 |
| --- | --- | --- |
| | | |

## 权限边界
| 自动 | 需库主确认 | 禁止 |
| --- | --- | --- |
| | | |

## 回报格式
`PASS` / `ISSUES` / `BLOCKED` + 证据路径 + 复跑命令
```

## 校验

- 所有 `path` 必须相对仓库根且真实存在（`scripts/verify-repo.sh` 自动检查）。
- 若角色为独立验证者，必须包含 `create-verification-skill`、`maintain-verification-skill`、`core/verify-gate`。
- 若角色为实现者，不得包含上述独立验证判据 Prompt。
