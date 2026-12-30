#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给 03_知识/ 下缺少 frontmatter 的笔记补标准元数据。

补的字段：title / domain / status / source / created / updated / tags
规则：
- 已有 frontmatter 的一律跳过，不覆盖人工数据
- source 只从正文前 30 行里抓真实 URL，抓不到留空
- status 默认 待整理，不假装已整理
用法：python3 kb_frontmatter.py [--apply]
"""
import re
import sys
from datetime import datetime
from pathlib import Path

VAULT = Path(__file__).resolve().parents[3]
KNOW = VAULT / "03_知识"
APPLY = "--apply" in sys.argv

URL_RE = re.compile(r"https?://[^\s\)\]\"'>]+")
SKIP = {"99_归档", ".obsidian", ".git"}


def h1_of(text):
    for line in text.splitlines()[:20]:
        m = re.match(r"^#\s+(.+?)\s*$", line)
        if m:
            return m.group(1).strip()
    m = re.search(r"^title:\s*(.+)$", text, re.M)
    return m.group(1).strip().strip("\"'") if m else ""


def source_of(text):
    for line in text.splitlines()[:30]:
        if re.match(r"^\s*(URL|Source|来源|原文)\s*[:：]", line, re.I):
            m = URL_RE.search(line)
            if m:
                return m.group(0)
    m = URL_RE.search("\n".join(text.splitlines()[:30]))
    return m.group(0) if m else ""


def main():
    added = skipped = 0
    for p in sorted(KNOW.rglob("*.md")):
        rel = p.relative_to(VAULT)
        if any(part in SKIP for part in rel.parts):
            continue
        raw = p.read_text(encoding="utf-8-sig", errors="ignore")
        if raw.lstrip().startswith("---"):
            skipped += 1
            continue
        text = raw.lstrip()
        domain = rel.parts[1] if len(rel.parts) > 2 else "待分类"
        title = (h1_of(text) or p.stem).replace("\n", " ").strip()
        title = re.sub(r'\s+', " ", title)[:120]
        src = source_of(text)
        day = datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d")
        fm = ["---", f'title: "{title}"', f"domain: {domain}", "status: 待整理"]
        if src:
            fm.append(f'source: "{src}"')
        fm += [f"created: {day}", f"updated: {day}", "tags:", f"  - {domain}", "---", ""]
        body = "\n".join(fm) + ("\n" + text.lstrip("\n") if text else "")
        if APPLY:
            p.write_text(body, encoding="utf-8")
        added += 1
    print(f"{'已写入' if APPLY else '待写入'}: {added} 篇 | 已跳过(有 frontmatter): {skipped} 篇")


if __name__ == "__main__":
    main()
