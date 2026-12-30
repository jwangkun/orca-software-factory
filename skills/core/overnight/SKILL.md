---
name: overnight
description: "归属：Chief、运维管家。先过四道信任门槛，才允许开循环。"
---

# Overnight / 无人值守契约

> 归属：Chief、运维管家。先过四道信任门槛，才允许开循环。

## 四道信任门槛（缺一不开）

1. 自己亲手做过一次完整闭环；
2. 有工具信号（机器闸门、真用户路径证据），不靠「感觉做完了」；
3. 每阶段能自证、能叫停（done predicate + 逃生口 + `decisions.tsv`）；
4. 把反复失败变成了可执行检查（Correct 阶梯）。

## 过夜契约四件套

| 件 | 内容 |
|---|---|
| 目标 | 一句话，可拆成 backlog / Linear / Items |
| 可运行的完成条件 | 可观测 done predicate + `verify-<app>` 证据路径；时长不是完成条件 |
| 权限 | 自动 / 需库主确认 / 禁止三栏，生产部署、数据库迁移、登录支付永远 manual |
| 逃生口 | STOP ALL、断路条件、`decisions.tsv` 追加、失败不强行 rebase 覆盖 |

## 启动前检查

- [ ] 已完成至少一轮 supervised 闭环
- [ ] 每个项目仓有 `verify-<app>` + 特性地图，并已端到端自证
- [ ] 权限表已写死，不可逆动作仍需确认（`never-block-on-the-human` 不豁免不可逆动作）
- [ ] 并发 1–2，串行合并队列可用
- [ ] 决策轨迹文件已创建

> 原文：「A loop that can't verify its own work only makes unchecked work faster.」  
> `autopilot-full`：一个 PR 一个 owner，没写过这份代码的 swarm 验，操作者的门禁优先。
