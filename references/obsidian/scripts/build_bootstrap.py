#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_bootstrap.py — 生成 00_底座/分发/bootstrap-<角色>.md（真库 v2.0）

用法：
  python3 05_运转/自动化/scripts/build_bootstrap.py --all | --role curator|content|executor|owner [--root <vault>] [--check-budget]

角色 profile：
  curator  整理型 Agent（内容创作官 / Chief 整理角色）：AGENTS 全文 + 我是谁 + 当前重点 + _索引 + 全部 guidance（all/curator/content）
           + pinned facts + pinned/近 90 天 decisions + 晋升队列 / open signals / 待审 proposals
  content  内容 Agent：同 curator + 内容速查（选题库 / 内容卡 / 画像写作与审稿）
  executor 执行型 Agent：AGENTS 全文 + 我是谁 + 当前重点 + _索引 + guidance（all/executor）+ pinned facts + pinned/近 90 天 decisions
  owner    库主：我是谁 + 当前重点 + _索引 + 行动总览「本周期重点」 + signals/queue 摘要（不打包 AGENTS 全文）

预算：curator/content/executor ≤ 6000 tokens；owner ≤ 4000（粗估 chars/2.2）。超预算时按优先级从低到高裁剪：
  guidance(normal) → decisions(非 pinned) → facts(非 high)；仍超则退出码 2（文件照写）。
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import date, datetime, timedelta

ROLES = {
    "curator": {"budget": 6000},
    "content": {"budget": 6000},
    "executor": {"budget": 6000},
    "owner": {"budget": 4000},
}
MF = "00_底座/记忆工厂"


def parse_fm(text):
    if not text.startswith("---"):
        return {}, text
    lines = text.split("\n")
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, text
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
    return fm, "\n".join(lines[end + 1:])


def read(path, default=""):
    try:
        return open(path, encoding="utf-8").read()
    except OSError:
        return default


def short_hash(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:12]


def collect_mem(root, sub):
    d = os.path.join(root, MF, sub)
    out = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if not f.endswith(".md"):
                continue
            txt = read(os.path.join(d, f))
            fm, body = parse_fm(txt)
            out.append({"file": f"{MF}/{sub}/{f}", "fm": fm, "body": body, "txt": txt})
    return out


def build(root, role):
    today = date.today()
    cutoff = (today - timedelta(days=90)).isoformat()
    is_cur = role in ("curator", "content")
    is_exec = role == "executor"
    is_owner = role == "owner"
    sources = []
    parts = []

    def add_src(rel):
        p = os.path.join(root, rel)
        if os.path.exists(p):
            sources.append({"path": rel, "sha256_12": short_hash(read(p))})

    def sec(title, body):
        parts.append(f"\n## {title}\n\n{body.strip()}\n")

    ag = read(os.path.join(root, "AGENTS.md"))
    who = read(os.path.join(root, "00_底座/上下文/我是谁.md"))
    focus = read(os.path.join(root, "00_底座/上下文/当前重点.md"))
    idx = read(os.path.join(root, MF, "_索引.md"))
    for s in ("AGENTS.md", "00_底座/上下文/我是谁.md", "00_底座/上下文/当前重点.md", f"{MF}/_索引.md"):
        add_src(s)

    head = (f"# bootstrap · {role}\n\n"
            f"> generated_at: {datetime.now().strftime('%Y-%m-%d %H:%M')} ｜ 角色: {role} ｜ 生成物，不手改"
            f"（`python3 05_运转/自动化/scripts/build_bootstrap.py --all` 重建）\n"
            f"> 来源: AGENTS.md · 上下文/我是谁.md · 上下文/当前重点.md · 记忆工厂/_索引.md + 角色化 guidance/facts/decisions\n")

    if not is_owner:
        sec("0. 入口规则（AGENTS.md 全文）", ag)
    sec("1. 我是谁（稳定上下文）", who)
    sec("2. 当前重点（本月 ≤3 件 + 本周一件大事）", focus)
    sec("3. 记忆索引（00_底座/记忆工厂/_索引.md 全文，常驻警示置顶）", idx)

    guidance = collect_mem(root, "guidance")
    facts = collect_mem(root, "facts")
    decisions = collect_mem(root, "decisions")
    for m in guidance + facts + decisions:
        add_src(m["file"])

    def g_lines():
        out = []
        for m in sorted(guidance, key=lambda x: (0 if x["fm"].get("priority") == "high" else 1, x["file"])):
            fm = m["fm"]
            if fm.get("status") != "active":
                continue
            sc = fm.get("scope", "all")
            if is_exec and sc not in ("all", "executor"):
                continue
            if is_cur and sc not in ("all", "curator", "content"):
                continue
            if is_owner:
                continue
            rule = (fm.get('policy_rule') or '')[:90]
            out.append({"tier": 0 if fm.get("priority") == "high" else 1, "kind": "guidance", "pinned": True,
                        "conf": fm.get("confidence", "medium"),
                        "text": f"- [{fm.get('id')}] {rule}"})
        return out

    def f_lines():
        out = []
        for m in facts:
            fm = m["fm"]
            if fm.get("status") != "active" or str(fm.get("pinned")).lower() != "true":
                continue
            out.append({"tier": 2, "kind": "fact", "pinned": True, "conf": fm.get("confidence", "medium"),
                        "text": f"- [{fm.get('id')}] {fm.get('title')}（as_of {fm.get('as_of')}）"})
        return out

    def d_lines():
        out = []
        for m in decisions:
            fm = m["fm"]
            if fm.get("status") != "active":
                continue
            pin = str(fm.get("pinned")).lower() == "true"
            recent = (fm.get("decided_at", "") >= cutoff)
            if not (pin or recent):
                continue
            d = fm.get("description", "")
            d = d.split("：", 1)[-1] if "：" in d else d
            out.append({"tier": 1 if pin else 3, "kind": "decision", "pinned": pin,
                        "conf": fm.get("confidence", "medium"),
                        "text": f"- [{fm.get('id')}] {fm.get('title')}（{fm.get('decided_at')}，{fm.get('outcome')}）"})
        out.sort(key=lambda x: (0 if x["pinned"] else 1, x["text"]))
        return out[:20]

    gl, fl, dl = g_lines(), f_lines(), d_lines()

    def render(gl, fl, dl):
        body = [head]
        body.extend(parts)
        if not is_owner:
            main = [x["text"] for x in gl]
            if main:
                body.append("\n## 4. 角色护栏（guidance，必须遵守；scope 已按角色过滤）\n\n" + "\n".join(main) + "\n")
            if fl:
                body.append("\n## 5. 常驻事实（pinned facts；引用会变的数字必须带 as_of）\n\n" + "\n".join(x["text"] for x in fl) + "\n")
            if dl:
                body.append("\n## 6. 关键决策（pinned / 近 90 天）\n\n" + "\n".join(x["text"] for x in dl) + "\n")
            if is_cur:
                q = read(os.path.join(root, MF, "queue/graduation-queue.md"))
                add_src(f"{MF}/queue/graduation-queue.md")
                sig_lines, prop_lines = [], []
                sigdir = os.path.join(root, MF, "signals")
                for dp, dn, fn in os.walk(sigdir):
                    for f in sorted(fn):
                        if f.endswith(".md"):
                            fm, _ = parse_fm(read(os.path.join(dp, f)))
                            if fm.get("status") == "open":
                                sig_lines.append(f"- [{fm.get('id')}] {fm.get('kind')}: {(fm.get('summary') or '')[:60]}")
                propdir = os.path.join(root, MF, "proposals")
                if os.path.isdir(propdir):
                    for f in sorted(os.listdir(propdir)):
                        if f.endswith(".md"):
                            fm, _ = parse_fm(read(os.path.join(propdir, f)))
                            if fm.get("status") == "proposed":
                                prop_lines.append(f"- [{fm.get('id')}] {fm.get('title')} ({fm.get('namespace')})")
                extra = "\n## 7. 待办队列（Curator 视角）\n"
                qrows = [l for l in q.split("\n") if (l.startswith("|") and ("watching" in l or "approved" in l))]
                extra += "\n### 7.1 晋升队列（queue/graduation-queue.md）\n\n" + ("\n".join(qrows) if qrows else "（空）") + "\n"
                extra += "\n### 7.2 未关闭 signals（open）\n\n" + ("\n".join(sig_lines[:15]) if sig_lines else "（无）") + "\n"
                extra += "\n### 7.3 未批 proposals（proposed）\n\n" + ("\n".join(prop_lines[:15]) if prop_lines else "（无）") + "\n"
                if role == "content":
                    extra += ("\n### 7.4 内容速查（细则按需读原文）\n"
                              "- 选题库 01_输入/选题库/选题库.md ｜ 内容卡 01_输入/选题库/内容卡/ ｜ 作品库 04_输出/作品库/作品库.md ｜ 数据记录 04_输出/数据/数据记录.md\n"
                              "- 画像：00_底座/画像/写作风格.md · 审稿标准.md · AI腔黑名单.md · 内容定位.md\n"
                              "- 投稿前必看：GUID-对外发布先库主确认 · GUID-合规脱敏红线 · GUID-不编造-数字须有证据\n")
                body.append(extra)
            body.append("\n## 8. 下一步\n\n按上文规则开工。需要细节时，按 AGENTS.md §5 路由表只读任务需要的那 1–2 个文件；不要把整个 vault 读一遍。\n")
        else:
            ao = read(os.path.join(root, "05_运转/行动/行动总览.md"))
            m = re.search(r"## 本周期重点.*?\n(.*?)\n## ", ao, re.S)
            focus_list = (m.group(1).strip() if m else "（暂无）")
            sig_lines = []
            sigdir = os.path.join(root, MF, "signals")
            for dp, dn, fn in os.walk(sigdir):
                for f in sorted(fn):
                    if f.endswith(".md"):
                        fm, _ = parse_fm(read(os.path.join(dp, f)))
                        if fm.get("status") == "open":
                            sig_lines.append(f"- [{fm.get('id')}] {fm.get('kind')}: {(fm.get('summary') or '')[:60]}")
            body.append("\n## 4. 行动总览 · 本周期重点\n\n" + focus_list + "\n")
            body.append("\n## 5. 待办信号摘要（open signals）\n\n" + ("\n".join(sig_lines[:10]) if sig_lines else "（无）") + "\n")
            body.append("\n## 6. 下一步\n\n晨 3 分钟：看当前重点 → 选题库挑 1 题 → 行动总览挑 ≤3 条。晚 5 分钟：写日复盘 + 更新行动。\n")
        return "".join(body)

    trimmed = []
    budget_chars = int(ROLES[role]["budget"] * 2.2)
    text = render(gl, fl, dl)
    while len(text) > budget_chars:
        cand = None
        for kind, lst, cond in (("guidance-normal", gl, lambda x: x["tier"] == 1),
                                 ("decision-nonpinned", dl, lambda x: not x["pinned"]),
                                 ("fact-nonhigh", fl, lambda x: x["conf"] != "high")):
            idxs = [i for i, x in enumerate(lst) if cond(x)]
            if idxs:
                i = idxs[-1]
                removed = lst.pop(i)
                trimmed.append(f"{kind}:{removed['text'][:60]}")
                cand = True
                break
        if not cand:
            break
        text = render(gl, fl, dl)
    chars = len(text)
    est = int(chars / 2.2)
    over = est > ROLES[role]["budget"]
    return text, {"role": role, "chars": chars, "est_tokens": est, "budget_tokens": ROLES[role]["budget"],
                  "over_budget": over, "trimmed": trimmed, "sources": sources,
                  "guidance": len(gl), "facts": len(fl), "decisions": len(dl)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
    ap.add_argument("--role", choices=list(ROLES))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check-budget", action="store_true")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    dist = os.path.join(root, "00_底座/分发")
    os.makedirs(dist, exist_ok=True)
    roles = list(ROLES) if args.all or not args.role else [args.role]
    manifest_path = os.path.join(dist, "manifest.json")
    manifest = {"generated_at": datetime.now().isoformat(timespec="seconds"), "roles": {}}
    if os.path.exists(manifest_path) and args.role and not args.all:
        try:
            manifest = json.load(open(manifest_path, encoding="utf-8"))
        except Exception:
            pass
    rc = 0
    for role in roles:
        text, meta = build(root, role)
        if args.check_budget:
            print(f"{role}: chars={meta['chars']} est_tokens={meta['est_tokens']} budget={meta['budget_tokens']} over={meta['over_budget']}")
        else:
            open(os.path.join(dist, f"bootstrap-{role}.md"), "w", encoding="utf-8").write(text)
            manifest["roles"][role] = meta
            print(f"wrote bootstrap-{role}.md chars={meta['chars']} est_tokens={meta['est_tokens']} budget={meta['budget_tokens']} over={meta['over_budget']} trimmed={len(meta['trimmed'])}")
        if meta["over_budget"]:
            rc = 2
    if not args.check_budget:
        manifest["generated_at"] = datetime.now().isoformat(timespec="seconds")
        json.dump(manifest, open(manifest_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return rc


if __name__ == "__main__":
    sys.exit(main())
