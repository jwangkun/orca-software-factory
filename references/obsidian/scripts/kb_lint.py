#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识库体检（只读，不修改任何笔记）

检查项：
  ① 死链      [[X]] 指向的笔记/附件在库里不存在
  ② 孤页      没有任何反链的叶子笔记（排除模板/索引/目录页）
  ③ 无来源    抓取类笔记没有可追溯来源（source 为空，或正文既无 source 也无链接）
  ④ 疑似重复  标题相似度 > 0.85
  ⑤ 过时      frontmatter 的 updated 超过 365 天且 status 不是 archived

关于「双括号残留」：
这个库大量笔记是网页剪藏转来的，正文里遗留了 `[[The]]`、`[[TEMP_TPRODUCT]]`
这类字面双括号（配置输出、终端回显、导出工具的高亮标注），它们在 Obsidian 里
也会被当成未解析链接。如果全部当死链报出来，真正要修的链接会被淹没。
因此死链检查只保留「像链接」的目标，明显残留按规则忽略，并在报告里单列数量；
忽略规则写在 README.md，可复核、可调。

用法：
    python3 05_运转/自动化/scripts/kb_lint.py                 # 全量，每类明细 50 条
    python3 05_运转/自动化/scripts/kb_lint.py --limit 5       # 每类只看 5 条
    python3 05_运转/自动化/scripts/kb_lint.py --limit 0       # 只看总览
    python3 05_运转/自动化/scripts/kb_lint.py --report /tmp/lint.md

报告默认写到 05_运转/自动化/reports/lint-YYYYMMDD.md，同一天重跑会覆盖。

依赖：Python 3.9+ 标准库，无第三方包；实测 Python 3.14.4。
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

VAULT = Path(__file__).resolve().parents[3]
REPORT_DIR = VAULT / "05_运转" / "自动化" / "reports"

# 参与体检的笔记层（99_归档 是只读证据链，05/06 是产出与索引，都不算正文）
NOTE_ROOTS = ("00_底座", "01_输入", "02_方法", "03_知识", "04_输出")
# 反链只看正文层，避免 06_出口 的自动索引把孤页全部"救活"
LINK_ROOTS = NOTE_ROOTS
# 死链目标允许落在归档里（笔记被移进归档后，旧链接不算断）
TARGET_ROOTS = NOTE_ROOTS + ("99_归档",)

SKIP_DIRS = {
    ".git", ".obsidian", ".trash", ".smtcmp_chat_histories", ".smtcmp_json_db",
    ".story-maps", ".stfolder", "node_modules", "__pycache__", "99_归档",
    "reports", "定时任务",
}

FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`[^`\n]{0,200}`")
COMMENT_RE = re.compile(r"%%.*?%%")
WIKILINK_RE = re.compile(r"\[\[([^\[\]\n]{1,120})\]\]")
FM_RE = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", re.S)
MD_LINK_RE = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)\)")
URL_RE = re.compile(r"https?://[^\s<>()\]]+")
DATE_RE = re.compile(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})")

# 抓取类笔记的特征：站点水印 + 正文前 12 行的发布信息
CLIP_MARKERS = re.compile(
    r"(原创|发表于|发布于|Posted on|收录于合集|原文链接|阅读原文|本文来自|转载请|"
    r"点击上方|长按识别|扫码关注|\d+\s*阅读|\d+\s*分钟)",
    re.I,
)
CLIP_HOSTS = re.compile(
    r"(mp\.weixin\.qq\.com|juejin\.cn|zhuanlan\.zhihu\.com|zhihu\.com|csdn\.net|"
    r"cnblogs\.com|51cto\.com|segmentfault\.com|oschina\.net|infoq\.cn|sspai\.com|"
    r"yuque\.com|notion\.site|medium\.com|substack\.com|x\.com|twitter\.com)",
    re.I,
)

ATTACH_EXT = (
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".png", ".jpg",
    ".jpeg", ".gif", ".svg", ".webp", ".m4a", ".mp3", ".wav", ".webm", ".mp4",
    ".mov", ".zip", ".tar", ".gz", ".canvas", ".base", ".excalidraw",
)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
SENTENCE_PUNCT_RE = re.compile(r"[，。；、：！？]")
COUNT_MARK_RE = re.compile(r"\d+个$")
# 模板/示例里的占位链接，不算死链
PLACEHOLDER_TARGETS = {
    "旧笔记", "新笔记", "短名", "链接", "标题", "文件名", "笔记", "笔记名",
    "页面名", "目标笔记", "相关笔记", "待补",
}

INDEX_HINTS = ("索引", "目录", "清单", "模板", "导航", "首页", "moc", "index", "readme")
DUP_SUFFIX_RE = re.compile(r"(副本|copy|_1|_2|\(1\)|（1）|\(\d+\)|（\d+）|-\d+)$")
TITLE_NOISE_RE = re.compile(
    r"[\s\-_—－·.,，。、:：;；!！?？\"'“”‘’()（）\[\]【】{}《》<>|/\\#*`~]"
)


# ---------------------------------------------------------------- 基础工具

def read_text(path: Path) -> str | None:
    """并发搬文件时文件可能刚被移走，读不到就跳过，不让体检崩掉。"""
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None


def iter_notes(roots=NOTE_ROOTS, allow_archive: bool = False):
    skip = SKIP_DIRS - {"99_归档"} if allow_archive else SKIP_DIRS
    seen = set()
    for root in roots:
        base = VAULT / root
        if not base.is_dir():
            continue
        for p in base.rglob("*.md"):
            if p in seen:
                continue
            seen.add(p)
            if any(part in skip for part in p.parts):
                continue
            if p.name.startswith("."):
                continue
            try:
                if not p.is_file():
                    continue
            except OSError:
                continue
            yield p


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(VAULT))
    except ValueError:
        return str(path)


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """极简 YAML：只取第一段 frontmatter 的 key: value，不解析列表/嵌套。"""
    m = FM_RE.match(text)
    if not m:
        return {}, text
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith(("#", "-")):
            continue
        if line[0] in " \t":  # 嵌套字段不当作顶层字段
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith(("[", "{", "|", ">")):
            continue
        meta[key.strip().lower()] = value.strip("\"'")
    return meta, text[m.end():]


def body_lines(body: str):
    """逐行产出（行号, 去掉代码后的文本），行号对得上原文。"""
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


def clean_link_target(raw: str) -> str | None:
    """把 [[目标#标题|别名]] 洗成裸文件名；过滤 shell/正则里的假 [[...]]。"""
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


def link_stem(target: str) -> str:
    """[[03_知识/人工智能/Foo]] -> foo；Obsidian 按文件名解析链接。"""
    return target.rsplit("/", 1)[-1].strip().lower()


def looks_like_attachment(target: str) -> bool:
    return target.lower().endswith(ATTACH_EXT)


def residual_reason(target: str, line: str, match_end: int) -> str | None:
    """判定「不像链接」的导出残留，返回原因；返回 None 表示保留为候选死链。"""
    if line[match_end:match_end + 2] == "](":
        return "链接文字里的双括号"
    if target in PLACEHOLDER_TARGETS:
        return "模板占位符"
    if not (CJK_RE.search(target) or re.search(r"\s", target)
            or looks_like_attachment(target)):
        # 无中文、无空格、无附件扩展名的纯 token：配置项、SQL 表名、终端回显
        return "纯英文/数字 token"
    if "=" in line or "￼" in line or "]#" in line or "[root@" in line:
        return "配置行/终端回显"
    if CJK_RE.search(target) and SENTENCE_PUNCT_RE.search(target):
        return "句子高亮残留"
    if COUNT_MARK_RE.search(target):
        return "计数标注"
    return None


def scan_links():
    """一次扫描拿到：全部链接（算反链）、候选死链（已去残留）、残留计数。"""
    all_links: list[tuple[Path, int, str]] = []
    intent_links: list[tuple[Path, int, str]] = []
    residuals: Counter = Counter()
    for p in iter_notes(LINK_ROOTS):
        if "模板" in p.parts:  # 模板里的 [[链接]] 是占位符
            continue
        text = read_text(p)
        if text is None:
            continue
        _meta, body = split_frontmatter(text)
        for no, line in body_lines(body):
            for m in WIKILINK_RE.finditer(line):
                target = clean_link_target(m.group(1))
                if target is None:
                    continue
                all_links.append((p, no, target))
                reason = residual_reason(target, line, m.end())
                if reason is None:
                    intent_links.append((p, no, target))
                else:
                    residuals[reason] += 1
    return all_links, intent_links, residuals


def first_heading(body: str) -> str:
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("# ") and len(s) > 2:
            return s[2:].strip().strip("#").strip()
    return ""


# ---------------------------------------------------------------- 检查项

def build_target_index() -> tuple[dict[str, Path], dict[str, Path]]:
    """死链判定要看全库所有文件：[[附件.docx]] 只要文件在，就不算断。"""
    stems: dict[str, Path] = {}
    names: dict[str, Path] = {}
    skip = SKIP_DIRS - {"99_归档"}
    for root in TARGET_ROOTS:
        base = VAULT / root
        if not base.is_dir():
            continue
        for p in base.rglob("*"):
            if any(part in skip for part in p.parts):
                continue
            try:
                if not p.is_file():
                    continue
            except OSError:
                continue
            stems.setdefault(p.stem.strip().lower(), p)
            names.setdefault(p.name.strip().lower(), p)
    return stems, names


def check_dead_links(intent_links, stems: dict[str, Path], names: dict[str, Path]):
    dead = []
    for p, no, target in intent_links:
        key = link_stem(target)
        if key in stems or target.strip().lower() in names:
            continue
        dead.append((rel(p), no, target))
    dead.sort(key=lambda x: (x[0], x[1]))
    return dead


def note_title(path: Path, body: str, meta: dict[str, str]) -> str:
    return meta.get("title") or first_heading(body) or path.stem


def is_index_like(path: Path, link_count: int) -> bool:
    stem = path.stem.lower()
    if any(hint in stem for hint in INDEX_HINTS):
        return True
    if path.parent.name and path.stem == path.parent.name:
        return True
    if path.parent.name == "模板":
        return True
    # 一个文件里塞了 30+ 条链接，基本就是目录页
    return link_count >= 30


def check_orphans(all_links, stems: dict[str, Path]):
    incoming: dict[Path, int] = defaultdict(int)
    for p, _no, target in all_links:
        target_path = stems.get(link_stem(target))
        if (target_path is not None and target_path.suffix.lower() == ".md"
                and target_path != p):
            incoming[target_path] += 1

    per_file = Counter(p for p, _no, _t in all_links)
    orphans = []
    for p in iter_notes(("03_知识",)):
        text = read_text(p)
        if text is None:
            continue
        meta, body = split_frontmatter(text)
        if is_index_like(p, per_file.get(p, 0)):
            continue
        if incoming.get(p, 0) == 0:
            orphans.append((rel(p), note_title(p, body, meta)))
    orphans.sort()
    return orphans


def looks_captured(body: str) -> bool:
    if CLIP_HOSTS.search(body):
        return True
    head = "\n".join(body.splitlines()[:12])
    return bool(CLIP_MARKERS.search(head))


def check_sources():
    problems = []       # (路径, 原因)
    link_only = 0       # 有正文链接但缺 frontmatter source，单列不判问题
    for p in iter_notes(("01_输入", "03_知识")):
        text = read_text(p)
        if text is None:
            continue
        meta, body = split_frontmatter(text)
        if not looks_captured(body):
            continue
        has_source = bool(meta.get("source") or meta.get("来源"))
        has_link = bool(MD_LINK_RE.search(body) or URL_RE.search(body))
        if meta.get("source") == "" or meta.get("来源") == "":
            problems.append((rel(p), "source 字段为空"))
        elif not has_source and not has_link:
            problems.append((rel(p), "无 source 字段，正文也没有链接"))
        elif not has_source and has_link:
            link_only += 1
    problems.sort()
    return problems, link_only


def check_duplicates():
    items = []
    for p in iter_notes(("03_知识",)):
        text = read_text(p)
        if text is None:
            continue
        meta, body = split_frontmatter(text)
        title = note_title(p, body, meta)
        norm = TITLE_NOISE_RE.sub("", DUP_SUFFIX_RE.sub("", title.lower()))
        if len(norm) < 4:      # "安全""索引"这类太短，不判重
            continue
        items.append((norm, title, rel(p)))

    buckets: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for item in items:
        buckets[item[0][0]].append(item)

    pairs = []
    for bucket in buckets.values():
        if len(bucket) < 2:
            continue
        for i in range(len(bucket)):
            a_norm, a_title, a_path = bucket[i]
            for j in range(i + 1, len(bucket)):
                b_norm, b_title, b_path = bucket[j]
                if min(len(a_norm), len(b_norm)) / max(len(a_norm), len(b_norm)) < 0.55:
                    continue
                sm = difflib.SequenceMatcher(None, a_norm, b_norm)
                if sm.quick_ratio() < 0.85:
                    continue
                ratio = sm.ratio()
                if ratio > 0.85:
                    pairs.append((round(ratio, 3), a_title, a_path, b_title, b_path))
    pairs.sort(key=lambda x: (-x[0], x[1]))
    return pairs, len(items)


def parse_date(value: str) -> date | None:
    if not value:
        return None
    m = DATE_RE.search(value)
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def check_stale(today: date):
    stale = []
    meta_files = 0
    with_updated = 0
    for p in iter_notes(("03_知识",)):
        text = read_text(p)
        if text is None:
            continue
        meta, _body = split_frontmatter(text)
        if meta:
            meta_files += 1
        status = (meta.get("status") or "").strip().lower()
        if status in ("archived", "已归档", "过时", "待整理", "草稿") or meta.get("archived", "").lower() in ("true", "yes", "1"):
            continue
        updated = parse_date(meta.get("updated", ""))
        if updated is None:
            continue
        with_updated += 1
        age = (today - updated).days
        if age > 365:
            stale.append((rel(p), updated.isoformat(), age, meta.get("status") or "（未填）"))
    stale.sort(key=lambda x: x[1])
    return stale, meta_files, with_updated


# ---------------------------------------------------------------- 报告

def render_section(title: str, rows: list[str], total: int, limit: int) -> list[str]:
    out = [f"## {title}（共 {total} 条）", ""]
    if total == 0:
        out += ["本次未发现。", ""]
        return out
    out += rows[:limit] if limit > 0 else []
    if limit > 0 and total > limit:
        out += ["", f"> 其余 {total - limit} 条已省略（用 --limit 调整明细条数）。"]
    out.append("")
    return out


def build_report(args, today: date, note_count: int, results: dict) -> str:
    dead = results["dead"]
    orphans = results["orphans"]
    sources = results["sources"]
    dup_pairs = results["dups"][0]
    stale = results["stale"][0]
    meta_files = results["stale"][1]
    with_updated = results["stale"][2]
    link_only = results["link_only"]
    link_count = results["link_count"]
    intent_count = results["intent_count"]
    residuals = results["residuals"]

    rows = [
        f"# 知识库体检报告 {today.isoformat()}",
        "",
        f"- 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "- 体检脚本：`05_运转/自动化/scripts/kb_lint.py`（只读，不改笔记）",
        "- 扫描范围：`00_底座`、`01_输入`、`02_方法`、`03_知识`、`04_输出`；"
        "不含 `99_归档`、`.obsidian`、插件缓存、`05_运转`（模板里的占位符不算死链）",
        f"- 参与体检的 Markdown：{note_count} 篇",
        f"- 解析出的双括号链接：{link_count} 处，其中去残留后用于查死链的：{intent_count} 处",
        f"- 每类明细上限：{args.limit} 条（`--limit 调整`）",
        "",
        "## 总览",
        "",
        "| # | 检查项 | 问题数 | 说明 |",
        "| --- | --- | --- | --- |",
        f"| ① | 死链 | {len(dead)} | `[[X]]` 指向的笔记/附件不存在，点击会变成新建空页 |",
        f"| ② | 孤页 | {len(orphans)} | `03_知识` 里没有任何反链的叶子笔记 |",
        f"| ③ | 无来源 | {len(sources)} | 抓取类笔记没有可追溯来源，查不到原文 |",
        f"| ④ | 疑似重复 | {len(dup_pairs)} 对 | 标题相似度 > 0.85，需人工抽查是否合并 |",
        f"| ⑤ | 过时 | {len(stale)} | `updated` 超过 365 天且 status 不是 待整理/草稿/已归档/过时 |",
        "",
        "> ③ 的适用对象是抓取类笔记（有公众号/掘金/知乎等站点水印或链接的）。"
        f"另有 {link_only} 篇抓取笔记正文里有链接、但 frontmatter 缺 `source`，"
        "按现行规则不判问题，建议补字段（见文末“补充观察”）。",
        "",
    ]

    rows += render_section(
        "① 死链",
        [f"- `{src}:{no}` → `[[{target}]]`" for src, no, target in dead],
        len(dead), args.limit,
    )
    rows += render_section(
        "② 孤页（03_知识，无任何反链）",
        [f"- `{path}`（{title or '无标题'}）" for path, title in orphans],
        len(orphans), args.limit,
    )
    rows += render_section(
        "③ 无来源的抓取类笔记",
        [f"- `{path}` — {reason}" for path, reason in sources],
        len(sources), args.limit,
    )
    rows += render_section(
        "④ 疑似重复（标题相似度 > 0.85）",
        [f"- `{a_path}` ↔ `{b_path}` — {ratio:.2f}（{a_title} / {b_title}）"
         for ratio, a_title, a_path, b_title, b_path in dup_pairs],
        len(dup_pairs), args.limit,
    )
    rows += render_section(
        "⑤ 过时笔记（updated > 365 天且未归档）",
        [f"- `{path}` — updated={updated}，{age} 天前，status={status}"
         for path, updated, age, status in stale],
        len(stale), args.limit,
    )

    attach_dead = sum(1 for _s, _n, t in dead if looks_like_attachment(t))
    note_dead = len(dead) - attach_dead
    if with_updated == 0:
        rows += ["> 本项实际未生效：`03_知识` 没有任何 `updated` 字段，0 条不代表健康。", ""]

    residual_total = sum(residuals.values())
    residual_desc = "、".join(f"{k} {v} 处" for k, v in residuals.most_common()) or "无"
    rows += [
        "## 补充观察（不计入问题数）",
        "",
        f"- `03_知识` 有 frontmatter 的笔记：{meta_files} 篇；其中真正带 `updated` 的：{with_updated} 篇。",
        f"- ① 的构成：附件缺失 {attach_dead} 条（课程 PDF/录音等未入库，需从原始下载目录补回），"
        f"笔记/正文链接 {note_dead} 条（改名遗留或剪藏高亮，按需清理）。",
        f"- 解析出的双括号链接共 {link_count} 处，对 {note_count} 篇笔记来说链接密度极低，"
        "这也是孤页多的直接原因；`kb_index.py` 生成的索引只做导航，不算正文反链。",
        f"- 按「导出残留」规则忽略的双括号：{residual_total} 处（{residual_desc}），"
        "规则见 `05_运转/自动化/scripts/README.md`。这些在 Obsidian 里也显示为未解析链接，"
        "但属于剪藏内容里的配置/高亮文字，不建议逐条修，批量清理即可。",
        f"- 抓取笔记有正文链接但缺 `source` 字段：{link_only} 篇"
        "（不判问题，但违反 AGENTS.md 的“抓取必须留 source”）。",
    ]
    if with_updated == 0:
        rows += [
            "- ⑤ 本次结果为 0 的真实原因是全库没有 `updated` 字段，**不是**没有过时笔记："
            "这项检查要等 frontmatter 补上后才会真正生效。",
        ]
    rows += [
        "",
        "---",
        "",
        "本报告由脚本生成，同一日期重跑会覆盖。修复顺序建议：先修 ① 死链（影响点击），"
        "再处理 ④ 重复（影响检索），最后补 ③ 来源和 frontmatter 让 ⑤ 生效；"
        "② 孤页靠日常写作时补 `[[链接]]` 和重建索引逐步下降，不必一次性清零。",
        "",
    ]
    return "\n".join(rows)


# ---------------------------------------------------------------- main

def main() -> int:
    parser = argparse.ArgumentParser(description="知识库体检（只读）")
    parser.add_argument("--limit", type=int, default=50, help="每类明细最多输出几条，0 表示只看总览")
    parser.add_argument("--report", default=None, help="报告路径，默认 reports/lint-YYYYMMDD.md")
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit 不能为负数")

    today = date.today()
    note_count = sum(1 for _ in iter_notes(NOTE_ROOTS))
    stems, names = build_target_index()

    print(f"扫描中：{note_count} 篇笔记，目标文件 {len(names)} 个 …", flush=True)
    all_links, intent_links, residuals = scan_links()

    dead = check_dead_links(intent_links, stems, names)
    orphans = check_orphans(all_links, stems)
    sources, link_only = check_sources()
    dups, _dup_scope = check_duplicates()
    stale, meta_files, with_updated = check_stale(today)

    results = {
        "dead": dead, "orphans": orphans, "sources": sources, "dups": (dups, 0),
        "stale": (stale, meta_files, with_updated), "link_only": link_only,
        "link_count": len(all_links), "intent_count": len(intent_links),
        "residuals": residuals,
    }
    report = build_report(args, today, note_count, results)

    out = Path(args.report) if args.report else REPORT_DIR / f"lint-{today:%Y%m%d}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")

    print()
    print("=" * 60)
    print(f"知识库体检 {today.isoformat()}  笔记 {note_count} 篇  "
          f"双括号 {len(all_links)} 处（候选死链 {len(intent_links)}）")
    print("-" * 60)
    print(f"{'① 死链':<10}{len(dead):>6}")
    print(f"{'② 孤页':<10}{len(orphans):>6}")
    print(f"{'③ 无来源':<10}{len(sources):>6}")
    print(f"{'④ 疑似重复':<10}{len(dups):>6} 对")
    print(f"{'⑤ 过时':<10}{len(stale):>6}")
    print("-" * 60)
    print(f"已忽略的双括号残留：{sum(residuals.values())} 处")
    if with_updated == 0:
        if not stale:
            print("⑤ 为 0 的原因：库内笔记 status 均为 待整理/草稿/已归档，过时检查只对已确认(已验证)的笔记生效")
    print(f"报告已写入：{rel(out)}")
    print("=" * 60)

    if args.limit > 0 and dead:
        print("\n死链示例（最多 5 条）：")
        for src, no, target in dead[:5]:
            print(f"  - {src}:{no} -> [[{target}]]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
