---
type: signal
id: SIG-2026-12-30-observation-pstack-24-原则与-60-技能未与-Orca-体系整合
kind: gap
severity: high
status: resolved
target: skills
summary: "pstack 24 条原则与 60 个 skill 已在本机缓存，但与 Orca 11 bot、9 条自动化、记忆工厂之间还没有统一协议与验证闭环"
emitted_by: Chief
emitted_at: 2026-12-30
entities: [pstack, orca, 软件工厂, 记忆工厂]
evidence:
  - 03_知识/人工智能/软件工厂/poteto软件工厂可复现手册.md
  - 03_知识/人工智能/软件工厂/软件工厂专区.md
  - 02_方法/README.md
  - 00_底座/记忆工厂/_SOP.md
  - 00_底座/记忆工厂/_索引.md
resolves: PROP-2026-12-30-01
---

## 看到了什么

本机已装 `pstack@cursor-plugins` 0.15.51（`~/.claude/plugins/cache/cursor-plugins/pstack/0.15.51`），含 24 条 `principle-*` 与 36 个Executable skill；知识库已落 `03_知识/人工智能/软件工厂/` 3 篇可复现文档。但对照现有体系有三处真空：

1. `02_方法/README.md` 的 5 个 Skill 全部面向知识库内容与体检（收件箱分诊、阅读、选题、封面、体检），没有「任务分派 → 实现 → 独立验证 → 串行合并 → 记忆回流」的协议；`00_底座/记忆工厂/_索引.md` 的 5 条 `SKL` 也没有任何 pstack 原则的对应条目。
2. 9 条 Orca 自动化各自维护自己的队列与验收口径：`tender-master Linear 无人值守开发` 有 8 步队列/验证/合并，`TAPD 无人值守开发 · 传家宝` 与 `VibeSkill Linear 无人值守开发` 均处于停用；bot SOUL 与 automation prompt 之间没有统一的「完成判据」和「权限边界」。
3. 反复出现的纠正停留在对话与 SOUL 文本层，没有变成 lint、脚本闸门或检查表。典型如「AI 变现交给运营 bot，Chief 不持有执行」这类职责纠正，若只写在一次对话里，下一个任务会重犯。

## 为什么值得管

- 无人值守与多 worker 并行时，缺少独立验证和串行合并协议，等于「把 unchecked work 做得更快」；绿 CI 或「能编译、单测过了」会被当成完成，真实用户路径没人走。
- 重复纠正不固化为结构，每个新任务都重新交一次「每次都不一样」的税，与 `02_方法/README.md` 的立层初衷相悖。
- 不把 pstack 的强项按其适用边界筛一遍，容易整包照搬：pstack 的 `setup-pstack` 模型预算选择、noodle 调度层、夜班 prompt 依赖 Cursor 环境或未证实战绩，直接搬进 Orca 是增层不是增效。

## 建议（可选）

1. 在 `02_方法/Skill/orca-software-factory/SKILL.md` 落一份 Orca 原生协议：Chief 做调度与串行合并，现有 11 bot 按职责认领，Test&Verifier 独立于实现者做真实验证，结果经 signal → proposal → canonical 回流入记忆工厂。
2. 从 24 原则中只吸收 6 条与现有痛点直接对应的原则（`prove-it-works`、`encode-lessons-in-structure`、`never-block-on-the-human` 及不可逆动作例外、`separate-before-serializing-shared-state`、`make-operations-idempotent`、`outcome-oriented-execution`），其余留在知识笔记里备查，不进 canonical。
3. 三个待库主拍板项另走 proposal / 决策：是否把「验证 skill + 特性地图」作为项目仓硬要求、是否将重复纠正纳入 `/correct` 式阶梯、是否启用无人值守合并权限；本 signal 不代裁决。

## 出处

- `03_知识/人工智能/软件工厂/poteto软件工厂可复现手册.md`（含 60 skill / 22 playbook 清单与本机对照）
- `~/.claude/plugins/cache/cursor-plugins/pstack/0.15.51/`（pstack 0.15.51 实际源码，可读不可改）
