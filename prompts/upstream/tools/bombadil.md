# Bombadil 在 Orca 软件工厂中的用法

- 上游：`antithesishq/bombadil` v0.9.0（darwin-arm64 二进制，本机位于 `~/.local/bin/bombadil`）。
- **定位纠偏**：Bombadil 是属性测试（property-based testing）工具，不是网传文所说的「破坏性测试」。
- 归属 Prompt 包：Test&Verifier（主）、FullStack 工程师（修复）。

## 怎么用

在实现者提交后，由独立验证者对关键不变量跑属性测试（如序列化往返、状态机转换、边界输入、幂等性），与 Playwright 的用户路径证据互补：

- Playwright 证明「用户能完成这条路径」；
- Bombadil 证明「在大量生成输入下不变量不破」。

## 边界

- 属性测试失败 ≠ 允许实现者自行改判据；复现输入必须落证据目录。
- 与 `principle-test-behavior-not-implementation` 一致：断言行为不变量，不断言内部实现细节。
