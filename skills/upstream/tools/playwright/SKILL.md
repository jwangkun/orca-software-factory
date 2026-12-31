---
name: playwright-verify-driver
description: "驱动真实浏览器执行用户路径并留下截图、录屏、响应体与日志证据；用于 Orca 的 verify-<app> 独立验证环节，禁止用编译通过或 mock 结果替代。依赖本机 Playwright CLI 与 Chromium。"
license: MIT
---

# Playwright · 真实用户路径驱动与取证

- 上游：`microsoft/playwright`（Apache-2.0）；本机 CLI 1.66.1，Python 包与 Chromium 已就绪。
- 归属：**Test&Verifier**（按需，独立验证权）、PR 评审（按需复核）。
- 配合协议：`skills/core/verify-gate/SKILL.md`、项目仓 `skills/create-verification-skill` 生成的 `verify-<app>` + `features/<name>.md`。

## 何时用

当分派卡要求「无证不合」、需要证明用户在真实应用里能完成某条路径，或需要录屏供人直观判断功能是否正常时。

## 标准闭环（六节对齐 `verify-<app>`）

1. **Launch**：按项目 `verify-<app>` 启动真实应用（不是 mock），确认端口与依赖就绪。
2. **Doctor**：检查依赖、种子数据、登录态等前置条件；不满足则报 `BLOCKED`，**不许弱化判据**。
3. **Drive**：用稳定句柄（ARIA label / `data-*` / 路由 / 测试 ID）驱动 `features/<name>.md` 描述的用户路径，断言**可观测终态**；禁止依赖坐标或 tab 顺序。
4. **Evidence**：把截图、录屏、响应体、控制台错误清单、复跑命令写入 `artifacts/verify-<date>/`，由 `adapters/lib/evidence.sh` 生成 sha256 manifest。
5. **Cleanup**：停服务、清临时进程与数据，复核证据文件仍在。
6. **Report**：回报 `PASS | ISSUES | BLOCKED` + 证据路径 + 复跑命令；由非实现者判通过。

## 常用命令

```bash
playwright --version
playwright screenshot <url> artifacts/verify-<date>/<name>.png
playwright test --project=chromium        # 带 video / trace 配置的测试
playwright show-trace <trace>             # 失败时回放定位
```

录屏证据留在 `artifacts/verify-<date>/`；`adapters/notify/notify.sh` 会拦截通道不支持的视频载荷（如豆包仅纯文本），通知只发文本摘要与路径/链接，不做静默降级。

## 禁止

- 只打开首页截图就宣称验证通过；
- 用 mock 后端替换真实服务后宣称「用户路径已验证」；
- 放宽断言或跳过失败用例来换 `PASS`；
- 由写这段代码的人判通过。
