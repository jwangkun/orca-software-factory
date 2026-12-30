# Orca 软件工厂 · 可复用组合包（README）

> 一句话触发：「派给多 bot 团队做并验收」或「按软件工厂协议跑这一轮」。
> 入口：`SKILL.md`。本包已在 2026-12-30 知识库 v1.0 收尾任务中完整跑过一轮六步，证据见 `examples/`。

## 包内清单

| 文件 | 用途 | 什么时候打开 |
|---|---|---|
| `SKILL.md` | 主协议：六步闭环、角色映射、权限表、6 条质量闸门、7 条常见错误 | 开工前先读 |
| `templates/dispatch-card.md` | 分派卡骨架（Frame 四件事 + 权限边界 + 验证/合并/回流） | 第 1 步 Frame |
| `templates/decisions.tsv` | 追加式决策轨迹表头（`ts/phase/decision/why/evidence/result`） | 长任务 / 无人值守任务第 3 步 |
| `templates/verify-app-index.md` | 项目仓 `verify-<app>` skill 与特性地图骨架（代码仓硬要求） | 第 3 步 Verify（代码仓） |
| `examples/首轮实跑-2026-12-30.md` | 真实一轮的六步对照 + 机器证据 + 4 个真踩的坑 | 想看「到底怎么用」 |
| `examples/decisions-首轮实跑.tsv` | 7 行真实决策轨迹样本 | 照格式写自己的轨迹 |
| `references/SKILL-protocol-v1.md` | 本轮协议原版快照 | 对照迭代、看改了什么 |
| `templates/bot-creation-prompt.md` | 新建 / 改造 Bot 时的 Prompt 装配模板 | 建 Bot 前 |
| `templates/bot-prompt-card.md` | 单 Bot 分配卡模板 | 新增角色时 |
| `docs/PROMPT-ARCHITECTURE.md` | 五层 Prompt 栈、来源与许可、隐私边界 | 想知道提示词怎么组织 |
| `docs/BOT-ALLOCATION.md` + `bots/manifest.json` | 11 个 Bot × Prompt 分配矩阵与机器清单 | 给 Bot 发提示词 |
| `docs/INTEGRATION-PLAN.md` | 资产盘点、三个断口与三阶段落地顺序 | 看整合来龙去脉 |
| `docs/UPSTREAM-REPOS.md` | 网传七步与真实开源仓库逐条核对 | 核查外部说法 |
| `prompts/INDEX.md` | 全部提示词逐项索引（60 pstack Skill + poteto 全套 + vault 方法） | 找具体提示词 |
| `references/obsidian/notes/` | Obsidian 软件工厂三篇笔记 | 看原始整理成果 |
| `scripts/install-prompts.sh` / `verify-repo.sh` / `sync-upstream.sh` | 安装 / 校验 / 刷新上游 Prompt | 落地到本机 |

## 四步上手

1. 先跑 `orca bot list`，按 `templates/bootstrap-roles.md` 确认协调者 / 实现者 / 独立验证者三者分离；缺位则 `orca bot create --offer`（需库主确认）或起一次性 worker。
2. 复制 `templates/dispatch-card.md` 填 Frame 四件事；权限边界照抄 `SKILL.md` 权限表，不自己放宽。
3. 分派 worker（独立 worktree / 独立输出路径）；代码仓按 `templates/verify-app-index.md` 建 `verify-<app>` 并端到端自证。
4. 由非实现者验真、Chief 串行合并、重复纠正走 `signal → proposal → 库主/授权代审 → canonical`；长任务同步追加 `decisions.tsv`。

## 验收（本包自称可复用的依据）

- 2026-12-30 实跑：`vault_lint` ERROR 0 / WARN 3（基线）、`check_refs` 死链 0、`kb_lint` 过时 0、`build_bootstrap.py --all` 四角色全在预算内。
- 真实闭环：缺口 signal → PROP-2026-12-30-01 → REV-PROP-2026-12-30-01（owner 授权代审）→ 3 条新 fact + 3 条旧卡 superseded + `_索引.md` + `_变更日志.md` + bootstrap 重建。
- 完整决策轨迹：`examples/decisions-首轮实跑.tsv`（7 行）。

## 安装 Prompt 基础设施

```bash
./scripts/install-prompts.sh --check    # 预演
./scripts/install-prompts.sh            # 按 bots/manifest.json 安装到 ~/.orca/bots/<bot>/prompts/
./scripts/verify-repo.sh                # 路径、独立验证规则、60 Skill 数量、密钥扫描
```

## 边界

- 不新增调度层、不擅自新建 Bot、不承诺未验证战绩；合并到主分支、改规则/画像/canonical、对外发布仍需库主确认。
- vendored 上游 Prompt 按各自原许可（`pstack` MIT、`poteto/*` MIT、`verification-skill-example` 无 license 仅作示例）；obsidian 部分不含个人画像与上下文。
- 产物报告统一落 `05_运转/自动化/reports/software-factory-YYYY-MM-DD/`；本包只放模板与样本，不堆运行报告。
