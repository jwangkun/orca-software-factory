# TAPD CLI 参考

## 基本信息

- 仓库：`tapd-ai-cli`（GitHub 开源项目，按团队镜像或官方 Release 安装）
- 版本标识：v1.0.0
- 本机版本：tapd version 1.0.0
- 本机路径：/home/ai/.local/bin/tapd
- 定位：面向 AI Agent 的 TAPD 命令行工具，本自动化系统的所有 TAPD 交互均通过它完成。

## 安装

从 GitHub Release 下载 v1.0.0 对应架构的 Linux 压缩包，解压安装 tapd 到 ~/.local/bin，并将该目录加入 PATH。也可参照 setup-server.sh 的步骤 2。

## 命令组总览

- story：需求管理，支持 count / create / list / show / todo / update / batch-update / copy / link 等
- bug：缺陷管理，支持 count / create / list / show / todo / update / batch-update 等
- task：任务管理，支持增删改查与 todo
- comment：评论，支持 add / count / list / update
- auth：登录认证（auth login）
- workspace：工作空间，支持 info / list / switch
- workflow：工作流，支持 last-steps / status-map / transitions
- iteration：迭代管理
- release：发布管理
- wiki：Wiki 文档
- tcase：测试用例
- timesheet：工时
- relation：关联关系
- attachment：附件
- custom-field / story-field：字段管理
- category：分类
- commit-msg get：提交信息
- image get：图片
- qiwei send：企业微信消息
- skill init：技能初始化
- url：生成 TAPD 链接

## 本系统中的典型用法

- 拉取待办：tapd bug todo、tapd story todo
- 查看详情：tapd bug show、tapd story show
- 认领与回写评论：tapd comment add
- 修复回写：tapd bug update --status=resolved --resolution=fixed
- 需求回写：tapd story update --status=resolved
- 校验工作空间：tapd workspace info
