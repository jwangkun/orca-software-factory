#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""new_note.py — 从模板新建一张 v2 笔记（骨架，零第三方依赖）

用法（在 vault 根执行）：
  python3 05_运转/自动化/scripts/new_note.py fact "<标题>" [--dry-run]
  python3 05_运转/自动化/scripts/new_note.py guidance|skill|decision|signal "<标题>" [--dry-run]
  python3 05_运转/自动化/scripts/new_note.py action "<下一步动作>" [--prefix A|W|J|H|E] [--dry-run]
  python3 05_运转/自动化/scripts/new_note.py content-card "<标题>" [--dry-run]
  python3 05_运转/自动化/scripts/new_note.py daily [--date YYYY-MM-DD] [--dry-run]

说明：
  - fact/guidance/skill/decision 写到 00_底座/记忆工厂/<层>/，衍生自模板 02_方法/模板/T-*.md；
    生成的是**骨架**：derived_from 先填「待补」，落盘前改成真实来源（vault_lint 会检查路径存在）。
    按规则：canonical 记忆的正式修改走 proposal（库主本人可直接写）。
  - signal 写到 00_底座/记忆工厂/signals/YYYY-MM/；任何 Agent 可写。
  - action 往 05_运转/行动/行动总览.md 的轻档加一行（自动取下一个编号）。
  - content-card 新建 01_输入/选题库/内容卡/T-nnn.md，并在 选题库.md 主表加一行。
  - daily 新建 05_运转/计划与复盘/日复盘/YYYY-MM-DD.md。
  - 文件已存在则拒绝覆盖。
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import date

VAULT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TODAY = date.today().isoformat()


def read(rel):
    return open(os.path.join(VAULT, rel), encoding="utf-8").read()


def write(rel, text, dry, log):
    p = os.path.join(VAULT, rel)
    log.append(rel)
    if dry:
        return rel
    if os.path.exists(p):
        raise SystemExit(f"REFUSE 覆盖已存在文件：{rel}")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text.rstrip("\n") + "\n")
    return rel


def slug(title):
    s = re.sub(r'[\\/:*?"<>|#\[\]^]', " ", title).strip()
    s = re.sub(r"\s+", "-", s)
    return s[:40].strip("-") or "untitled"


def next_num(directory, pattern, start=1):
    n = start
    if os.path.isdir(directory):
        for f in os.listdir(directory):
            m = re.match(pattern, f)
            if m:
                n = max(n, int(m.group(1)) + 1)
    return n


def add_fm_note(kind, title, dry, log):
    tpl = {"fact": "T-事实.md", "guidance": "T-指导.md", "skill": "T-技能.md", "decision": "T-决策.md", "signal": "T-信号.md"}[kind]
    t = read(f"02_方法/模板/{tpl}")
    s = slug(title)
    if kind == "fact":
        nid = f"F-{s}"
        t = t.replace("F-<entity>-<predicate>", nid).replace("<一句话事实标题>", title).replace("2026-12-25", TODAY).replace("2027-03-25", "2027-06-25").replace("  - 00_底座/画像/我的介绍.md", "  - 待补")
        rel = f"00_底座/记忆工厂/facts/{nid}.md"
    elif kind == "guidance":
        nid = f"GUID-{s}"
        t = t.replace("GUID-<slug>", nid).replace("<一句话规则名>", title).replace("2026-12-25", TODAY).replace("2027-06-25", "2027-06-25")
        t = t.replace("  - 00_底座/规则/仓库规则.md", "  - 待补")
        rel = f"00_底座/记忆工厂/guidance/{nid}.md"
    elif kind == "skill":
        nid = f"SKL-{s}"
        t = t.replace("SKL-<slug>", nid).replace("<动宾结构的标题：做什么>", title).replace("2026-12-25", TODAY).replace("2026-12-25", TODAY).replace("2027-06-25", "2027-06-25").replace("  - <路径或来源>", "  - 待补")
        rel = f"00_底座/记忆工厂/skills/{nid}.md"
    elif kind == "decision":
        d = date.today().isoformat()
        dd = os.path.join(VAULT, "00_底座/记忆工厂/decisions")
        n = next_num(dd, rf"^DEC-{d}-(\d+)-")
        nid = f"DEC-{d}-{n:02d}-{s}"
        t = t.replace("DEC-YYYY-MM-DD-NN-<slug>", nid).replace("<决策标题>", title).replace("YYYY-MM-DD", d).replace("decided_by: <owner | curate-on-behalf>", "decided_by: owner").replace("domain: <架构|记忆|内容|选题|工具|安全|迁移>", "domain: 待填").replace("  - <触发这次决策的文档/对话/signal>", "  - 待补")
        rel = f"00_底座/记忆工厂/decisions/{nid}.md"
    else:  # signal
        d = date.today().isoformat()
        nid = f"SIG-{d}-observation-{s}"
        t = t.replace("SIG-YYYY-MM-DD-<kind>-<slug>", nid).replace("kind: <gap|friction|contradiction|stale|observation>", "kind: observation").replace("severity: <high|medium|low>", "severity: medium").replace("target: <facts|skills|guidance|decisions|内容|知识库|其他>", "target: facts").replace("emitted_by: <Agent 名 / Claude Code / 库主>", "emitted_by: Agent").replace("YYYY-MM-DD", d).replace("  - <路径或链接，必须真实存在>", "  - 待补")
        rel = f"00_底座/记忆工厂/signals/{d[:7]}/{nid}.md"
    write(rel, t, dry, log)


def add_action(title, prefix, dry, log):
    rel = "05_运转/行动/行动总览.md"
    txt = read(rel)
    nums = [int(m.group(1)) for m in re.finditer(r"^[|\s]*[AWJHE]-(\d{3})", txt, re.M)]
    n = max(nums or [0]) + 1
    aid = f"{prefix}-{n:03d}"
    lines = txt.split("\n")
    out = []
    inserted = False
    in_light = False
    for i, l in enumerate(lines):
        out.append(l)
        if l.startswith("## 轻档"):
            in_light = True
        if in_light and not inserted and re.match(r"^\|\s*-{2,}", l):
            out.append(f"| {aid} | {title} | 未开始 |")
            inserted = True
    if not inserted:
        raise SystemExit("未找到轻档表，未写入")
    write(rel, "\n".join(out), dry, log)
    return aid


def add_content_card(title, dry, log):
    d = os.path.join(VAULT, "01_输入/选题库/内容卡")
    n = next_num(d, r"^T-(\d{3})\.md$")
    tid = f"T-{n:03d}"
    t = read("02_方法/模板/T-内容卡.md")
    t = t.replace("id: T-000", f"id: {tid}").replace("topic_id: T-000", f"topic_id: {tid}").replace("<标题>", title).replace("YYYY-MM-DD", TODAY)
    rel = f"01_输入/选题库/内容卡/{tid}.md"
    write(rel, t, dry, log)
    # 在选题库主表最后一行后追加
    pool_rel = "01_输入/选题库/选题库.md"
    lines = read(pool_rel).split("\n")
    out, inserted, in_main, seen_head = [], False, False, False
    for l in lines:
        out.append(l)
        if l.startswith("## 选题主表"):
            in_main = True
        if in_main and l.startswith("|"):
            seen_head = True
        if in_main and seen_head and not l.startswith("|") and not inserted and l.strip() == "":
            # 表格结束：把新行插到最后一条 T- 行之后
            idx = len(out) - 2
            while idx >= 0 and not re.match(r"^\|\s*T-\d{3}", out[idx]):
                idx -= 1
            out.insert(idx + 1, f"| {tid} | {title} | 待补 | 低 | 待确认 | 储备 | 待写 | 待补 |")
            inserted = True
            in_main = False
    if not inserted:
        # 兜底：紧随最后一条 T- 行
        idx = max([i for i, l in enumerate(out) if re.match(r"^\|\s*T-\d{3}", l)], default=-1)
        if idx >= 0:
            out.insert(idx + 1, f"| {tid} | {title} | 待补 | 低 | 待确认 | 储备 | 待写 | 待补 |")
            inserted = True
    if inserted:
        write(pool_rel, "\n".join(out), dry, log)
    return tid


def add_daily(day, dry, log):
    t = read("02_方法/模板/T-日报.md")
    t = t.replace("YYYY-MM-DD", day)
    rel = f"05_运转/计划与复盘/日复盘/{day}.md"
    write(rel, t, dry, log)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["fact", "guidance", "skill", "decision", "signal", "action", "content-card", "daily"])
    ap.add_argument("title", nargs="?")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--prefix", default="A", choices=list("AWJHE"))
    ap.add_argument("--date", default=date.today().isoformat())
    args = ap.parse_args()
    log = []
    if args.kind == "daily":
        add_daily(args.date, args.dry_run, log)
    else:
        if not args.title:
            ap.error("需要标题")
        if args.kind == "action":
            aid = add_action(args.title, args.prefix, args.dry_run, log)
            print("编号:", aid)
        elif args.kind == "content-card":
            tid = add_content_card(args.title, args.dry_run, log)
            print("编号:", tid)
        else:
            add_fm_note(args.kind, args.title, args.dry_run, log)
    for rel in log:
        print(("(dry-run) " if args.dry_run else "") + os.path.join(VAULT, rel))


if __name__ == "__main__":
    main()
