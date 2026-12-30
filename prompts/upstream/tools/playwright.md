# Playwright 在 Orca 软件工厂中的用法

- 上游：`microsoft/playwright`（Apache-2.0），本机 CLI 1.66.1，Python 包与 Chromium 浏览器已就绪。
- 归属 Prompt 包：Test&Verifier、FullStack 工程师（执行）/ Test&Verifier（判通过）。
- 铁律：**真用户路径取证**，不靠坐标和 tab 顺序；用稳定句柄（ARIA label / `data-*` / 路由 / 命令提示串）。证据（截图、录屏、响应体、日志）落 `<项目>/artifacts/verify-<date>/`，清理后证据仍在。

## 标准闭环

1. `Launch`：按 `verify-<app>` 启动真实应用，不等「编译通过」。
2. `Doctor`：检查依赖、端口、种子数据是否满足前置条件；不满足则报告原因，**不许弱化判据**。
3. `Drive`：用 Playwright 走 `features/<name>.md` 里的用户路径，断言可观测终态。
4. `Evidence`：保存截图/视频/响应体/控制台错误清单，写清复跑命令。
5. `Cleanup`：停服务、清临时进程与数据；复核证据文件还在。

## 分派卡里怎么写

```markdown
- 完成判据：Playwright 按 `features/<name>.md` 驱动真实页面，产出 `artifacts/verify-<date>/<name>.png` 与复跑命令；
  由 Test&Verifier（非实现者）重跑确认，Pass 才可进入串行合并队列。
```

禁止：用 Playwright 只打开首页截图就宣称验证通过；用 mock 替换后端后宣称「用户路径已验证」。
