#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""二次归类：只校正第一轮由收件箱自动分流的文件，不动用户原有目录。

修正点：
- 短英文词用词边界匹配（ai/ip/sql 不再命中 email/shipping）
- 文件名无意义（哈希、无标题、过短）时不参与打分，只看正文
- 正文关键词最多计 2 分，避免长文堆词
- 置信度不够的，退回 01_输入/收件箱/待分类

用法：python3 kb_reclassify.py [--apply]
"""
import csv
import re
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

VAULT = Path(__file__).resolve().parents[3]
KNOW = VAULT / "03_知识"
TRIAGE = VAULT / "01_输入/收件箱/待分类"
DETAIL = VAULT / "99_归档/迁移报告/迁移明细.csv"
APPLY = "--apply" in sys.argv

DOMAIN_RULES = {
    "运维与基础设施": ["k8s", "kubernetes", "docker", "容器", "ceph", "集群", "部署", "监控",
                 "prometheus", "zabbix", "grafana", "elk", "nginx", "frp", "内网穿透",
                 "vpn", "openvpn", "jenkins", "流水线", "ansible", "rancher", "openshift",
                 "服务器", "虚机", "vmware", "备份", "centos", "ubuntu", "debian",
                 "openeuler", "麒麟", "信创", "堡垒机", "负载均衡", "运维", "巡检",
                 "磁盘", "分区", "ssh", "内核", "tomcat", "中间件", "网关", "shenyu",
                 "apisix", "kong", "helm", "istio", "etcd", "calico", "flannel", "kube",
                 "registry", "seata", "nacos", "rpcbind", "master", "slave", "节点",
                 "单机版", "镜像", "pod", "iscsi", "lvm", "multipath", "shell", "curl"],
    "数据库": ["oracle", "rac", "mysql", "redis", "mongodb", "postgres", "pgsql",
             "sqlserver", "数据库", "索引", "慢查询", "死锁", "表空间", "dataguard",
             "asm", "sql", "mariadb", "clickhouse", "elasticsearch", "flink", "kafka"],
    "网络安全": ["安全", "漏洞", "渗透", "攻防", "等保", "加密", "证书", "cve", "xss",
             "csrf", "注入", "ssl", "tls", "cfca", "签名", "验签", "国密", "sm2",
             "sm4", "越权", "提权", "木马", "勒索", "黑白名单", "白名单", "限流"],
    "人工智能": ["大模型", "llm", "gpt", "claude", "deepseek", "提示词", "prompt",
             "rag", "agent", "mcp", "embedding", "微调", "langchain", "dify", "coze",
             "扣子", "ollama", "stable diffusion", "comfyui", "whisper", "语音识别",
             "ocr", "多模态", "向量", "知识库", "数字人", "sora", "midjourney", "cursor",
             "windsurf", "copilot", "chattts", "tts"],
    "前端": ["react", "vue", "nextjs", "nuxt", "typescript", "javascript", "前端",
             "css", "html", "webpack", "vite", "tailwind", "小程序", "uniapp", "ios",
             "android", "flutter", "xcode", "浏览器扩展", "chrome 扩展"],
    "编程与技术": ["python", "java", "golang", "rust", "php", "node", "代码", "编程",
               "函数", "api", "sdk", "git", "脚手架", "spring", "springboot",
               "spring boot", "ide", "vscode", "lambda", "maven", "gradle", "npm"],
    "内容创作": ["小红书", "选题", "爆款", "流量", "变现", "写作", "内容创作", "视频号",
             "公众号", "涨粉", "私域", "转化", "文案", "封面", "粉丝", "自媒体",
             "直播", "短视频", "知识付费", "付费订阅", "起号", "爆文"],
    "工具与方法": ["效率", "obsidian", "notion", "快捷键", "工作流", "方法论", "笔记法",
              "知识管理", "pkm", "模板", "时间管理", "番茄", "gtd", "clippings",
              "剪藏", "web clipper", "思维导图"],
    "管理与效率": ["项目管理", "敏捷", "scrum", "okr", "kpi", "周报", "汇报", "团队",
              "组织架构"],
    "行业研究": ["行业", "市场", "政策", "研报", "趋势", "商业模式", "创业", "融资"],
    "设计与创意": ["设计", "ui", "ux", "figma", "配色", "字体", "排版", "图标", "logo",
              "交互", "视觉"],
}

MEANINGLESS = re.compile(r"^(无标题[_\s-]*\d*|[A-Za-z0-9_\-]{1,12}|[\d\.]+|Page title|Home|Archive|未命名[_\s-]*\d*)$")


def word_count(hay: str, kw: str) -> int:
    k = kw.lower()
    if k.isascii():
        return len(re.findall(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", hay))
    return hay.count(k)


def score(name: str, text: str):
    stem = Path(name).stem
    meaningful = not MEANINGLESS.match(stem) and len(stem) >= 4
    fn = stem.lower()
    body = " ".join(text.splitlines()[:60]).lower()
    out = defaultdict(int)
    for dom, kws in DOMAIN_RULES.items():
        s = 0
        for k in kws:
            if meaningful:
                s += word_count(fn, k) * 4
            s += min(word_count(body, k), 2)
        out[dom] = s
    ranked = sorted(out.items(), key=lambda x: -x[1])
    best, sc = ranked[0]
    return best, sc, ranked[1][1]


def main():
    rows = list(csv.DictReader(DETAIL.open(encoding="utf-8-sig")))
    moved = defaultdict(int)
    review = []
    to_triage = 0
    log_rows = []
    targets = [r for r in rows if r["动作"] in ("收件箱分流", "二次归类") and r["新路径"].startswith("03_知识/")]
    seen = set()
    for r in reversed(targets):  # 后写覆盖先写，保证每个文件只取最新路径
        p = VAULT / r["新路径"]
        if not p.exists() or p in seen:
            continue
        seen.add(p)
        cur = p.relative_to(KNOW).parts[0]
        text = p.read_text(encoding="utf-8-sig", errors="ignore")
        best, sc, second = score(p.name, text)
        dest = best if sc >= 3 and sc > second else None
        if dest is None:
            # 无名/哈希文件且正文也无特征 -> 退回待分类；其余留在原域，只登记复核
            if MEANINGLESS.match(p.stem):
                if APPLY:
                    TRIAGE.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(p), str(TRIAGE / p.name))
                to_triage += 1
                log_rows.append(("二次归类", str(p.relative_to(VAULT)), f"01_输入/收件箱/待分类/{p.name}", f"无标题且置信不足 分{sc}"))
            else:
                review.append((str(p.relative_to(VAULT)), cur, sc))
                log_rows.append(("标记复核", str(p.relative_to(VAULT)), str(p.relative_to(VAULT)), f"置信不足 分{sc}"))
        elif dest != cur:
            if APPLY:
                (KNOW / dest).mkdir(parents=True, exist_ok=True)
                tgt = KNOW / dest / p.name
                i = 1
                while tgt.exists():
                    tgt = KNOW / dest / f"{p.stem}-{i}{p.suffix}"
                    i += 1
                shutil.move(str(p), str(tgt))
            moved[f"{cur} -> {dest}"] += 1
            log_rows.append(("二次归类", str(p.relative_to(VAULT)), f"03_知识/{dest}/{p.name}", f"{sc} 分"))
    print(f"{'已执行' if APPLY else '干跑'}：校正 {sum(moved.values())} 篇，退回待分类 {to_triage} 篇，标记复核 {len(review)} 篇")
    for k, v in sorted(moved.items(), key=lambda x: -x[1]):
        print(f"  {v:4d}  {k}")
    if APPLY and review:
        rv = VAULT / "99_归档/迁移报告/归类待复核.csv"
        with rv.open("w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["相对路径", "当前域", "置信分"])
            w.writerows(review)
    if APPLY and log_rows:
        with DETAIL.open("a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for a, s, d, n in log_rows:
                w.writerow([now, a, s, d, n])


if __name__ == "__main__":
    main()
