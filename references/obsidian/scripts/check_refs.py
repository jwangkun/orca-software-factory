#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_refs.py — 真库 v2.0 链接检查（只读；零第三方依赖）

查两类链接：
  1) 全库 wikilink（`[[短名]]`）：与 kb_lint.py 同一套「导出残留」过滤规则（模板/占位/纯 token/配置行等不算链接），
     目标必须存在于库内（含 99_归档、05_运转、06_出口）。扫描不含 99_归档、02_方法/模板 与插件目录。
  2) 导航 / 系统文档里的 Markdown 相对链接：根目录三件套、00_底座/、01_输入/选题库/、02_方法/（不含模板）、
     05_运转/、06_出口/、03_知识/_索引.md。目标必须存在（相对文件目录或 vault 根）。

不查：99_归档（只读证据链）、既有剪藏正文里 Notion 导出的 %-编码相对链接（历史残留，规则已声明不沿用；
      见 05_运转/自动化/scripts/README.md）。单独计数报告，不计入失败。

用法：python3 05_运转/自动化/scripts/check_refs.py [--root <vault>] [--quiet]
退出码：0 = 0 broken；1 = 有 broken。
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from urllib.parse import unquote

WALK_SKIP_TOP = {".git", ".obsidian", ".stfolder", "__pycache__", ".trash",
                 ".smtcmp_chat_histories", ".smtcmp_json_db", ".story-maps"}
WIKI_SKIP_TOP = {".git", ".obsidian", ".stfolder", "__pycache__", ".trash",
                 ".smtcmp_chat_histories", ".smtcmp_json_db", ".story-maps", "99_归档"}

FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`[^`\n]{0,200}`")
COMMENT_RE = re.compile(r"%%.*?%%")
WIKILINK_RE = re.compile(r"\[\[([^\[\]\n]{1,120})\]\]")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FM_RE = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", re.S)

ATTACH_EXT = (
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".png", ".jpg",
    ".jpeg", ".gif", ".svg", ".webp", ".m4a", ".mp3", ".wav", ".webm", ".mp4",
    ".mov", ".zip", ".tar", ".gz", ".canvas", ".base", ".excalidraw",
    ".epub", ".json", ".plist", ".py",
)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
SENTENCE_PUNCT_RE = re.compile(r"[，。；、：！？]")
COUNT_MARK_RE = re.compile(r"\d+个$")
PLACEHOLDER_TARGETS = {"旧笔记", "新笔记", "短名", "链接", "标题", "文件名", "笔记", "笔记名",
                       "页面名", "目标笔记", "相关笔记", "待补"}

SCOPED_PREFIXES = ("00_底座/", "01_输入/选题库/", "02_方法/", "05_运转/", "06_出口/")


def walk_md(root, skip_top):
    out = []
    for dp, dn, fn in os.walk(root):
        rel = os.path.relpath(dp, root).replace(os.sep, "/")
        if rel == ".":
            rel = ""
            dn[:] = [d for d in dn if d not in skip_top]
        else:
            dn[:] = [d for d in dn if d not in ("__pycache__",)]
        for f in fn:
            if f.endswith(".md"):
                out.append((rel + "/" + f).lstrip("/"))
    return sorted(out)


def read(path):
    try:
        return open(path, encoding="utf-8", errors="ignore").read()
    except OSError:
        return ""


def split_fm(text):
    m = FM_RE.match(text)
    return text[m.end():] if m else text


def clean_target(raw):
    target = raw.split("|", 1)[0]
    target = target.split("#", 1)[0].split("^", 1)[0].strip()
    target = re.sub(r"\.md$", "", target, flags=re.I)
    if target.startswith("./"):
        target = target[2:]
    if not target or len(target) > 120:
        return None
    if any(ch in target for ch in "$`\\<>{}[]"):
        return None
    if target[0] in "-!=:+*?&|/\"'":
        return None
    for bad in (" -lt ", " -ge ", " -gt ", "==", "=~", ":blank", "include", "pragma", "${"):
        if bad in target:
            return None
    if re.search(r"\s{2,}", target):
        return None
    return target


def residual_reason(target, line, match_end):
    if line[match_end:match_end + 2] == "](":
        return "链接文字里的双括号"
    if target in PLACEHOLDER_TARGETS:
        return "模板占位符"
    if not (CJK_RE.search(target) or re.search(r"\s", target) or target.lower().endswith(ATTACH_EXT)):
        return "纯英文/数字 token"
    if "=" in line or "￼" in line or "]#" in line or "[root@" in line:
        return "配置行/终端回显"
    if CJK_RE.search(target) and SENTENCE_PUNCT_RE.search(target):
        return "句子高亮残留"
    if COUNT_MARK_RE.search(target):
        return "计数标注"
    return None


def body_lines(body):
    in_fence = False
    fence_mark = ""
    for no, line in enumerate(body.splitlines(), 1):
        m = FENCE_RE.match(line)
        if m:
            mark = m.group(1)[0]
            if not in_fence:
                in_fence, fence_mark = True, mark
            elif mark == fence_mark:
                in_fence = False
            continue
        if in_fence:
            continue
        cleaned = COMMENT_RE.sub("", line)
        cleaned = INLINE_CODE_RE.sub("", cleaned)
        yield no, cleaned


def build_index(root):
    stems, names = {}, {}
    for dp, dn, fn in os.walk(root):
        rel = os.path.relpath(dp, root).replace(os.sep, "/")
        if rel == ".":
            dn[:] = [d for d in dn if d not in (".git", ".obsidian", ".trash", "__pycache__",
                                                 ".smtcmp_chat_histories", ".smtcmp_json_db", ".story-maps")]
        else:
            dn[:] = [d for d in dn if d not in ("__pycache__",)]
        for f in fn:
            stems.setdefault(os.path.splitext(f)[0].strip().lower(), 1)
            names.setdefault(f.strip().lower(), 1)
    return stems, names


def is_scoped(rel):
    if rel in ("AGENTS.md", "CLAUDE.md", "HOME.md"):
        return True
    if rel.startswith("02_方法/模板/"):
        return False
    # 生成物豁免：bootstrap 快照的内嵌链接按其来源目录（00_底座/记忆工厂/ 等）解析；知识索引由 kb_index.py 生成
    if rel.startswith("00_底座/分发/") or rel == "06_出口/索引/知识索引.md":
        return False
    return rel.startswith(SCOPED_PREFIXES) or rel == "03_知识/_索引.md"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    stems, names = build_index(root)

    md_scan = walk_md(root, WIKI_SKIP_TOP)
    wiki_checked = 0
    wiki_broken = []
    for rel in md_scan:
        if "模板" in rel.split("/"):
            continue
        txt = split_fm(read(os.path.join(root, rel)))
        for no, line in body_lines(txt):
            for m in WIKILINK_RE.finditer(line):
                target = clean_target(m.group(1))
                if target is None:
                    continue
                if residual_reason(target, line, m.end()) is not None:
                    continue
                wiki_checked += 1
                key = target.rsplit("/", 1)[-1].strip().lower()
                if key in stems or target.strip().lower() in names:
                    continue
                wiki_broken.append((rel, target))

    md_checked = 0
    md_broken = []
    legacy_percent = 0
    for rel in md_scan:
        if not is_scoped(rel):
            continue
        txt = split_fm(read(os.path.join(root, rel)))
        for no, line in body_lines(txt):
            for m in MD_LINK_RE.finditer(line):
                tgt = m.group(1).strip()
                if tgt.startswith(("http://", "https://", "mailto:", "tel:", "#", "obsidian://", "about:")):
                    continue
                if "{{" in tgt or not tgt:
                    continue
                md_checked += 1
                raw = tgt.split("#", 1)[0].strip()
                if "%" in raw:
                    legacy_percent += 1
                t0 = unquote(raw).replace("%20", " ")
                if not t0:
                    continue
                base = os.path.dirname(rel)
                if t0.startswith("/"):
                    cands = [t0.lstrip("/")]
                else:
                    cands = [os.path.normpath(os.path.join(base, t0)).replace(os.sep, "/"),
                             os.path.normpath(os.path.join(base, t0 + ".md")).replace(os.sep, "/")]
                if any(os.path.exists(os.path.join(root, c)) for c in cands):
                    continue
                md_broken.append((rel, tgt))

    print(f"check_refs: md_scanned={len(md_scan)} wikilinks_intent={wiki_checked} wikilinks_broken={len(wiki_broken)} | "
          f"scoped_md_links={md_checked} md_links_broken={len(md_broken)} | legacy_percent_links={legacy_percent}")
    if not args.quiet:
        for rel, t in wiki_broken[:30]:
            print(f"  [wikilink] {rel} -> [[{t}]]")
        for rel, t in md_broken[:30]:
            print(f"  [md-link]  {rel} -> {t}")
    return 1 if (wiki_broken or md_broken) else 0


if __name__ == "__main__":
    sys.exit(main())
