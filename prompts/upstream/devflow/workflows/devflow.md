# Claude Code DevFlow

## 规则包边界

工作流启动时读取：

- `.claude/assets/devflow.defaults.yaml`
- `.claude/assets/workflow-state-template.json`
- `.claude/runtime/start-workflow.md`
- `.claude/runtime/workflow-state-spec.md`
- `.claude/agents/devflow-*.md`
- `.claude/rules/*.md`
- `.claude/checklists/*.md`
- `.claude/commands/*.md`
- `.claude/skills/brainstorming/SKILL.md`
- `.claude/skills/knowledge-distillation/SKILL.md`
- `.claude/skills/agent-observability/SKILL.md`

运行期产物只写入 `artifacts/{task_slug}/`，不把 `.claude/` 当作业务代码的运行期依赖。

medium/large 需求必须先由主 Claude Code 线程执行 TASK-01：读取并使用
`superpowers:brainstorming` 做需求分析与澄清，产物写入
`artifacts/{task_slug}/01-requirement/requirement-report.md`，再进入 TASK-02。
small 路径进入 SOLO，不执行 TASK-01。

## Claude Code 运行方式

- 主流程入口为 `/start-devflow`、`/resume-devflow`、`/status-devflow`、`/abort-devflow`。
- 主 Claude Code 线程负责 orchestration。
- TASK-02 及之后必须使用 Claude Code `Agent` 派发角色 agent。
- 不使用 `team_create`、`send_message`、`team_delete`。
- `workflow-state.json` 是阶段交接、恢复和审计的唯一状态。
- 自动裁决器位于主线程第 5～6 步之间，三扇门判定写入 `decisions[]` 的 `gate_decision`。

## 恢复检查

新线程无法识别技能或命令时，检查：

1. `.claude/agents/devflow-*.md` 七个角色文件是否存在；
2. `.claude/rules/*.md` 与 `.claude/commands/*.md` 是否完整；
3. `.claude/skills/brainstorming/SKILL.md`、`.claude/skills/knowledge-distillation/SKILL.md` 是否存在且可读；
4. 宿主是否发现 `superpowers:brainstorming`；未注入时使用兜底路径，并注入项目覆盖约束；
5. `/status-devflow` 是否能读取 `workflow-state.json` 并输出当前阶段与下一目标。
