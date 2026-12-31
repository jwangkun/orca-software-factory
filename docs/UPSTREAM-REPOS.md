# 上游仓库与网传七步的真实对应

> 2026-12-30 用 GitHub API 逐条核对。网传文把四个独立仓库讲成了一个「团队」，本表把它们拆开，并给出 Orca 重构后的落点。

## 原始七步 → 真实开源物 → Orca 落点

| 网传步骤 | 真实对应 | 核查 | Orca 重构后 |
|---|---|---|---|
| 01 找瓶颈 | 方法论，无仓库 | 属实（属经验总结） | `docs/ARCHITECTURE.md` §1 三类失败 |
| 02 一个主管 + 多 Bot | `poteto/noodle` v0.1.5（Go，MIT），调度 skill `schedule` / `execute`，`mode = supervised` | 仓库属实；「主管叫 Matcha」查无此仓库；真实角色叫 scheduler agent，"never touches code" | Chief + `orca orchestration worker-start/send`；noodle 仅作机制参考，放 `skills/upstream/noodle/` |
| 03 技能包 pstack | `cursor/plugins` 的 `pstack` v0.15.51，MIT，60 Skill = 24 原则 + 36 技能，`/poteto-mode` 22 套 playbook | 属实；`/setup-pstack`、`/poteto-mode`、`/make-bot-ui` 存在；`poteto/how` 存在 | 全量 vendored 到 `skills/pstack/`，按 `docs/BOT-ALLOCATION.md` 分配给开源版 9 个 Bot |
| 04 验证「无证不合」 | `/create-verification-skill` 生成 `verify-<app>`（Launch/Doctor/Drive/Evidence/Cleanup + 功能地图）+  +  | 工具属实；`poteto/verific` 404，最接近的是 `poteto/verification-skill-example`（虚构示例、无 driver、无 license）； 是属性测试而非「破坏性测试」 | `templates/verify-app-index.md` + `skills/upstream/verification-skill-example/` + Test&Verifier 独占验证 Skill；「Green CI alone never authorizes a merge.」 |
| 05 错误变永久规则 | `poteto/brainmaxxing`（Obsidian 兼容 `brain/`，reflect/ruminate/meditate）+ pstack `/correct`、`principle-encode-lessons-in-structure` | 仓库属实；183 个定时器、lint 7→167、注释 65,824→1,227 等数字未见公开原文 | Obsidian 记忆工厂 `signal → proposal → review → canonical` + `SKILL.md` Step 6 Correct 阶梯；brainmaxxing 作方法对照放 `skills/upstream/brainmaxxing/` |
| 06 夜班模式 | pstack `docs/guide/07-overnight.md`；夜班指令与 README 逐字一致 | 指令属实；三条安全边界（登录支付人批 / 一 bug 一 PR / 无录屏不合并）只见于网传文 | `skills/core/overnight/` + 权限表；夜班四道信任门槛 + 逃生口 |
| 07 战绩数字 | 809→10,926 PR、15→227 人、3,127 PR/月、回滚率 1/200 | **全部未见公开原文**，原帖 x.com 返回 402 且链接截断 | 不采用外部未验证战绩作结论；本机证据见 `examples/` 与 `docs/PACKAGE-MANIFEST.md` |

## 仓库清单（全部已装入本仓库或给出安装路径）

| 仓库 | 许可 / 版本 | 本仓库位置 |
|---|---|---|
| `cursor/plugins`（pstack 部分） | MIT，0.15.51 | `skills/pstack/`（60 skills + 2 agents + 10 篇 guide） |
| `poteto/noodle` | MIT，v0.1.5 | `skills/upstream/noodle/`（schedule/execute/noodle Skill + 4 adapters + 配置样例） |
| `poteto/brainmaxxing` | MIT | `skills/upstream/brainmaxxing/`（6 skills + 2 hooks + 起始 brain/） |
| `poteto/how` | MIT | `skills/upstream/how/` |
| `poteto/verification-skill-example` | 无 license（虚构示例） | `skills/upstream/verification-skill-example/` |

## 可逐字引用的上游边界

- `poteto-mode`：「Always pause for irreversible writes…」
- `never-block-on-the-human`：「Irreversible actions … still require confirmation.」
- `create-verification-skill`：「Green CI alone never authorizes a merge.」「'It compiles' is not evidence.」
- 独立验证：「the agent that judges a change is never the one that wrote it」
- 夜班：「A loop that can't verify its own work only makes unchecked work faster.」

逐条 24 项核查见 [`references/obsidian/notes/poteto软件工厂网传说法核查表.md`](../references/obsidian/notes/poteto软件工厂网传说法核查表.md)，完整复现手册见同目录 `poteto软件工厂可复现手册.md`。

| `DietrichGebert/ponytail`（MIT） | 最懒资深开发技能集：最少代码完成任务（lite/full/ultra）、task-to-pr（最多 10 轮 fresh review）、review/audit/debt/gain/help | `skills/upstream/ponytail/`（7 Skill） |

| `microsoft/playwright`（Apache-2.0） | 真实浏览器驱动、截图/录屏、trace 回放 | `skills/upstream/tools/playwright/`，Test&Verifier / PR 评审按需 |
| `antithesishq/bombadil`（MIT） | Web/终端 UI 属性测试（非破坏性测试），fuzz / shrink / trace | `skills/upstream/tools/bombadil/`，Test&Verifier 按需 |
