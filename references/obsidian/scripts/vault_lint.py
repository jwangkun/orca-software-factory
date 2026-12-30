#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""vault_lint.py — 真库 v2.0 结构体检（只读；零第三方依赖）

用法：
  python3 05_运转/自动化/scripts/vault_lint.py [--root <vault>] [--strict] [--json] [--quiet]

检查（ERROR）：
  - 根目录缺入口三件套（AGENTS.md / CLAUDE.md / HOME.md）或出现来历不明的 .md
  - 记忆工厂（00_底座/记忆工厂/）卡片字段/词表/id 前缀/文件名一致；high 置信度 <2 来源；
    pinned >25 或未出现在 _索引.md；_索引.md > 8 KB；supersedes 目标不存在或未标 superseded
  - signals / proposals / reviews 字段与词表；evidence / derived_from 路径不存在
  - 内容卡（01_输入/选题库/内容卡/）id 与 topic_id 一致、在选题库中出现、词表合法
  - 行动总览（05_运转/行动/行动总览.md）结构、编号、八状态、十字段列数
  - 决策索引 / 经验索引 漏列 canonical 卡片
  - 03_知识/_索引.md 缺失 / > 8 KB / 漏列域；必需模板与 v2 规则文件缺失
  - bootstrap 超预算；迁移清单缺失
  - v2 受管文件里的疑似密钥（ERROR）；既有笔记里的疑似密钥（WARN，见 signal）

WARN：review_after 过期；AGENTS.md > 4500 字；当前重点 > 400 字；我是谁 > 1200 字；
      根目录已知暂留文件（Obsidian 正打开）；既有笔记（非 v2 受管）疑似密钥；open signals > 30。

退出码：0 = 无 ERROR（--strict 时还要求无 WARN）；1 = 有问题；2 = 参数/运行错误。
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from datetime import date, datetime

MEM_TYPES = {"fact", "skill", "guidance", "decision"}
MEM_DIRS = {"fact": "facts", "skill": "skills", "guidance": "guidance", "decision": "decisions"}
MEM_PREFIX = {"fact": "F-", "skill": "SKL-", "guidance": "GUID-", "decision": "DEC-"}
STATUS_MEM = {"active", "superseded", "retired"}
TRUST = {"owner", "agent", "external"}
CONF = {"high", "medium", "low"}
SCOPE = {"all", "executor", "curator", "content"}
PRIORITY = {"high", "normal"}
SIG_KIND = {"gap", "friction", "contradiction", "stale", "observation"}
SIG_STATUS = {"open", "resolved", "rejected", "dismissed"}
PROP_STATUS = {"proposed", "approved", "rejected", "changes-requested", "published"}
VERDICT = {"approve", "reject", "request-changes"}
Q_STATUS = {"watching (new)", "watching (recurring)", "approved", "explain", "delete"}
OUTCOME = {"pending", "validated", "reversed"}
CONTENT_STATUS = {"候选", "已排期", "调研中", "撰写中", "审稿中", "待发布", "已发布", "数据回收", "已复盘", "淘汰", "放弃"}
LEGS = {"热点", "长青", "变现承接", "待标注"}
COLUMNS = {"信创与k8s落地", "金融IT项目管理", "安全合规实战", "AI提效工作流", "其他", "待标注"}
FORMS = {"图文", "视频", "图文+视频", "动态/短文", "待标注"}
ACTION_STATES = {"未开始", "进行中", "等待", "待判断", "暂缓", "状态不明", "已完成", "已取消"}
ACTION_RE = re.compile(r"^[AWJHE]-\d{3}$")
SYS_TYPES = {"context", "focus", "index", "rule", "sop", "policy", "log", "home", "action-ledger",
             "dialogue-digest", "design", "graduation-queue", "fact", "skill", "guidance", "decision",
             "signal", "proposal", "review", "content", "concept", "method", "comparison", "datasheet", "entity", "daily"}

ROOT_ENTRY = {"AGENTS.md", "CLAUDE.md", "HOME.md"}
# 被 Obsidian 打开、库主关标签后再移动的文件（见迁移报告「遗留」）
ROOT_ALLOW_STRAY = {"Alice in Wonderland.md"}

MANAGED_PREFIXES = (
    "00_底座/记忆工厂/",
    "00_底座/上下文/",
    "05_运转/行动/",
    "01_输入/选题库/内容卡/",
)
MANAGED_FILES = {"HOME.md", "00_底座/DESIGN-REAL.md", "03_知识/_索引.md"}

REQUIRED_TEMPLATES = [
    "T-事实.md", "T-指导.md", "T-技能.md", "T-决策.md", "T-信号.md", "T-提议.md", "T-审阅.md",
    "T-知识-概念.md", "T-知识-方法论.md", "T-知识-对比.md", "T-知识-实测数据.md", "T-知识-实体.md",
    "T-内容卡.md", "T-行动卡.md", "T-日报.md", "T-对话沉淀.md",
]
REQUIRED_RULES = ["记忆工厂协议.md", "知识库编译规范.md", "行动账本规范.md", "v2-词表与枚举.md"]

SECRET_PATTERNS = [
    r"sk-[A-Za-z0-9]{20,}",
    r"xox[baprs]-[A-Za-z0-9-]{10,}",
    r"AKIA[0-9A-Z]{16}",
    r"ghp_[A-Za-z0-9]{30,}",
    r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
]

WALK_SKIP_TOP = {".git", ".obsidian", ".stfolder", "__pycache__", ".trash"}


class Report:
    def __init__(self):
        self.errors = []
        self.warns = []

    def err(self, code, path, msg):
        self.errors.append((code, path, msg))

    def warn(self, code, path, msg):
        self.warns.append((code, path, msg))


def parse_fm(text):
    """极简 YAML frontmatter 解析：顶层 key: value；'- item' 列表（任意缩进）；[a, b] 行内列表。"""
    if not text.startswith("---"):
        return None, text
    lines = text.split("\n")
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text
    fm = {}
    cur = None
    for l in lines[1:end]:
        m = re.match(r"^([A-Za-z_\u4e00-\u9fff][\w\u4e00-\u9fff-]*)\s*:\s*(.*)$", l)
        if m and not l.startswith(" "):
            k, v = m.group(1), m.group(2).strip()
            cur = k
            if v == "":
                fm[k] = []
            elif v.startswith("[") and v.endswith("]"):
                inner = v[1:-1].strip()
                fm[k] = [x.strip().strip('"').strip("'") for x in inner.split(",")] if inner else []
            else:
                fm[k] = v.strip('"').strip("'")
        elif l.strip().startswith("- ") and cur is not None:
            if not isinstance(fm.get(cur), list):
                fm[cur] = []
            fm[cur].append(l.strip()[2:].strip().strip('"').strip("'"))
    body = "\n".join(lines[end + 1:])
    return fm, body


def strip_code(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    return text


def has_placeholder(text):
    return re.search(r"\{\{[^}\n]+\}\}", strip_code(text)) is not None


def md_files(root):
    out = []
    for dp, dn, fn in os.walk(root):
        rel = os.path.relpath(dp, root).replace(os.sep, "/")
        if rel == ".":
            rel = ""
        if not rel:
            dn[:] = [d for d in dn if d not in WALK_SKIP_TOP]
        else:
            dn[:] = [d for d in dn if d != "__pycache__"]
        for f in fn:
            if f.endswith(".md"):
                out.append((rel + "/" + f).lstrip("/"))
    return sorted(out)


def is_managed(rel):
    if rel in MANAGED_FILES:
        return True
    return any(rel.startswith(p) for p in MANAGED_PREFIXES)


def path_exists(root, p):
    if not p:
        return False
    if p.startswith(("http://", "https://")):
        return True
    return os.path.exists(os.path.join(root, p))


def check_memory(root, rel, fm, rep, idx_txt, counters):
    stem = os.path.splitext(os.path.basename(rel))[0]
    t = fm.get("type", "")
    if t not in MEM_TYPES:
        rep.err("MEM-TYPE", rel, f"type 不在记忆四层: {t}")
        return
    for f in ("id", "title", "description", "status", "trust", "confidence", "observed_at", "last_confirmed", "derived_from"):
        if f not in fm or fm[f] in ("", None, []):
            rep.err("MEM-FIELD", rel, f"记忆缺少字段 {f}")
    if fm.get("id") and fm.get("id") != stem:
        rep.err("MEM-ID", rel, f"id({fm.get('id')}) != 文件名({stem})")
    if not stem.startswith(MEM_PREFIX[t]):
        rep.err("MEM-PREFIX", rel, f"{t} 文件名应以 {MEM_PREFIX[t]} 开头")
    if fm.get("status") not in STATUS_MEM:
        rep.err("MEM-STATUS", rel, f"status 不在词表: {fm.get('status')}")
    if fm.get("trust") not in TRUST:
        rep.err("MEM-TRUST", rel, f"trust 不在词表: {fm.get('trust')}")
    if fm.get("confidence") not in CONF:
        rep.err("MEM-CONF", rel, f"confidence 不在词表: {fm.get('confidence')}")
    df = fm.get("derived_from") or []
    if fm.get("confidence") == "high" and len(df) < 2:
        rep.err("MEM-HIGH-SRC", rel, "confidence=high 但 derived_from < 2")
    for d in df:
        if not path_exists(root, d):
            rep.err("MEM-SRC", rel, f"derived_from 不存在: {d}")
    if str(fm.get("pinned")).lower() == "true":
        counters["pinned"].append((rel, fm.get("id")))
    ra = fm.get("review_after")
    if ra and ra not in ("null", "") and ra < date.today().isoformat():
        rep.warn("REVIEW-DUE", rel, f"review_after {ra} 已过期，待复核")
    sup = fm.get("supersedes")
    if sup and sup != "null":
        target = None
        mf = os.path.join(root, "00_底座/记忆工厂")
        for dp, dn, fn in os.walk(mf):
            for f in fn:
                if f.endswith(".md") and os.path.splitext(f)[0] == str(sup):
                    target = os.path.join(dp, f)
        if not target:
            rep.err("MEM-SUPERSEDES", rel, f"supersedes 指向不存在的条目 {sup}")
        else:
            tfm, _ = parse_fm(open(target, encoding="utf-8").read())
            if tfm and tfm.get("status") != "superseded":
                rep.err("MEM-SUPERSEDES", rel, f"旧条目 {sup} 未标 status: superseded")
    if t == "fact":
        for f in ("entity", "predicate", "value", "as_of"):
            if not fm.get(f):
                rep.err("FACT-FIELD", rel, f"fact 缺少 {f}")
    elif t == "skill":
        for f in ("triggers", "verification"):
            if not fm.get(f):
                rep.err("SKILL-FIELD", rel, f"skill 缺少 {f}")
    elif t == "guidance":
        for f in ("scope", "priority", "policy_rule"):
            if not fm.get(f):
                rep.err("GUID-FIELD", rel, f"guidance 缺少 {f}")
        if fm.get("scope") not in SCOPE:
            rep.err("GUID-SCOPE", rel, f"scope 不在词表: {fm.get('scope')}")
        if fm.get("priority") not in PRIORITY:
            rep.err("GUID-PRI", rel, f"priority 不在词表: {fm.get('priority')}")
    elif t == "decision":
        for f in ("decided_at", "decided_by", "domain", "outcome"):
            if not fm.get(f):
                rep.err("DEC-FIELD", rel, f"decision 缺少 {f}")
        if fm.get("outcome") not in OUTCOME:
            rep.err("DEC-OUTCOME", rel, f"outcome 不在词表: {fm.get('outcome')}")
    # 前缀目录一致性
    expect_dir = MEM_DIRS[t]
    if f"/{expect_dir}/" not in rel:
        rep.err("MEM-DIR", rel, f"type={t} 应放在 {expect_dir}/")


def check_signal(rel, fm, rep, root):
    if fm.get("kind") not in SIG_KIND:
        rep.err("SIG-KIND", rel, f"kind 不在词表: {fm.get('kind')}")
    if fm.get("status") not in SIG_STATUS:
        rep.err("SIG-STATUS", rel, f"status 不在词表: {fm.get('status')}")
    if not fm.get("summary") or not fm.get("evidence"):
        rep.err("SIG-FIELD", rel, "signal 缺 summary 或 evidence")
    for e in fm.get("evidence") or []:
        if not path_exists(root, e):
            rep.err("SIG-EVIDENCE", rel, f"evidence 不存在: {e}")


def check_content_card(root, rel, fm, pool, rep):
    stem = os.path.splitext(os.path.basename(rel))[0]
    if fm.get("id") != stem:
        rep.err("CARD-ID", rel, f"id({fm.get('id')}) != 文件名({stem})")
    if fm.get("topic_id") != stem:
        rep.err("CARD-TOPIC", rel, f"topic_id({fm.get('topic_id')}) 应与编号 {stem} 一致")
    if stem and stem not in pool:
        rep.err("CARD-POOL", rel, f"编号 {stem} 不在 01_输入/选题库/选题库.md")
    if fm.get("status") not in CONTENT_STATUS:
        rep.err("CARD-STATUS", rel, f"status 不在词表: {fm.get('status')}")
    for k, vocab in (("腿", LEGS), ("栏目", COLUMNS), ("形式", FORMS)):
        v = fm.get(k)
        if v in (None, ""):
            rep.err("CARD-VOCAB", rel, f"缺字段 {k}")
        elif v not in vocab:
            rep.err("CARD-VOCAB", rel, f"{k} 不在词表: {v}")
    if not fm.get("三个有关"):
        rep.err("CARD-FIELD", rel, "内容卡缺 三个有关")
    df = fm.get("derived_from") or []
    for d in df:
        if not path_exists(root, d):
            rep.err("CARD-SRC", rel, f"derived_from 不存在: {d}")


def check_action_ledger(root, rel, txt, rep):
    sections = {}
    cur = None
    for line in txt.split("\n"):
        if line.startswith("## "):
            cur = line[3:].strip()
            sections[cur] = []
        elif cur is not None:
            sections[cur].append(line)
    for need in ("本周期重点", "当前行动", "轻档"):
        if not any(k.startswith(need) for k in sections):
            rep.err("LEDGER-SECTION", rel, f"行动总览缺章节: {need}")
    full_rows = 0
    light_rows = 0
    for name, lines in sections.items():
        rows = [l for l in lines if l.strip().startswith("|")]
        if not rows:
            continue
        body = [r for r in rows if not re.match(r"^\|\s*-{2,}", r) and "---" not in r]
        if len(body) <= 1:
            continue
        data = body[1:]
        for r in data:
            cells = [c.strip() for c in r.strip().strip("|").split("|")]
            if not cells or cells[0].startswith("（"):
                continue
            if name.startswith("当前行动"):
                full_rows += 1
                if len(cells) != 10:
                    rep.err("LEDGER-COLS", rel, f"全档行应为十字段(10 列)，实际 {len(cells)} 列: {r[:60]}")
                if not ACTION_RE.match(cells[0]):
                    rep.err("LEDGER-ID", rel, f"编号不合法: {cells[0]}")
                if len(cells) > 2 and cells[2] not in ACTION_STATES:
                    rep.err("LEDGER-STATE", rel, f"状态不在词表: {cells[2]}")
            elif name.startswith("轻档"):
                light_rows += 1
                if len(cells) != 3:
                    rep.err("LEDGER-COLS", rel, f"轻档行应为 3 列，实际 {len(cells)} 列: {r[:60]}")
                if not ACTION_RE.match(cells[0]):
                    rep.err("LEDGER-ID", rel, f"编号不合法: {cells[0]}")
                if len(cells) > 2 and cells[2] not in ACTION_STATES:
                    rep.err("LEDGER-STATE", rel, f"状态不在词表: {cells[2]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    rep = Report()
    today = date.today().isoformat()
    files = md_files(root)
    counters = {"pinned": []}
    open_signals = 0
    ledger_txt = ""
    pool_path = os.path.join(root, "01_输入/选题库/选题库.md")
    pool = open(pool_path, encoding="utf-8").read() if os.path.exists(pool_path) else ""
    ledger_rel = "05_运转/行动/行动总览.md"

    # 1) root entries
    for f in sorted(os.listdir(root)):
        if not f.endswith(".md"):
            continue
        if f in ROOT_ENTRY:
            continue
        if f in ROOT_ALLOW_STRAY:
            rep.warn("ROOT-STRAY", f, "根目录暂留文件（Obsidian 正打开该标签页）；关闭后移到 01_输入/阅读系统/书库/示例书库/ 或 04_输出/素材库/Excalidraw/")
        else:
            rep.err("ROOT-MD", f, "根目录出现非入口 .md")
    for f in sorted(ROOT_ENTRY):
        if not os.path.exists(os.path.join(root, f)):
            rep.err("ROOT-ENTRY", f, "缺少根入口文件")
    agents_txt = open(os.path.join(root, "AGENTS.md"), encoding="utf-8").read() if os.path.exists(os.path.join(root, "AGENTS.md")) else ""
    if len(agents_txt) > 8000:
        rep.err("AGENTS-SIZE", "AGENTS.md", f"{len(agents_txt)} 字符 > 8000")
    elif len(agents_txt) > 4500:
        rep.warn("AGENTS-SIZE", "AGENTS.md", f"{len(agents_txt)} 字符 > 4500 目标")

    # 2) per-file
    for rel in files:
        full = os.path.join(root, rel)
        try:
            txt = open(full, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        managed = is_managed(rel)
        # secrets
        hit = None
        for pat in SECRET_PATTERNS:
            if re.search(pat, txt):
                hit = pat
                break
        if hit:
            if managed or rel in ("AGENTS.md", "CLAUDE.md"):
                rep.err("SECRET", rel, "v2 受管文件疑似密钥")
            elif rel.startswith(("99_归档/",)):
                pass
            else:
                rep.warn("SECRET-LEGACY", rel, "既有笔记疑似密钥/私钥（未清洗；见 SIG-2026-12-25-observation-历史明文口令与密钥待清理）")

        if not managed:
            continue
        if rel == "HOME.md" or rel.startswith("00_底座/上下文/"):
            fm, body = parse_fm(txt)
            if fm is None:
                rep.err("FM-MISSING", rel, "缺少 YAML frontmatter")
                continue
            if has_placeholder(txt):
                rep.err("PLACEHOLDER", rel, "残留 {{占位符}}")
            if rel == "00_底座/上下文/当前重点.md" and len(body.strip()) > 400:
                rep.warn("FOCUS-SIZE", rel, f"正文 {len(body.strip())} 字 > 400")
            if rel == "00_底座/上下文/我是谁.md" and len(body.strip()) > 1200:
                rep.warn("WHO-SIZE", rel, f"正文 {len(body.strip())} 字 > 1200")
            continue
        if has_placeholder(txt):
            rep.err("PLACEHOLDER", rel, "残留 {{占位符}}")
        fm, body = parse_fm(txt)
        if fm is None:
            rep.err("FM-MISSING", rel, "缺少 YAML frontmatter")
            continue
        t = fm.get("type", "")
        if rel.startswith("00_底座/记忆工厂/"):
            if "/signals/" in rel:
                if t != "signal":
                    rep.err("SIG-TYPE", rel, "signals/ 下 type 应为 signal")
                else:
                    check_signal(rel, fm, rep, root)
                    if fm.get("status") == "open":
                        open_signals += 1
                continue
            if "/proposals/" in rel:
                if os.path.basename(rel) == "README.md":
                    continue
                if t != "proposal":
                    rep.err("PROP-TYPE", rel, "proposals/ 下 type 应为 proposal")
                else:
                    if fm.get("status") not in PROP_STATUS:
                        rep.err("PROP-STATUS", rel, f"status 不在词表: {fm.get('status')}")
                    if not str(fm.get("id", "")).startswith("PROP-"):
                        rep.err("PROP-ID", rel, "proposal id 应以 PROP- 开头")
                continue
            if "/reviews/" in rel:
                if os.path.basename(rel) == "README.md":
                    continue
                if t != "review":
                    rep.err("REV-TYPE", rel, "reviews/ 下 type 应为 review")
                elif fm.get("verdict") not in VERDICT:
                    rep.err("REV-VERDICT", rel, f"verdict 不在词表: {fm.get('verdict')}")
                continue
            if rel.endswith(("_SOP.md", "_schema/policy.md", "_变更日志.md", "_索引.md", "queue/graduation-queue.md", "README.md")):
                if t not in SYS_TYPES:
                    rep.err("SYS-TYPE", rel, f"type 不在词表: {t}")
                continue
            check_memory(root, rel, fm, rep, "", counters)
            continue
        if rel.startswith("05_运转/行动/"):
            if t not in ("action-ledger", "index", "dialogue-digest"):
                rep.err("SYS-TYPE", rel, f"type 不在词表: {t}")
            if rel == ledger_rel:
                ledger_txt = txt
                check_action_ledger(root, rel, txt, rep)
            continue
        if rel.startswith("01_输入/选题库/内容卡/"):
            if rel.endswith("README.md"):
                continue
            if t != "content":
                rep.err("CARD-TYPE", rel, f"内容卡 type 应为 content: {t}")
            else:
                check_content_card(root, rel, fm, pool, rep)
            continue
        if rel == "03_知识/_索引.md":
            if t != "index":
                rep.err("SYS-TYPE", rel, f"type 应为 index: {t}")
            continue
        if rel == "00_底座/DESIGN-REAL.md":
            if t != "design":
                rep.err("SYS-TYPE", rel, f"type 应为 design: {t}")
            continue

    # 3) memory-global checks
    pinned = counters["pinned"]
    if len(pinned) > 25:
        rep.err("PINNED", "00_底座/记忆工厂", f"pinned 条目 {len(pinned)} > 25")
    idx_path = os.path.join(root, "00_底座/记忆工厂/_索引.md")
    idx_txt = open(idx_path, encoding="utf-8").read() if os.path.exists(idx_path) else ""
    if not idx_txt:
        rep.err("INDEX", "00_底座/记忆工厂/_索引.md", "缺少记忆索引")
    else:
        idx_bytes = len(idx_txt.encode("utf-8"))
        if idx_bytes > 8192:
            rep.err("INDEX-BUDGET", "00_底座/记忆工厂/_索引.md", f"{idx_bytes} 字节 > 8192")
        elif idx_bytes > 7000:
            rep.warn("INDEX-BUDGET", "00_底座/记忆工厂/_索引.md", f"{idx_bytes} 字节接近 8192")
        for rel, mid in pinned:
            if rel not in idx_txt and mid not in idx_txt:
                rep.err("INDEX-PINNED", rel, f"pinned 条目未出现在 _索引.md: {mid}")
    if not ledger_txt:
        rep.err("LEDGER", ledger_rel, "缺少行动总览")

    # 4) 决策索引 / 经验索引 完整性
    def check_index(kind_dir, index_rel):
        d = os.path.join(root, "00_底座/记忆工厂", kind_dir)
        idxp = os.path.join(root, index_rel)
        if not os.path.isdir(d):
            return
        txt = open(idxp, encoding="utf-8").read() if os.path.exists(idxp) else ""
        for f in sorted(os.listdir(d)):
            if f.endswith(".md") and os.path.splitext(f)[0] not in txt:
                rep.err("INDEX-MISSING", index_rel, f"漏列 {kind_dir}/{f}")
    check_index("decisions", "05_运转/行动/决策索引.md")
    check_index("skills", "05_运转/行动/经验索引.md")

    # 5) 03_知识/_索引.md
    wiki_idx = os.path.join(root, "03_知识/_索引.md")
    if not os.path.exists(wiki_idx):
        rep.err("WIKI-INDEX", "03_知识/_索引.md", "缺少知识库路由索引")
    else:
        b = os.path.getsize(wiki_idx)
        if b > 8192:
            rep.err("WIKI-INDEX-BUDGET", "03_知识/_索引.md", f"{b} 字节 > 8192")
        txt = open(wiki_idx, encoding="utf-8").read()
        kd = os.path.join(root, "03_知识")
        for d in sorted(os.listdir(kd)):
            if os.path.isdir(os.path.join(kd, d)) and d not in txt:
                rep.err("WIKI-DOMAIN", "03_知识/_索引.md", f"漏列域: {d}")

    # 6) required templates / rules
    for t in REQUIRED_TEMPLATES:
        if not os.path.exists(os.path.join(root, "02_方法/模板", t)):
            rep.err("TEMPLATE", f"02_方法/模板/{t}", "缺少 v2 模板")
    for r in REQUIRED_RULES:
        if not os.path.exists(os.path.join(root, "00_底座/规则", r)):
            rep.err("RULE", f"00_底座/规则/{r}", "缺少 v2 规则")

    # 7) bootstrap budget
    dist = os.path.join(root, "00_底座/分发")
    if not os.path.isdir(dist):
        rep.err("BOOTSTRAP", "00_底座/分发", "缺少 bootstrap 目录")
    else:
        for f in sorted(os.listdir(dist)):
            if f.startswith("bootstrap-") and f.endswith(".md"):
                txt = open(os.path.join(dist, f), encoding="utf-8").read()
                est = int(len(txt) / 2.2)
                budget = 4000 if "owner" in f else 6000
                if est > budget:
                    rep.err("BOOTSTRAP-BUDGET", f"00_底座/分发/{f}", f"估算 {est} tokens > {budget}")
        if not os.path.exists(os.path.join(dist, "manifest.json")):
            rep.err("BOOTSTRAP", "00_底座/分发/manifest.json", "缺少 bootstrap manifest")

    # 8) migration manifest exists
    man = os.path.join(root, "05_运转/自动化/reports/v2.0-2026-12-25/迁移映射表.csv")
    if not os.path.exists(man):
        rep.err("MIGRATION", "05_运转/自动化/reports/v2.0-2026-12-25/迁移映射表.csv", "缺少 v2.0 迁移映射表")
    else:
        n = sum(1 for _ in open(man, encoding="utf-8-sig")) - 1
        if n < 2900:
            rep.err("MIGRATION", "迁移映射表.csv", f"行数 {n} < 2900，疑似不完整")

    # 9) misc warns
    if open_signals > 30:
        rep.warn("SIGNALS", "00_底座/记忆工厂/signals", f"open signals {open_signals} > 30")
    inbox_dir = os.path.join(root, "01_输入/收件箱/待分类")
    if os.path.isdir(inbox_dir):
        n_inbox = sum(1 for f in os.listdir(inbox_dir) if f.endswith(".md"))
        if n_inbox > 200:
            rep.warn("INBOX", "01_输入/收件箱/待分类", f"待分类 {n_inbox} 篇 > 200，按协议分流或归档")

    # ---- output ----
    if args.json:
        print(json.dumps({"errors": rep.errors, "warns": rep.warns}, ensure_ascii=False, indent=2))
    else:
        if not args.quiet or rep.errors or rep.warns:
            print(f"vault_lint: ERROR {len(rep.errors)} / WARN {len(rep.warns)}  (root={root})")
            for code, path, msg in rep.errors:
                print(f"  ERROR [{code}] {path} :: {msg}")
            for code, path, msg in rep.warns:
                print(f"  WARN  [{code}] {path} :: {msg}")
    if rep.errors:
        return 1
    if args.strict and rep.warns:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
