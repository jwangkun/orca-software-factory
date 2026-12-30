#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成知识索引：03_知识/**  →  06_出口/索引/知识索引.md

输出结构：域 → 主题（子目录）→ 文件链接。
- 链接优先用 [[文件名]]；全库重名时自动退化为带路径的 [[03_知识/域/主题/文件名|标题]]
- 只读 03_知识，不修改任何笔记；跳过 `.`/`_` 前缀系统页（v2.0）
- 默认写 06_出口/索引/知识索引.md；用 --out /tmp/kbindex.md 可在别处试跑

用法：
    python3 05_运转/自动化/scripts/kb_index.py
    python3 05_运转/自动化/scripts/kb_index.py --out /tmp/kbindex.md
    python3 05_运转/自动化/scripts/kb_index.py --domain 人工智能
    python3 05_运转/自动化/scripts/kb_index.py --domain 人工智能,数据库 --out /tmp/kbindex.md

依赖：Python 3.9+ 标准库，无第三方包。
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

VAULT = Path(__file__).resolve().parents[3]
KNOW = VAULT / "03_知识"
DEFAULT_OUT = VAULT / "06_出口" / "索引" / "知识索引.md"
SKIP_DIRS = {".git", ".obsidian", ".trash", "node_modules", "__pycache__", "99_归档"}
FM_RE = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", re.S)


def read_text(path: Path) -> str | None:
    """扫描时可能有其他进程在搬文件，读不到就跳过。"""
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None


def parse_meta(text: str) -> dict[str, str]:
    m = FM_RE.match(text)
    if not m:
        return {}
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith(("#", "-")):
            continue
        if line[0] in " \t" or ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith(("[", "{", "|", ">")):
            continue
        meta[key.strip().lower()] = value.strip("\"'")
    return meta


def first_heading(text: str) -> str:
    for line in text.splitlines()[:40]:
        s = line.strip()
        if s.startswith("# ") and len(s) > 2:
            return s[2:].strip().strip("#").strip()
    return ""


def collect(domain_filter: set[str] | None):
    notes = []
    for p in KNOW.rglob("*.md"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.name.startswith("."):
            continue
        if p.name.startswith("_"):  # v2.0：跳过 03_知识/_索引.md 等系统页，只索引知识笔记
            continue
        try:
            if not p.is_file():
                continue
        except OSError:
            continue
        text = read_text(p)
        if text is None:
            continue
        relp = p.relative_to(KNOW)
        parts = relp.parts
        domain = parts[0] if len(parts) > 1 else "（未分域）"
        if domain_filter and domain not in domain_filter:
            continue
        topic = " / ".join(parts[1:-1]) if len(parts) > 2 else ""
        meta = parse_meta(text)
        title = meta.get("title") or first_heading(text) or p.stem
        notes.append({
            "path": p,
            "rel": str(relp.with_suffix("")),
            "domain": domain,
            "topic": topic or "（未分主题）",
            "title": title,
            "stem": p.stem,
        })
    return notes


def build_links(notes: list[dict]) -> dict[str, str]:
    """文件名唯一时用短链；重名时用带路径链接，避免点错。

    标题或文件名里出现 [ ] | 时 wikilink 会被截断，改用 Markdown 链接，
    Obsidian 同样能打开（尖括号允许路径里有空格）。
    """
    stem_count = Counter(n["stem"].lower() for n in notes)
    links = {}
    for n in notes:
        title = n["title"].replace("\n", " ").strip() or n["stem"]
        safe_title = title.replace("|", "／").replace("[", "［").replace("]", "］")
        if any(ch in (title + n["stem"]) for ch in "[]|"):
            encoded = n["rel"].replace("[", "%5B").replace("]", "%5D").replace("|", "%7C")
            links[str(n["path"])] = f"[{safe_title}](<03_知识/{encoded}.md>)"
        elif stem_count[n["stem"].lower()] == 1:
            links[str(n["path"])] = (f"[[{n['stem']}|{safe_title}]]"
                                     if safe_title != n["stem"] else f"[[{n['stem']}]]")
        else:
            safe_path_title = title.replace("|", "／")
            links[str(n["path"])] = f"[[03_知识/{n['rel']}|{safe_path_title}]]"
    return links


def render(notes: list[dict], links: dict[str, str], domains_requested: set[str] | None) -> str:
    by_domain: dict[str, dict[str, list[dict]]] = {}
    for n in notes:
        by_domain.setdefault(n["domain"], {}).setdefault(n["topic"], []).append(n)

    def domain_key(d):
        return (-len(by_domain[d]), d)

    total_topics = sum(len(t) for t in by_domain.values())
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    scope = "全部域" if not domains_requested else "、".join(sorted(domains_requested))

    lines = [
        "# 知识索引",
        "",
        f"> 由 `05_运转/自动化/scripts/kb_index.py` 于 {now} 自动生成，覆盖 {scope}："
        f"{len(by_domain)} 个域 / {total_topics} 个主题 / {len(notes)} 篇笔记。",
        "> 手改会在下次重建时被覆盖。重建：`python3 05_运转/自动化/scripts/kb_index.py`",
        "> 健康度看体检报告：`05_运转/自动化/reports/lint-*.md`",
        "",
        "## 域总览",
        "",
        "| 域 | 篇数 | 主题数 |",
        "| --- | ---: | ---: |",
    ]
    for d in sorted(by_domain, key=domain_key):
        lines.append(f"| {d} | {sum(len(v) for v in by_domain[d].values())} | {len(by_domain[d])} |")
    lines.append(f"| **合计** | **{len(notes)}** | **{total_topics}** |")
    lines.append("")

    for d in sorted(by_domain, key=domain_key):
        dcount = sum(len(v) for v in by_domain[d].values())
        lines += [f"## {d}（{dcount} 篇）", ""]
        for topic in sorted(by_domain[d], key=lambda t: (-len(by_domain[d][t]), t)):
            items = by_domain[d][topic]
            if topic == "（未分主题）":
                lines.append(f"### 未分主题（{len(items)} 篇）")
            else:
                lines.append(f"### {topic}（{len(items)} 篇）")
            lines.append("")
            for n in sorted(items, key=lambda x: x["title"].casefold()):
                lines.append(f"- {links[str(n['path'])]}")
            lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("索引只负责导航，不代表笔记内容正确；重复标题、缺来源、过时笔记见体检报告。")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 03_知识 索引")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="输出路径，默认 06_出口/索引/知识索引.md")
    parser.add_argument("--domain", default="", help="只索引指定域，多个用逗号分隔，如 人工智能,数据库")
    args = parser.parse_args()

    if not KNOW.is_dir():
        print(f"找不到知识目录：{KNOW}", file=sys.stderr)
        return 1

    domains = {d.strip() for d in args.domain.split(",") if d.strip()} or None
    notes = collect(domains)
    if not notes:
        print("没有可索引的笔记（检查 --domain 或 03_知识 是否为空）", file=sys.stderr)
        return 1

    links = build_links(notes)
    report = render(notes, links, domains)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")

    domain_count = len({n["domain"] for n in notes})
    topic_count = len({(n["domain"], n["topic"]) for n in notes})
    print(f"已生成索引：{out}")
    print(f"域 {domain_count} 个 / 主题 {topic_count} 个 / 笔记 {len(notes)} 篇 / "
          f"字节 {len(report.encode('utf-8'))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
