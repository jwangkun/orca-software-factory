# verify-<app> · 项目仓验证 skill 骨架（代码仓硬要求）

> 落点：Claude Code `.claude/skills/verify-<app>/SKILL.md`；Cursor `.cursor/skills/verify-<app>/SKILL.md`。
> 六节全部由仓库实况写出，不留占位符；写完必须端到端自证一次，未执行过的是草稿。

## Launch
<从空数据目录启动到可用状态的精确命令 + ready 判据（日志行/提示，不是「进程活着」）+ teardown>

## Doctor
<一条只读检查：进程、版本/构建、端口归属、鉴权是否有效>

## Drive
<真实用户路径的稳定句柄：ARIA label / data 属性 / 路由 / 命令提示串；不用坐标和 tab 顺序>

## Evidence
<抓什么：响应体、截图、日志、落库行、退出码；保存位置；副作用一并验证；dry-run 要观察它实际跳过了什么>

## Cleanup
<只杀自己启动的实例，不按进程名；清理临时状态但保留证据>

## Helpers
<随 skill 提供的可执行脚本及调用命令>

## 特性地图
`features/README.md` + 每个用户可见特性 1 文件（起步 3–5 个），每篇四节：
- `Sub-features`
- `How to get to it (user POV)`
- `Driving it with <harness>`
- `Gotchas`

判据：种子数据不满足前置条件 → 报告失败原因，**不许弱化 journey 让它通过**；代码变更后按 `maintain-verification-skill` 同步地图。
