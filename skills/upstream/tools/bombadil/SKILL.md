---
name: bombadil-property-testing
description: "对 Web UI / 终端 UI 做属性测试（property-based testing），用大量生成输入验证不变量；与 Playwright 的用户路径取证互补。不是「破坏性测试」。归属 Test&Verifier 按需。"
license: MIT
---

# Bombadil · UI 属性测试

- 上游：`antithesishq/bombadil` v0.9.0（本机 `~/.local/bin/bombadil`）。
- **定位纠偏**：Bombadil 是属性测试工具，通过生成大量交互序列检查不变量，不是网传所说的「破坏性找茬测试」。
- 归属：**Test&Verifier**（按需，独立验证权）。
- 配合协议：`skills/core/verify-gate/SKILL.md`、`skills/pstack/skills/principle-test-behavior-not-implementation`。

## 与 Playwright 的分工

| 工具 | 证明什么 | 典型输出 |
|---|---|---|
| `playwright-verify-driver` | 用户能完成某条具体路径 | 截图、录屏、响应体、复跑命令 |
| `bombadil-property-testing` | 在大量生成输入下关键不变量不破 | 失败轨迹、可复现输入、shrink 后最小反例 |

两者都要求真实应用与可观测终态；缺任一项都不能把「编译过 / 单测绿」当证据。

## 常用命令

```bash
bombadil --version
bombadil skill show                 # 读取当前版本的 agent guide
bombadil browser fuzz               # 浏览器托管的多轮属性测试（优先于 test）
bombadil browser test               # 单次属性测试
bombadil browser test-external      # 连接外部浏览器 / Electron（--remote-debugging-port）
bombadil trace <trace-file>         # 查看失败轨迹状态
bombadil browser shrink <trace-file> # 实验性：缩小反例
```

## 验收纪律

- 断言**行为不变量**（如「提交后列表条数只增不减」「状态机不进入非法态」「序列化往返一致」），不断言内部实现细节。
- 失败的最小复现输入与轨迹落 `artifacts/verify-<date>/`，写进 `PASS | ISSUES | BLOCKED` 回报；实现者不得自行改判据放行。
- 证据文件同样纳入 `adapters/lib/evidence.sh` 的 sha256 manifest。
