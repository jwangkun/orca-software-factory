#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kb_deadlink_fix.py — 把 kb_lint 报出的「候选死链」去括号留文字（v2.0 一次性修复，可审计）

依据 `00_底座/规则/仓库规则.md`：「[[链接]] 指向的文件不存在 → 保留文字并标『（链接待建）』，不新建空文件充数」。
本库 95 条里没有真正的「待建笔记」，只有两类：
  - 64 条附件缺失（`![[数学课件.pdf]]`，课程 PDF/录音未入库）→ 替换为 `数学课件.pdf（附件未入库）`
  - 31 条 Notion 导出高亮锚点残留（`[[1年有效期]]` 等）→ 去掉双方括号，还原为纯文本
判定复用 kb_lint.py 的同一套 scan_links / residual_reason / check_dead_links，不另起口径。

用法：
  python3 05_运转/自动化/scripts/kb_deadlink_fix.py            # 干跑：只统计
  python3 05_运转/自动化/scripts/kb_deadlink_fix.py --apply    # 写回并输出明细 CSV
  python3 05_运转/自动化/scripts/kb_deadlink_fix.py --apply --log <csv>
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
VAULT = HERE.parents[2]
spec = importlib.util.spec_from_file_location("kb_lint", HERE / "kb_lint.py")
kb = importlib.util.module_from_spec(spec)
sys.modules["kb_lint"] = kb
spec.loader.exec_module(kb)

WIKI_TOKEN = re.compile(r"(!?)\[\[([^\[\]\n]{1,120})\]\]")


def split_fm_raw(text):
    m = kb.FM_RE.match(text)
    if not m:
        return "", text
    return text[:m.end()], text[m.end():]


def fix_line(line, dead_targets):
    """返回 (新行, 替换列表[(kind, old, new)])"""
    changes = []
    out = line
    for tok in WIKI_TOKEN.finditer(line):
        bang, raw = tok.group(1), tok.group(2)
        target = kb.clean_link_target(raw)
        if target is None or target not in dead_targets:
            continue
        if kb.residual_reason(target, line, tok.end()) is not None:
            continue
        alias = raw.split("|", 1)[1].strip() if "|" in raw else ""
        display = alias or target
        if bang == "!":
            new = f"{display}（附件未入库）"
            kind = "attachment"
        else:
            new = display
            kind = "highlight"
        changes.append((kind, tok.group(0), new))
        out = out.replace(tok.group(0), new, 1)
    return out, changes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--log", default=str(VAULT / "05_运转/自动化/reports/v2.0-2026-12-25/死链修复明细.csv"))
    args = ap.parse_args()

    all_links, intent, residuals = kb.scan_links()
    stems, names = kb.build_target_index()
    dead = kb.check_dead_links(intent, stems, names)
    by_file = {}
    for rel, no, target in dead:
        by_file.setdefault(rel, {}).setdefault(no, set()).add(target)

    total_att = total_hl = 0
    rows = []
    for rel, lines_map in sorted(by_file.items()):
        p = VAULT / rel
        text = p.read_text(encoding="utf-8", errors="ignore")
        fm_raw, body = split_fm_raw(text)
        body_lines = body.split("\n")
        for no, targets in lines_map.items():
            # kb_lint 的 no 是 frontmatter 之后的 body 行号（1 起）
            i = no - 1
            if i < 0 or i >= len(body_lines):
                continue
            new_line, changes = fix_line(body_lines[i], targets)
            if not changes:
                continue
            body_lines[i] = new_line
            for kind, old, new in changes:
                rows.append({"file": rel, "line": no, "kind": kind, "old": old, "new": new})
                if kind == "attachment":
                    total_att += 1
                else:
                    total_hl += 1
        if args.apply and rows:
            new_text = fm_raw + "\n".join(body_lines)
            if new_text != text:
                p.write_text(new_text, encoding="utf-8")
    print(f"dead={len(dead)} files={len(by_file)} fix_attachment={total_att} fix_highlight={total_hl} apply={args.apply}")
    if args.apply:
        os.makedirs(os.path.dirname(args.log), exist_ok=True)
        with open(args.log, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["file", "line", "kind", "old", "new"])
            w.writeheader()
            w.writerows(rows)
        print("log ->", args.log)


if __name__ == "__main__":
    main()
