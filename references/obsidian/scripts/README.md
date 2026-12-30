---
title: "自动化脚本说明：体检、建索引、云端运行"
domain: 运转
status: 生效
source: internal
created: 2026-10-21
updated: 2026-12-25
tags:
  - 运转
  - 自动化
---

# 自动化脚本说明

这个目录放知识库的「运转层」脚本：体检、建索引，以及迁移阶段的一次性工具。全部只用 Python 标准库。

## 环境与依赖

| 项 | 要求 |
| --- | --- |
| Python | 3.9+；本机实测 3.14.4（`python3 --version`） |
| 第三方包 | 无。`argparse / pathlib / re / difflib / datetime` 都是标准库 |
| 系统 | macOS 或 Linux 都能跑，不依赖 Obsidian 正在运行 |
| 编码 | 源文件与笔记都按 UTF-8 处理，读文件时 `errors="ignore"`，坏字节不会中断扫描 |
| 网络 | 不需要 |
| 写权限 | 只写 `05_运转/自动化/reports/`（体检报告）和索引输出路径；不改任何笔记 |

## 怎么跑

在 vault 根目录（`ObsidinaNote/ObsidinaNote`）执行：

```bash
# 知识库体检：每类明细 20 条，报告写 reports/lint-YYYYMMDD.md
python3 05_运转/自动化/scripts/kb_lint.py --limit 20

# 只看总览，不列明细
python3 05_运转/自动化/scripts/kb_lint.py --limit 0

# 报告写到别处（调试用，不污染 reports/）
python3 05_运转/自动化/scripts/kb_lint.py --limit 5 --report /tmp/lint.md

# 重建索引：默认写 06_出口/索引/知识索引.md
python3 05_运转/自动化/scripts/kb_index.py

# 先试跑，不碰 06_出口
python3 05_运转/自动化/scripts/kb_index.py --out /tmp/kbindex.md

# 只索引一个/几个域
python3 05_运转/自动化/scripts/kb_index.py --domain 人工智能,数据库 --out /tmp/kbindex.md
```

退出码：`0` = 正常（有问题也返回 0，问题数量看报告）；`1` = 目录不存在或没有可索引笔记。脚本不会因为「发现问题多」而失败，适合挂定时任务。

## kb_lint.py 检查什么

| # | 检查项 | 判定规则 | 局限 |
| --- | --- | --- | --- |
| ① | 死链 | `[[X]]` 的 X 在 `00_底座/01_输入/02_方法/03_知识/04_输出/99_归档` 里找不到同名文件或同名附件 | 只认 Obsidian 双括号，不查普通 Markdown 相对链接 |
| ② | 孤页 | `03_知识` 里的叶子笔记，在正文层没有任何指向它的 `[[...]]` | 自动索引（`06_出口`）不算反链，否则所有页都不孤 |
| ③ | 无来源 | 抓取类笔记的 `source` 为空，或既无 `source` 又无正文链接 | 「抓取类」靠站点水印/链接判断，非抓取笔记不参与 |
| ④ | 疑似重复 | 标题归一化后相似度 > 0.85（`difflib`），跳过 4 字以下标题 | 只看标题，不看正文；相似不一定是重复，需人工抽查 |
| ⑤ | 过时 | frontmatter `updated` 超过 365 天且 `status` 不是 `archived` | 没有 `updated` 的笔记无法判定，报告会单列字段覆盖率 |

### 双括号残留规则（为什么死链数比原始 `[[` 少）

网页剪藏转来的笔记里有大量字面双括号，例如 `[[The]] IP address...`、`[[TEMP_TPRODUCT]]`、`[[ldap_url]]`。它们在 Obsidian 里也会显示为未解析链接，但属于配置输出/终端回显/导出高亮，不是手写链接。全部报出来会淹没真正要修的死链，所以死链检查会忽略下面几类，并在报告的「补充观察」里给出忽略数量，规则可复核：

1. 紧跟在 `[[...]]` 后面是 `](` 的（双括号在 Markdown 链接文字里）。
2. 目标既无中文、无空格、也无附件扩展名的纯 token（配置项、SQL 表名、终端回显）。
3. 所在行含 `=`、`￼`、`]#`、`[root@` 的（配置行/终端回显）。
4. 中文目标里带 `，。；、：！？` 的（整句高亮残留）。
5. 以「数字+个」结尾的（如 `[[渗透测试55个]]`，导出工具的计数标注）。
6. 模板里的占位目标（`旧笔记`、`短名`、`链接`、`标题`、`文件名`、`笔记` 等，见脚本 `PLACEHOLDER_TARGETS`）。

反链统计仍用全部双括号（包括残留），因为它们确实出现在正文里；只有死链列表做了去噪。

### 扫描范围

- 参与：`00_底座`、`01_输入`、`02_方法`、`03_知识`、`04_输出`
- 排除：`99_归档`（只读证据链）、`.obsidian`、`.smtcmp_*`、`.story-maps`、`__pycache__`、`05_运转`（模板里的占位符不算死链）、`02_方法/模板`（同上）
- 死链目标额外允许命中 `99_归档`，笔记被移入归档后旧链接不算断
- 扫描时文件可能正被别的进程搬动：读不到的文件直接跳过，不报错、不中断

## kb_index.py 生成什么

结构固定为「域 → 主题（子目录）→ 文件链接」：

```text
03_知识/人工智能/foo.md          → 域：人工智能，主题：未分主题
03_知识/学习/课程笔记/数学/bar.md → 域：学习，主题：课程笔记 / 数学
```

- 标题优先级：frontmatter `title` → 正文第一个 `# ` → 文件名
- 链接：文件名唯一时用 `[[文件名]]`；全库重名时退化为 `[[03_知识/域/主题/文件名|标题]]`
- 标题或文件名含 `[ ] |` 时改用 Markdown 链接（`[标题](<03_知识/路径.md>)`），否则 Obsidian 会把双括号截断
- 输出顶部有域总览表，正文按篇数排序；`06_出口/索引/知识索引.md` 手改会被下次重建覆盖

## 对 vault 的假设

脚本按下面这套约定写；换库或改结构时先改脚本顶部的常量：

1. 脚本位置固定：`05_运转/自动化/scripts/*.py`，vault 根 = `Path(__file__).resolve().parents[3]`。整体挪动目录不用改代码，挪到别处要改 `VAULT`。
2. 六层结构固定：`00_底座 01_输入 02_方法 03_知识 04_输出 05_运转 06_出口 99_归档`。
3. `03_知识` 下第一层目录 = 域，第二层及以下 = 主题。域下直接放文件也支持，显示为「未分主题」。
4. 链接以 Obsidian `[[短名]]` 为主，按文件名（basename）解析；同名文件视为同一目标，重名索引会退化用路径链接。
5. frontmatter 是简单 `key: value`，四个空格缩进的嵌套字段不解析；列表字段（`tags:`）会被忽略，不影响体检。
6. `99_归档` 只读：脚本只读取它的文件名用于死链解析，从不写入。
7. 报告按日期命名：`reports/lint-YYYYMMDD.md`，同一天重跑覆盖，不保留历史版本；要对比请自行另存或看周复盘。
8. 并发安全：扫描期间文件被移动/删除只跳过，不抛异常；但统计数字是「扫描瞬间」的快照。

## 同目录其他脚本

| 脚本 | 用途 | 现状 |
| --- | --- | --- |
| `kb_migrate.py` | 迁移：去重、旧目录归位、收件箱分流、垃圾文件名还原 | 迁移阶段脚本；默认干跑，`--apply` 才执行 |
| `kb_reclassify.py` | 二次归类：修正第一轮自动分流的误判 | 迁移阶段脚本；默认干跑 |
| `kb_frontmatter.py` | 给缺 frontmatter 的笔记补七字段 | 迁移阶段脚本；默认干跑 |
| `kb_lint.py` | 体检（本文件上文） | 已可用 |
| `kb_index.py` | 建索引（本文件上文） | 已可用 |

迁移脚本由迁移流程维护，改之前先看各自文件头的说明；它们会写 `03_知识/`，不要和定时任务混在一起跑。

## 在云端（云电脑 / 定时任务）怎么跑

### Linux 云电脑（cron）

```bash
# 1. 确认 python3 与挂载路径
which python3                      # 例如 /usr/bin/python3
ls /mnt/kb/ObsidinaNote            # 云盘挂载点，按实际改

# 2. 加 crontab（crontab -e）
# 每天 08:00 体检 + 每个周日 21:30 体检并重建索引
0 8 * * * test -d /mnt/kb/ObsidinaNote || exit 1; cd /mnt/kb/ObsidinaNote && /usr/bin/python3 05_运转/自动化/scripts/kb_lint.py --limit 20 >> /var/log/kb/daily.log 2>&1
30 21 * * 0 cd /mnt/kb/ObsidinaNote && /usr/bin/python3 05_运转/自动化/scripts/kb_lint.py --limit 200 >> /var/log/kb/weekly.log 2>&1 && /usr/bin/python3 05_运转/自动化/scripts/kb_index.py >> /var/log/kb/weekly.log 2>&1
```

要点：

- **必须 `cd` 到 vault 根**再跑。脚本虽然按自身位置推算根目录，但索引里的相对链接和报告路径都以 vault 为基准，`cd` 能避免歧义。
- 云电脑默认时区可能是 UTC，先 `timedatectl set-timezone Asia/Shanghai`，否则 8:00 会变成 16:00。
- `cron` 的 PATH 很短，用 `which python3` 的绝对路径，不要写裸 `python3`。
- 云盘挂载掉落时 `cd` 会失败：在命令前加 `test -d /mnt/kb/ObsidinaNote || exit 1`，失败会留在 cron 日志里。
- 日志按天切分（`logrotate` 或 `date` 后缀），否则一年后很难查。

### macOS（launchd）

见 `05_运转/自动化/定时任务/README.md`，两套模板已给：`com.user.kb.daily.plist`（每天 08:00 体检）和 `com.user.kb.weekly.plist`（周日 21:30 体检 + 建索引）。

### 云端未来接飞书

脚本本身不发消息。要「跑完推飞书群」，在命令后追加一步（例如 `curl` 飞书自定义机器人 Webhook），把报告摘要作为消息体：

```bash
python3 05_运转/自动化/scripts/kb_lint.py --limit 0 > /tmp/kb_lint_summary.txt
# 再把 /tmp/kb_lint_summary.txt 的内容 POST 到飞书机器人（token 放环境变量，不写进仓库）
```

注意：Webhook 地址和签名密钥属于密钥，只放云电脑环境变量或密钥管理，绝不能写进任何 Markdown（`00_底座/规则/仓库规则.md` 的硬规则）。

## 排错

| 现象 | 先查什么 | 处理 |
| --- | --- | --- |
| `command not found: python3` | `which python3`；cron/launchd 是否用了绝对路径 | 改成绝对路径，或在 plist 里补 `PATH` |
| 报告没更新 | `reports/` 权限、stdout 有无报错、当天日期是否被覆盖 | 手动重跑；同一天重跑会覆盖同名文件，属正常 |
| 死链数突然暴涨 | 是否有批量改名/移动；`03_知识` 是否正在迁移 | 等迁移结束再跑；对比前后报告的「扫描范围」与笔记数 |
| 索引里链接点不开 | 文件名是否含方括号或竖线、是否重名 | 用 `--out /tmp` 复现；确认文件名唯一 |
| 中文乱码 | 终端 locale、`PYTHONIOENCODING` | 设 `LANG=zh_CN.UTF-8`、`PYTHONIOENCODING=UTF-8` |
| 扫描很慢 | 是否误扫了附件/缓存 | 正常约 3 秒（1400 篇）；超过 30 秒检查 `SKIP_DIRS` |
| 文件读不到但不报错 | 是否正在被其他进程搬移 | 属预期；重跑一次即可 |

## v2.0 新增脚本（2026-12-25）

| 脚本 | 用途 | 现状 |
| --- | --- | --- |
| `vault_lint.py` | v2 结构体检：入口三件套、记忆工厂 schema / 词表 / 索引预算 / pinned、内容卡、行动总览、决策/经验索引、必装模板与规则、bootstrap 预算、迁移清单、v2 文件疑似密钥 | 已可用 |
| `check_refs.py` | 链接检查：全库 wikilink（沿用 kb_lint 的残留过滤）+ 导航/系统文档的 Markdown 相对链接 | 已可用 |
| `build_bootstrap.py` | 生成 `00_底座/分发/bootstrap-<角色>.md`（curator / content / executor / owner）与 manifest.json，带 token 预算 | 已可用 |
| `new_note.py` | 从模板新建 fact / guidance / skill / decision / signal / action / content-card / daily 骨架（支持 `--dry-run`） | 已可用 |
| `kb_migrate_v2.py` | 真库 v2.0 迁移账本：`--inventory` / `--apply` / `--finalize` / `--verify`（只删 .DS_Store 与 `__pycache__/*.pyc`） | 迁移阶段脚本 |
| `kb_deadlink_fix.py` | 把 kb_lint 报出的候选死链去括号留文字（附件标「附件未入库」）；`--apply` 才写回 | 一次性修复脚本 |

- `kb_index.py` v2.0 补丁：跳过 `_` 前缀的系统页（`03_知识/_索引.md`），既有输出逐字节不变。
- v2 脚本的读写边界：`vault_lint.py` / `check_refs.py` 只读；`build_bootstrap.py` 只写 `00_底座/分发/`；`new_note.py` 新建文件、拒绝覆盖；`kb_migrate_v2.py` 只写 `05_运转/自动化/reports/v2.0-2026-12-25/` 并删名单内垃圾。
- 常用命令（只读体检）：`python3 05_运转/自动化/scripts/vault_lint.py`、`python3 05_运转/自动化/scripts/check_refs.py`。

## 变更记录

| 日期 | 改动 |
| --- | --- |
| 2026-10-21 | 初版：`kb_lint.py` 五项检查 + 双括号残留去噪；`kb_index.py` 域/主题索引；本 README |
| 2026-12-25 | v2.0：新增 `vault_lint.py` / `check_refs.py` / `build_bootstrap.py` / `new_note.py` / `kb_migrate_v2.py` / `kb_deadlink_fix.py`；`kb_index.py` 跳过 `_` 前缀系统页（既有输出不变） |
