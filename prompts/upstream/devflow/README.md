# DevFlow for Claude Code

本目录是 DevFlow 多智能体开发规则包，包含 7 个角色定义、12 个斜杠命令、9 条规则、3 个配置 / 模板、2 个检查清单、2 个运行规程与 5 套技能。

目录分工：

- `agents/`：`devflow-*` 角色定义；
- `rules/`：全局约束、角色规则与代码规范；
- `commands/`：主流程、单阶段与 Git 辅助命令；
- `runtime/`：启动协议、状态字段与恢复规范；
- `assets/`：默认配置、状态模板与 sub-developer 提示词；
- `skills/`：brainstorming、tech-design、knowledge-distillation、agent-observability、writing-plans。

## 常用命令

- 启动：`/start-devflow <需求>`
- 恢复：`/resume-devflow <task_slug>`
- 状态：`/status-devflow <task_slug>`
- 终止：`/abort-devflow <task_slug>`

单阶段命令见 `commands/`，状态和产物协议见 `runtime/`。
