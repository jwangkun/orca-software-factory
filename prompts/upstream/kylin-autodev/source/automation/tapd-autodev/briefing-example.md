# 子代理简报：TAPD Bug #1167742289001008607（专家中心复制安装指令提示）

## 你的角色
你是一个**只负责实现代码**的子代理。禁止 commit、禁止 push、禁止改动 TAPD、禁止改 queue.json。完成后只汇报。

## 仓库与分支
- 仓库根：`/home/ai/kylin`
- 当前已切到分支：`feature/1167742289001008607-expert-copy-hint`
- 目标文件：`kylin-agent-client-ui/src/views/ExpertsView.vue`（以及必要时 `src/lib/clipboard.ts`）

## TAPD 条目（原文）
- id：1167742289001008607
- type：bug
- title：麒麟AI助手-专家中心 1、专家列表复制安装指令，提示内容要悬浮在页面的中上部分，不是在专家标题上方展示 2、专家详情页面复制安装指令的提示与专家列表复制安装指令的提示不应是同一个，但是展示效果都是悬浮在页面上
- reporter：测试人员 测试人员A
- 描述仅有 2 张截图（当前 agent 无视觉能力，按标题文字执行即可，不要要求补充）。

## 背景（现状代码）
当前 `ExpertsView.vue` 中：
- `copyHint` 是一个共享 ref，`flashCopyHint()` 统一设置。
- 提示渲染在 `div.relative.flex-1.overflow-y-auto` 内，使用 `sticky top-0 z-20 h-0`，所以它出现在内容流顶部（专家标题上方），不悬浮。
- 专家列表卡片的「复制安装指令」按钮和专家详情 Dialog 里的「复制安装指令」按钮都调用同一个 `copyExpertInstall()`，共用同一个 `copyHint`；Dialog 遮罩 z-50，导致详情弹窗内复制时提示被遮住/显示在列表上。

## 验收标准（必须逐条满足）
1. 专家列表点击「复制安装指令」：提示**悬浮在视口页面的中上部分**（fixed 定位，水平居中、垂直位于页面上方约 15%–20%，即明显高于内容顶部、不再紧贴/盖在「专家」标题上方），且不占布局、不随滚动改变相对位置。
2. 专家详情 Dialog 内点击「复制安装指令」：提示是**独立于列表提示的另一个实例**（各自独立的 ref/状态、独立的渲染元素），在弹窗之上可见（z-index 高于 Dialog 的 z-50，例如 z-[100]），同样悬浮在页面中上部。
3. 两个提示互不干扰：列表复制只触发列表提示，详情复制只触发详情提示；文案可不同（建议列表「安装指令已复制」、详情「专家安装指令已复制」），但都必须是悬浮效果。
4. 复制失败时给出「复制失败，请手动复制」的悬浮提示。
5. 不破坏既有专家详情弹窗、技能/连接器 tab、搜索等功能。

## 实现建议（可自行优化，但须满足验收）
- 把提示容器从 sticky 改为 `fixed`：例如 `fixed left-1/2 top-[17%] -translate-x-1/2 z-[100] pointer-events-none`。
- 新增独立的 `listCopyHint` 与 `detailCopyHint`（或 `detailCopyHint` 由详情专用函数设置），分别绑定各自的浮层元素。
- `copyExpertInstall` 拆分/增加参数以区分上下文，或新增 `copyExpertInstallFromList` / `copyExpertInstallFromDetail`。
- 保证两个浮层层级正确：详情提示 z-index 高于 DialogContent 的 z-50。

## 构建/类型检查命令
```bash
cd /home/ai/kylin/kylin-agent-client-ui
npm install   # 如 node_modules 已存在可跳过
npx vue-tsc --noEmit
npm run build
```
构建必须通过。

## 交付与汇报格式
不要 commit。完成后汇报：
1. 修改文件清单
2. 关键 diff 摘要（每个验收点对应改动）
3. `npx vue-tsc --noEmit` 与 `npm run build` 的结果（exit code + 结尾日志）
4. 任何未决问题
