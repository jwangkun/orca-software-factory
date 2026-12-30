#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识库重构迁移脚本（6 层 13 模块版）

流程：内容去重 -> 旧目录归位到 03_知识 -> 收件箱自动分流 -> 垃圾文件名还原 -> 生成报告

用法：
    python3 kb_migrate.py            # 干跑，只打印计划
    python3 kb_migrate.py --apply    # 真正执行

设计原则：
- 可逆：重复文件进 99_归档，不删除
- 可审计：每个动作写进 99_归档/迁移报告/迁移明细.csv
- 不猜太狠：分类置信度低的一律留在收件箱
"""

import csv
import hashlib
import re
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

VAULT = Path(__file__).resolve().parents[3]
APPLY = "--apply" in sys.argv

SKIP_DIRS = {".git", ".obsidian", ".smtcmp_chat_histories", ".smtcmp_json_db",
             ".story-maps", ".stfolder", "99_归档", "node_modules", ".trash"}
SKIP_TOP_FILES = {".DS_Store", ".story-map.json", "reading-progress.json"}

INBOX = "10. 信息收集/待处理"
DUP_DIR = "99_归档/重复文件"
MISC_DIR = "99_归档/杂项"
REPORT_DIR = "99_归档/迁移报告"

# 旧目录 -> 新位置（前缀映射，取最长匹配）
TREE_MAP = [
    ("01. 日记与笔记/每日记录", "03_知识/内容创作/每日记录"),
    ("01. 日记与笔记/每周总结", "05_运转/计划与复盘/每周总结"),
    ("01. 日记与笔记/月度反思", "05_运转/计划与复盘/月度反思"),
    ("01. 日记与笔记/灵感与想法", "01_输入/收件箱/灵感"),
    ("02. 学习与成长/编程学习", "03_知识/编程与技术"),
    ("02. 学习与成长/课程笔记", "03_知识/学习/课程笔记"),
    ("02. 学习与成长/读书笔记", "03_知识/学习/读书笔记"),
    ("02. 学习与成长/技能学习", "03_知识/学习/技能学习"),
    ("02. 学习与成长/学习计划与目标", "03_知识/学习/学习计划与目标"),
    ("03. 工作与项目", "03_知识/工作"),
    ("04. 知识体系", "03_知识"),
    ("05. 工具与方法", "03_知识/工具与方法"),
    ("06. 生活与兴趣", "03_知识/个人/生活与兴趣"),
    ("07. 财务与投资", "03_知识/个人/财务与投资"),
    ("08. 人际关系", "03_知识/个人/人际关系"),
    ("09. 个人目标与规划", "03_知识/个人/目标与规划"),
    ("运维开发", "03_知识/运维与基础设施"),
    ("Books", "03_知识/学习/读书笔记/Books"),
    ("Excalidraw", "04_输出/素材库/Excalidraw"),
]
MISC_FILES = {"Alice in Wonderland.md", "未命名.md", "未命名.base", "未命名 1.base"}

# 收件箱分类关键词（得分制，取最高分）
DOMAIN_RULES = {
    "运维与基础设施": ["k8s", "kubernetes", "docker", "容器", "ceph", "集群", "部署", "监控",
                 "prometheus", "zabbix", "grafana", "elk", "日志平台", "nginx", "frp",
                 "内网穿透", "vpn", "openvpn", "jenkins", "流水线", "ansible", "rancher",
                 "openshift", "服务器", "虚机", "vmware", "备份", "centos", "ubuntu",
                 "debian", "openeuler", "麒麟", "信创", "堡垒机", "机房", "负载均衡",
                 "运维", "巡检", "磁盘", "分区", "ssh", "系统", "内核参数", "nginx",
                 "tomcat", "中间件", "网关", "shenyu", "apisix", "kong", "helm", "istio",
                 "etcd", "calico", "flannel", "kube", "registry", "seata", "nacos",
                 "rpcbind", "master", "slave", "节点", "单机版", "集群", "镜像", "pod"],
    "数据库": ["oracle", "rac", "mysql", "redis", "mongodb", "postgres", "pgsql",
             "sqlserver", "数据库", "索引", "慢查询", "死锁", "表空间", "dataguard",
             "asm", "sql", "mariadb", "clickhouse", "es 查询", "elasticsearch"],
    "网络安全": ["安全", "漏洞", "渗透", "攻防", "等保", "加密", "证书", "cve", "xss",
             "csrf", "注入", "ssl", "tls", "cfca", "签名", "验签", "国密", "sm2",
             "sm4", "审计", "防护", "越权", "提权", "木马", "勒索"],
    "人工智能": ["ai", "大模型", "llm", "gpt", "claude", "deepseek", "提示词", "prompt",
             "rag", "agent", "mcp", "embedding", "微调", "langchain", "dify", "coze",
             "扣子", "ollama", "stable diffusion", "comfyui", "whisper", "语音识别",
             "ocr", "多模态", "向量", "知识库", "数字人", "sora", "midjourney"],
    "前端": ["react", "vue", "nextjs", "nuxt", "typescript", "javascript", "前端",
             "css", "html", "webpack", "vite", "tailwind", "组件", "小程序", "uniapp",
             "浏览器", "dom", "浏览器扩展", "chrome 扩展"],
    "编程与技术": ["python", "java", "golang", "go 语言", "rust", "c++", "php", "node",
               "代码", "编程", "函数", "api", "sdk", "git", "仓库", "脚手架",
               "springboot", "spring boot", "开发工具", "ide", "cursor", "vscode"],
    "内容创作": ["小红书", "选题", "爆款", "流量", "变现", "写作", "内容创作", "视频号",
             "公众号", "涨粉", "ip", "私域", "转化", "文案", "标题", "封面", "粉丝",
             "自媒体", "直播", "短视频", "知识付费", "付费订阅"],
    "工具与方法": ["效率", "工具", "插件", "obsidian", "notion", "快捷键", "mac 软件",
              "工作流", "方法论", "笔记法", "知识管理", "pkm", "模板", "时间管理",
              "番茄", "gt", "gtd", "日记", "复盘"],
    "管理与效率": ["管理", "团队", "项目管理", "敏捷", "scrum", "okr", "kpi",
              "沟通", "汇报", "周报", "组织"],
    "行业研究": ["行业", "市场", "政策", "研报", "趋势", "商业模式", "创业", "融资"],
    "设计与创意": ["设计", "ui", "ux", "figma", "配色", "字体", "排版", "图标",
              "logo", "交互", "视觉"],
}
DOMAIN_ORDER = list(DOMAIN_RULES.keys())
GARBAGE_RE = re.compile(r"^[A-Za-z0-9_\-\.]{5,24}$")
ILLEGAL_RE = re.compile(r'[\\/:*?"<>|#\[\]^]')

rows = []          # 迁移明细
unknown = []       # 留在收件箱的待分类
stats = defaultdict(int)


def log(action, src, dst, note=""):
    rows.append({"时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                 "动作": action, "原路径": str(src), "新路径": str(dst), "备注": note})
    stats[action] += 1


def md_files():
    out = []
    for p in VAULT.rglob("*.md"):
        rel = p.relative_to(VAULT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        out.append(p)
    return out


def safe_move(src: Path, dst: Path, action: str, note=""):
    dst.parent.mkdir(parents=True, exist_ok=True)
    final = dst
    i = 1
    while final.exists():
        final = dst.with_name(f"{dst.stem}-{i}{dst.suffix}")
        i += 1
    if APPLY:
        shutil.move(str(src), str(final))
    log(action, src.relative_to(VAULT), final.relative_to(VAULT), note)
    return final


def read_text(p: Path, limit=40000):
    try:
        return p.read_text(encoding="utf-8", errors="ignore")[:limit]
    except Exception:
        return ""


def h1_of(text):
    for line in text.splitlines()[:40]:
        m = re.match(r"^#\s+(.+?)\s*$", line)
        if m:
            return m.group(1).strip()
    m = re.search(r"^title:\s*(.+)$", text, re.M)
    if m:
        return m.group(1).strip().strip('"\'')
    return ""


def title_fallback(text):
    """没有 H1 时，用第一行有意义的正文兜底"""
    for line in text.splitlines()[:30]:
        s = line.strip().lstrip("#").strip()
        if not s or s.startswith(("---", "Created:", "URL:", "Tags:", ">", "!", "[", "http")):
            continue
        s = re.sub(r"[*_`\[\]]", "", s)
        if 6 <= len(s) <= 60:
            return s
    return ""


def sanitize(name):
    name = ILLEGAL_RE.sub("-", name)
    name = re.sub(r"\s+", " ", name).strip().strip(".")
    return name[:60].strip()


def classify(name, text):
    hay = (name + " " + text[:4000]).lower()
    scores = {}
    for dom, kws in DOMAIN_RULES.items():
        s = sum(hay.count(k) for k in kws)
        if s:
            scores[dom] = s
    if not scores:
        return None, 0
    best = max(scores, key=scores.get)
    return best, scores[best]


def main():
    files = md_files()
    total_before = len(files)
    print(f"扫描到 Markdown：{total_before}")

    # ---------- 1. 去重 ----------
    by_hash = defaultdict(list)
    for p in files:
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        by_hash[h].append(p)

    def canon_key(p: Path):
        rel = p.relative_to(VAULT)
        in_inbox = 1 if str(rel).startswith(INBOX) else 0
        dup_suffix = 1 if re.search(r"_\d+\.md$", p.name) else 0
        return (in_inbox, dup_suffix, len(rel.parts), len(p.name), p.name)

    dup_files = 0
    for h, group in by_hash.items():
        if len(group) < 2:
            continue
        group.sort(key=canon_key)
        keeper = group[0]
        for p in group[1:]:
            rel = p.relative_to(VAULT)
            safe_move(p, VAULT / DUP_DIR / rel, "归档重复", f"与 {keeper.relative_to(VAULT)} 内容相同")
            dup_files += 1

    # ---------- 2. 旧目录归位（只搬迁命中 TREE_MAP 的） ----------
    for old_prefix, new_prefix in sorted(TREE_MAP, key=lambda x: -len(x[0])):
        base = VAULT / old_prefix
        if not base.exists():
            continue
        for p in sorted(base.rglob("*.md")):
            rel = p.relative_to(VAULT)
            if any(part in SKIP_DIRS for part in rel.parts):
                continue
            tail = p.relative_to(base)
            safe_move(p, VAULT / new_prefix / tail, "目录归位", f"{old_prefix} -> {new_prefix}")

    # ---------- 3. 收件箱分流 ----------
    inbox = VAULT / INBOX
    for p in sorted(inbox.rglob("*.md")) if inbox.exists() else []:
        text = read_text(p)
        if len(text.strip()) < 40:
            safe_move(p, VAULT / MISC_DIR / "碎片" / p.name, "碎片归档", f"正文 {len(text.strip())} 字")
            continue
        if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", p.stem):
            dom, score = "运维与基础设施", 99
        else:
            dom, score = classify(p.name, text)
        if dom is None or score < 2:
            unknown.append(p.relative_to(VAULT))
            log("保留待分类", p.relative_to(VAULT), p.relative_to(VAULT), f"得分 {score}")
            continue
        safe_move(p, VAULT / "03_知识" / dom / p.name, "收件箱分流", f"{dom} 得分 {score}")

    # ---------- 4. 垃圾文件名还原 ----------
    link_re = re.compile(r"\[\[([^\]|#]+)")
    linked = set()
    for p in md_files():
        for m in link_re.finditer(read_text(p)):
            linked.add(Path(m.group(1).strip()).stem)

    renamed = 0
    for p in md_files():
        if p.stem in linked:
            continue
        if not GARBAGE_RE.match(p.stem):
            continue
        text = read_text(p)
        title = sanitize(h1_of(text) or title_fallback(text))
        if not title or title.lower() == p.stem.lower():
            continue
        target = p.with_name(title + ".md")
        if target.exists():
            continue
        if APPLY:
            p.rename(target)
        log("重命名", p.relative_to(VAULT), target.relative_to(VAULT), "按 H1 还原真名")
        renamed += 1

    # ---------- 5. 散落文件 ----------
    for name in MISC_FILES:
        p = VAULT / name
        if p.exists():
            safe_move(p, VAULT / MISC_DIR / name, "杂项归档", "未命名/演示文件")

    # ---------- 6. 清理空目录 ----------
    for d in sorted([d for d in VAULT.iterdir() if d.is_dir() and re.match(r"^\d{2}\. ", d.name)],
                    key=lambda x: -len(x.parts)):
        if not APPLY:
            continue
        for sub in sorted(d.rglob("*"), key=lambda x: -len(x.parts)):
            if sub.is_dir() and not any(sub.iterdir()):
                sub.rmdir()

    # ---------- 7. 报告 ----------
    after = len(md_files())
    report_dir = VAULT / REPORT_DIR
    report_dir.mkdir(parents=True, exist_ok=True)
    if APPLY:
        with (report_dir / "迁移明细.csv").open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["时间", "动作", "原路径", "新路径", "备注"])
            w.writeheader()
            w.writerows(rows)

        with (report_dir / "知识清单.csv").open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["相对路径", "文件名", "H1标题", "所属层", "字数", "修改日期"])
            for p in sorted(md_files()):
                rel = p.relative_to(VAULT)
                text = read_text(p)
                w.writerow([str(rel), p.name, h1_of(text), rel.parts[0],
                            len(text), datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d")])

    print("\n===== 迁移汇总（%s）=====" % ("已执行" if APPLY else "干跑"))
    for k, v in sorted(stats.items(), key=lambda x: -x[1]):
        print(f"{k:8s} {v:6d}")
    print(f"Markdown 迁移前 {total_before} -> 迁移后 {after}")
    print(f"收件箱待分类：{len(unknown)}，重命名：{renamed}")
    if unknown:
        print("\n待人工分类（前 20）：")
        for u in unknown[:20]:
            print("  -", u)


if __name__ == "__main__":
    main()
