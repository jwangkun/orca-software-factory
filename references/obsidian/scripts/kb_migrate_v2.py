#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kb_migrate_v2.py — 真库 v2.0 迁移账本（Phase 0-2 / 对账；零第三方依赖）

只做三件事：
  1. --inventory  只读盘点迁移前 vault 的全部文件（排除 .git/.obsidian），记录路径/类型/大小/sha256
  2. --apply      执行本次迁移的唯一破坏性动作：删除 3 个垃圾文件（.DS_Store、__pycache__/*.pyc），
                  并落盘逐文件映射表 05_运转/自动化/reports/v2.0-2026-12-25/迁移映射表.csv
  3. --finalize   全部新文件落盘后：把"被 v2.0 有意编辑的既有文件"标进映射表 note，并列出新增文件
  4. --verify     对账：kept 文件存在且未被意外改动；deleted-junk 已不存在；打印新增文件数

本次迁移没有移动任何既有实质文件（真库 2026-10-21 已完成归位；Obsidian 正处于打开状态）。
不删实质内容：只有 .DS_Store 与 __pycache__ 字节码在 JUNK 名单里。

用法（在 vault 根目录执行）：
  python3 05_运转/自动化/scripts/kb_migrate_v2.py --inventory
  python3 05_运转/自动化/scripts/kb_migrate_v2.py --apply
  python3 05_运转/自动化/scripts/kb_migrate_v2.py --finalize
  python3 05_运转/自动化/scripts/kb_migrate_v2.py --verify
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

VAULT = Path(__file__).resolve().parents[3]
REPORT_DIR = VAULT / "05_运转" / "自动化" / "reports" / "v2.0-2026-12-25"
MANIFEST = REPORT_DIR / "迁移映射表.csv"
INVENTORY = REPORT_DIR / "_inventory_pre.json"
EDITED_LIST = REPORT_DIR / "edited_files.txt"

# 迁移阶段只排除这两个目录（.obsidian 是用户正在使用的插件配置，不能动；.git 是版本库）
WALK_EXCLUDE_TOP = {".git", ".obsidian"}

# 垃圾清单（目录相对 vault 根的 POSIX 路径）。只允许 .DS_Store 与 __pycache__ 下 *.pyc。
JUNK_FILES = [
    ".DS_Store",
    "05_运转/自动化/scripts/__pycache__/kb_migrate.cpython-314.pyc",
    "05_运转/自动化/scripts/__pycache__/kb_lint.cpython-314.pyc",
]
JUNK_DIRS = [
    "05_运转/自动化/scripts/__pycache__",
]
# 允许移动的映射（本次为空；保留结构供审计）
MOVE_MAP: dict[str, str] = {}

COLS = ["old_path", "kind", "size", "mtime", "sha256", "new_path", "rule_id", "action", "note"]
EDIT_NOTE = "content-edit-v2.0"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def walk_files() -> list[str]:
    out = []
    for dp, dn, fn in os.walk(VAULT):
        rel = os.path.relpath(dp, VAULT).replace(os.sep, "/")
        if rel == ".":
            rel = ""
        dn[:] = [d for d in dn if d not in ("__pycache__",)] if rel else [d for d in dn if d not in WALK_EXCLUDE_TOP]
        # __pycache__ 是垃圾候选，要出现在清单里，所以只在上面的顶层过滤 .git/.obsidian
        for f in fn:
            p = (rel + "/" + f).lstrip("/")
            out.append(p)
    # 把 __pycache__ 下的文件也收进来（上面把 __pycache__ 剪掉了，单独补扫）
    for dp, dn, fn in os.walk(VAULT):
        rel = os.path.relpath(dp, VAULT).replace(os.sep, "/")
        if rel == ".":
            rel = ""
        if rel.split("/")[0] in WALK_EXCLUDE_TOP:
            continue
        if "__pycache__" in rel.split("/"):
            for f in fn:
                p = (rel + "/" + f).lstrip("/")
                if p not in out:
                    out.append(p)
    return sorted(set(out))


def kind_of(rel: str) -> str:
    name = os.path.basename(rel)
    if name == ".DS_Store":
        return "junk"
    ext = os.path.splitext(name)[1].lower().lstrip(".")
    if ext in ("md", "py", "plist", "epub", "json", "csv", "html", "txt", "sh", "png", "jpg", "jpeg", "pdf"):
        return ext
    return ext or "bin"


def cmd_inventory() -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    files = walk_files()
    rows = []
    for rel in files:
        p = VAULT / rel
        st = p.stat()
        rows.append({
            "path": rel, "kind": kind_of(rel), "size": st.st_size,
            "mtime": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            "sha256": sha256(p),
        })
    json.dump({"taken_at": datetime.now().isoformat(timespec="seconds"), "files": rows},
              open(INVENTORY, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"[inventory] {len(rows)} files -> {INVENTORY.relative_to(VAULT)}")
    return 0


def load_inventory() -> list[dict]:
    if not INVENTORY.exists():
        print("[error] 缺少 _inventory_pre.json，先跑 --inventory")
        sys.exit(2)
    return json.load(open(INVENTORY, encoding="utf-8"))["files"]


def cmd_apply() -> int:
    rows_in = load_inventory()
    known = {r["path"] for r in rows_in}
    # 安全闸：垃圾名单必须在盘点里存在、且只能删名单内路径
    deleted = []
    for rel in JUNK_FILES:
        p = VAULT / rel
        if rel not in known:
            print(f"[warn] junk 不在盘点清单，跳过：{rel}")
            continue
        if not p.is_file():
            print(f"[warn] 已不存在：{rel}")
            continue
        p.unlink()
        deleted.append(rel)
        print(f"[delete-junk] {rel} ({p.stat().st_size if p.exists() else 'removed'})")
    for d in JUNK_DIRS:
        p = VAULT / d
        if p.is_dir():
            try:
                p.rmdir()
                print(f"[rmdir] {d}")
            except OSError as e:
                print(f"[warn] 目录未清空，保留：{d} ({e})")
    out = []
    for r in rows_in:
        rel = r["path"]
        if rel in deleted or any(rel.startswith(d + "/") and rel.endswith(".pyc") for d in JUNK_DIRS):
            out.append({"old_path": rel, "kind": r["kind"], "size": r["size"], "mtime": r["mtime"],
                        "sha256": r["sha256"], "new_path": "", "rule_id": "M1-delete-junk",
                        "action": "deleted-junk", "note": "垃圾：macOS .DS_Store / Python 字节码缓存"})
        elif rel in MOVE_MAP:
            out.append({"old_path": rel, "kind": r["kind"], "size": r["size"], "mtime": r["mtime"],
                        "sha256": r["sha256"], "new_path": MOVE_MAP[rel], "rule_id": "M2-move",
                        "action": "moved", "note": ""})
        else:
            out.append({"old_path": rel, "kind": r["kind"], "size": r["size"], "mtime": r["mtime"],
                        "sha256": r["sha256"], "new_path": rel, "rule_id": "M0-keep",
                        "action": "kept", "note": ""})
    with open(MANIFEST, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    print(f"[apply] manifest {len(out)} rows -> {MANIFEST.relative_to(VAULT)} (deleted {len(deleted)})")
    return 0


def read_manifest() -> list[dict]:
    if not MANIFEST.exists():
        print("[error] 缺少 迁移映射表.csv，先跑 --apply")
        sys.exit(2)
    return list(csv.DictReader(open(MANIFEST, encoding="utf-8-sig")))


def cmd_finalize() -> int:
    rows = read_manifest()
    edited = set()
    if EDITED_LIST.exists():
        edited = {l.strip() for l in open(EDITED_LIST, encoding="utf-8") if l.strip()}
    unknown_changed = []
    for r in rows:
        if r["action"] not in ("kept", "moved"):
            continue
        p = VAULT / r["new_path"]
        if not p.is_file():
            continue
        cur = sha256(p)
        if cur != r["sha256"]:
            if r["old_path"] in edited or r["new_path"] in edited:
                r["note"] = (r["note"] + "; " if r["note"] else "") + EDIT_NOTE
            else:
                unknown_changed.append(r["new_path"])
    with open(MANIFEST, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    in_manifest = {r["old_path"] for r in rows} | {r["new_path"] for r in rows if r["new_path"]}
    now = [p for p in walk_files() if p not in in_manifest]
    with open(REPORT_DIR / "新增文件清单.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(now) + ("\n" if now else ""))
    print(f"[finalize] edited={sum(1 for r in rows if EDIT_NOTE in r['note'])} new_files={len(now)} unknown_changed={len(unknown_changed)}")
    for u in unknown_changed[:20]:
        print("  [unknown-change]", u)
    return 0 if not unknown_changed else 1


def cmd_verify() -> int:
    rows = read_manifest()
    problems = []
    stats = {"kept": 0, "moved": 0, "deleted-junk": 0, "edited": 0}
    for r in rows:
        act = r["action"]
        if act == "deleted-junk":
            stats["deleted-junk"] += 1
            if (VAULT / r["old_path"]).exists():
                problems.append(f"junk 仍存在: {r['old_path']}")
            continue
        p = VAULT / r["new_path"]
        if not p.is_file():
            problems.append(f"丢失: {r['new_path']} (来自 {r['old_path']})")
            continue
        stats[act] = stats.get(act, 0) + 1
        if EDIT_NOTE in r["note"]:
            stats["edited"] += 1
            continue
        if sha256(p) != r["sha256"]:
            problems.append(f"被意外改动: {r['new_path']}")
    in_manifest = {r["old_path"] for r in rows} | {r["new_path"] for r in rows if r["new_path"]}
    now = [p for p in walk_files() if p not in in_manifest]
    print(f"[verify] manifest={len(rows)} kept={stats['kept']} moved={stats['moved']} deleted-junk={stats['deleted-junk']} "
          f"edited={stats['edited']} new_files={len(now)} problems={len(problems)}")
    for x in problems[:30]:
        print("  [problem]", x)
    return 0 if not problems else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--finalize", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.inventory:
        return cmd_inventory()
    if args.apply:
        return cmd_apply()
    if args.finalize:
        return cmd_finalize()
    if args.verify:
        return cmd_verify()
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
