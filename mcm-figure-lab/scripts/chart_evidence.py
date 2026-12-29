"""Compare MCM figure precedents for a reading task. Uses only the standard library."""
import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

REF = Path(__file__).resolve().parents[1] / "references"
UNITS = ("id", "team", "problem")
UNIT_NAMES = ("按图", "论文等权", "赛题等权")


def load(ref=REF):
    """Keep the reproduction ledger independent from observation-only examples."""
    originals = [json.loads(line) for line in (ref / "figures.jsonl").read_text(
        encoding="utf-8-sig").splitlines() if line.strip()]
    index = {r["id"]: r for r in originals}
    if len(index) != len(originals):
        raise ValueError("Duplicate ID in figures.jsonl")
    seen, papers, rows = set(), {}, []
    with (ref / "chart-cases.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            key = r["id"]
            if not all(r.get(k) for k in ("task", "structure", "batch", "family", "parts",
                                          "original", "question", "team", "figure", "source")):
                raise ValueError("Incomplete coding: " + key)
            pid = r["problem_id"]
            if (key in seen or pid != r["year"] + "-" + r["problem"] or
                    key != f"{pid}-{r['team']}-fig{r['figure']}" or
                    not re.fullmatch(r"\d{4}-[A-Z]", pid)):
                raise ValueError("Invalid or duplicate figure ID: " + key)
            seen.add(key)
            parts = r["parts"].split("|")
            combo = r["family"] in ("跨型组合","柱线组合")
            if ("" in parts or len(set(parts)) != len(parts) or
                    (combo and len(parts) < 2) or (not combo and parts != [r["family"]])):
                raise ValueError("Invalid family parts: " + key)
            page = int(r["pdf_page"])
            if (page < 1 or not r["source"].endswith(f"#page={page}") or
                    not r["source"].startswith("https://") or r["award"] not in ("O", "F") or
                    not re.fullmatch("[0-9a-f]{64}", r["proof_sha256"]) or
                    r["same_test_team"] not in ("0", "1")):
                raise ValueError("Bad provenance: " + key)
            meta = (pid, r["award"], r["pdf_sha256"], r["same_test_team"])
            if papers.setdefault(r["team"], meta) != meta:
                raise ValueError("Conflicting paper identity: " + key)
            if r["cohort"] == "已复现":
                s = index.get(key)
                if not s or s["status"] != "reproduced" or s["paper"].split("#")[0] != r["source"].split("#")[0] or (
                    s["pdf_page"], s["award"], s["figure"], str(s["team"])
                ) != (page, r["award"], r["figure"], r["team"]):
                    raise ValueError("Reproduction mismatch: " + key)
            elif r["cohort"] != "扩样" or key in index or not r["pdf_sha256"] or (
                    r["proof"] != "PDF" or r["pdf_sha256"] != r["proof_sha256"]):
                raise ValueError("Observation mismatch: " + key)
            # Preserve the earlier Python query API. problem is the year plus letter.
            r.update(problem=pid, page=page, paper=r["source"],
                     same_test_team=int(r["same_test_team"]))
            rows.append(r)
    missing = {k for k, r in index.items() if r["status"] == "reproduced"} - seen
    if missing:
        raise ValueError("Missing reproductions: " + ", ".join(sorted(missing)))
    return rows


def groups(rows, key):
    by = defaultdict(list)
    for r in rows:
        by[r[key]].append(r)
    return sorted(by.items(), key=lambda item: (-len(item[1]), item[0]))


def coverage(rows):
    return len(rows), len({r["team"] for r in rows}), len({r["problem"] for r in rows})


def counts(rows, parts=False):
    field = "parts" if parts else "family"
    c = Counter(t for r in rows for t in dict.fromkeys(r[field].split("|")))
    return "、".join(f"{k} {n}" for k, n in sorted(c.items(), key=lambda p: (-p[1], p[0]))) or "无"


def training_rows(rows, exclude=(), omit=(), teams=(), exclude_test_teams=False, cohort=None):
    """Apply exclusion upstream of vocabularies, analogues, counts and examples."""
    problems = {v.strip().upper() for v in exclude}
    ids = {v.strip().lower() for v in omit}
    teams = {v.strip() for v in teams}
    if any(not re.fullmatch(r"\d{4}-[A-Z]", p) for p in problems):
        raise ValueError("Invalid --exclude-problem, use YYYY-C.")
    if ids - {r["id"].lower() for r in rows}:
        raise ValueError("Unknown --exclude-id.")
    if teams - {r["team"] for r in rows}:
        raise ValueError("Unknown --exclude-team.")
    return [r for r in rows if r["problem"] not in problems and r["id"].lower() not in ids
            and r["team"] not in teams and not (exclude_test_teams and r["same_test_team"])
            and (not cohort or r["cohort"] == cohort)]


def query(rows, task=None, structure=None, traits=(), exclude=(), omit=(), **filters):
    allowed = training_rows(rows, exclude, omit, **filters)
    direct = [r for r in allowed if (not task or r["task"] == task)
              and (not structure or r["structure"] == structure)]
    # Optional tags are incomplete. Never let tag availability change the main denominator.
    result = [("本次条件", direct)]
    if traits:
        result.append(("其中已标全部所查标签", [r for r in direct
                      if set(traits).issubset(r["traits"].split("|"))]))
    if task and structure and not direct:
        result += [("同任务其他结构", [r for r in allowed if r["task"] == task]),
                   ("同结构其他任务", [r for r in allowed if r["structure"] == structure])]
    return result


def votes(rows, unit):
    """One vote per figure, paper or problem *within this condition*, split across its figures."""
    sizes = Counter(r[unit] for r in rows)
    tally = Counter()
    for r in rows:
        tally[r["family"]] += Fraction(1, sizes[r[unit]])
    return tally


def winners(tally):
    best = max(tally.values(), default=0)
    return sorted(k for k, v in tally.items() if v == best)


def profile(rows):
    """Expose agreement and sensitivity, never emit a compulsory chart or a quality score."""
    n, papers, problems = coverage(rows)
    views = [votes(rows, unit) for unit in UNITS]
    leaders = [winners(view) for view in views]
    priority = sorted(set().union(*leaders))
    unique = len(priority) == 1
    # Re-evaluate the complete three-way agreement after leaving out each problem.
    holds = None
    if problems > 1 and unique:
        holds = 0
        for problem, _ in groups(rows, "problem"):
            rest = [r for r in rows if r["problem"] != problem]
            holds += all(winners(votes(rest, unit)) == priority for unit in UNITS)
    if not n:
        signal = "无同条件记录，按数据关系另选"
    elif problems == 1:
        signal = "仅一题，作为例子参考"
    elif not unique:
        signal = "口径分歧或并列，按读图需要比较备选"
    elif holds != problems:
        signal = "共同首位受个别赛题影响"
    else:
        signal = "逐题移除后仍同向"
    families = []
    for name, li in groups(rows, "family"):
        families.append(dict(family=name, coverage=coverage(li),
                             shares=[float(view[name] / total)
                                     for view,total in zip(views,(n,papers,problems))]))
    return dict(coverage=(n, papers, problems), leaders=leaders, sensitivity=holds,
                signal=signal, families=families,
                cohorts={k:counts(li) for k,li in groups(rows,"cohort")})


def examples(rows, limit):
    # Rotate among families; inside a family vary problems, then papers.
    buckets = []
    for _, li in groups(rows, "family"):
        for key in ("team", "problem"):
            bins = [rs for _,rs in groups(li, key)]
            li = [rs[i] for i in range(max(map(len,bins))) for rs in bins if i < len(rs)]
        # When both sources exist give observations a chance even with a short preview.
        bins = [rs for _,rs in groups(li, "cohort")]
        buckets.append([rs[i] for i in range(max(map(len,bins))) for rs in bins if i < len(rs)])
    result = [rs[i] for i in range(max(map(len,buckets), default=0))
              for rs in buckets if i < len(rs)]
    fields = ("id", "page", "task", "structure", "cohort", "question", "original",
              "family", "parts", "scope", "source", "note")
    return [{k:r[k] for k in fields} for r in result[:limit]]


def table_rows(rows):
    for t, li in groups(rows, "task"):
        for s, subset in groups(li, "structure"):
            yield t, s, subset


def overview(rows):
    n, p, q = coverage(rows)
    out = ["# 选图速查 · 按读图任务与数据结构", "",
           f"{n} 个独立图号，{p} 篇论文，{q} 道赛题。"
           + "，".join(f"{k} {len(v)} 张" for k,v in groups(rows,"cohort")) + "。"
           "不同批次选材不均。读同条件行，图型比例只说明本库的画法。"
           "用户指定、真实数据和读图目标优先。盲测有排除范围时，改用过滤查询。", "",
           "“等权首位”依次列论文和赛题等权的首位，顿号表示并列。"
           "“留题复核”表示每次移去一道赛题后，三种口径仍保持同一唯一首位的次数。"
           "单题、分歧、小样本尤其要比较其他方案。"
           "详见[选图方法](chart-choice.md)及[原图编码](chart-cases.csv)。", "",
           "| 任务 | 数据结构 | 图/篇/题 | 主图型与图数 | 等权首位（篇 / 题） | 留题复核 |",
           "|---|---|---|---|---|---|"]
    for t,s,li in table_rows(rows):
        info = profile(li)
        span = "/".join(map(str,info["coverage"]))
        lead = " / ".join("、".join(v) for v in info["leaders"][1:])
        stability = (f"{info['sensitivity']}/{info['coverage'][2]}"
                     if info["sensitivity"] is not None else
                     ("单题" if info["coverage"][2] == 1 else "分歧或并列"))
        out.append(f"| {t} | {s} | {span} | {counts(li)} | {lead} | {stability} |")
    out += ["", "## 仅供核对样本构成", "", "一图一票。组合图作为一个主型。"+counts(rows),
            "", "按主要构件查看时可能重叠。"+counts(rows,True),
            "", "复现与扩样共用图号去重。新增观察没有复现代码。仅用批次定位来源。", "",
            "| 批次 | 图/篇/题 | 主图型 |","|---|---|---|"]
    for label,li in groups(rows,"batch"):
        out.append(f"| {label} | {'/'.join(map(str,coverage(li)))} | {counts(li)} |")
    return "\n".join(out)+"\n"


def report(rows, task, structure, traits=(), limit=4):
    sections = query(rows, task, structure, traits)
    direct = sections[0][1]
    exact = bool(task and structure)
    result = {"task":task, "structure":structure, "size":coverage(direct),
              "profile":profile(direct) if exact else None, "conditions":[],
              "examples":examples(direct,limit) if exact else []}
    if not exact or not direct:
        if exact:
            source = [li for label,li in sections if label.startswith("同")]
        else:
            source = [direct]
        for group in source:
            for t,s,li in table_rows(group):
                result["conditions"].append(dict(task=t, structure=s,
                    coverage=coverage(li), counts=counts(li)))
    if traits:
        matches = sections[1][1]
        hints = []
        for r in direct:
            tags = set(r["traits"].split("|"))
            terms = " ".join([r["question"],r["original"],r["note"]])
            if r not in matches and all(t in tags or t in terms for t in traits):
                hints.append(r)
        result["tags"] = dict(requested=list(traits), matched=coverage(matches),
                              mentions=coverage(hints), text_examples=examples(hints,limit),
                              untagged=sum(not r["traits"] for r in direct),
                              examples=examples(matches,limit))
    return result


def describe(info):
    print("本次条件", info["task"] or "各任务", "/", info["structure"] or "各结构",
          "  %d 图 / %d 篇 / %d 题" % info["size"])
    p = info["profile"]
    if not info["size"][0]:
        print("本次允许范围内无同条件先例。可按数据关系提出库外方案。")
    if p and p["families"]:
        print("　".join(f"{k}首位 {'、'.join(v)}" for k,v in zip(UNIT_NAMES,p["leaders"])))
        print(p["signal"], (f"（留题复核 {p['sensitivity']}/{p['coverage'][2]}）"
                          if p["sensitivity"] is not None else ""))
        for f in p["families"]:
            n, papers, topics = f["coverage"]
            values = " / ".join(f"{v:.1%}" for v in f["shares"])
            print(f"  {f['family']}　{n} 图 / {papers} 篇 / {topics} 题　按图、篇、题 {values}")
        print("　".join(f"{k}组 {v}" for k,v in p["cohorts"].items()))
    if info["conditions"]:
        print("分开比较以下条件，不合并投票。" if p is None else "相邻条件仅供启发，不计入本次样本。")
        for c in info["conditions"]:
            print(f"  {c['task']} / {c['structure']}　%d 图 / %d 篇 / %d 题" % c["coverage"],c["counts"])
    shown = set()
    def show(ex):
        for r in ex:
            if r['id'] in shown:
                print(f"- {r['id']}（见上方示例）")
                continue
            shown.add(r['id'])
            print(f"- {r['id']} p.{r['page']} · {r['cohort']} · {r['question']} → {r['original']}")
    show(info["examples"])
    if "tags" in info:
        tags = info["tags"]
        print(f"另列已标所查标签 {tags['matched'][0]} 图，未编码标签的图有 {tags['untagged']} 张。"
              "缺少标签不表示图中没有这一特征。")
        show(tags["examples"])
        if tags["mentions"][0]:
            print("另有文字线索 %d 图，未经独立标签确认，未另加票。" % tags["mentions"][0])
            show(tags["text_examples"])
    print("先例只调整考虑顺序。根据数据、题意与读图效果改选。出处见 chart-cases.csv。")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--task", help="读图任务，如 类别比较")
    ap.add_argument("--structure", help="数据关系，如 同量分组")
    ap.add_argument("--trait", action="append", default=[], help="单列已标该特征的子集，可重复")
    ap.add_argument("--exclude-problem",action="append",default=[],help="整题排除，如 2023-C")
    ap.add_argument("--exclude-id",action="append",default=[],help="排除图号 ID")
    ap.add_argument("--exclude-team",action="append",default=[],help="排除整篇论文")
    ap.add_argument("--exclude-test-teams",action="store_true",help="移除已标记为历史盲测同队的记录")
    ap.add_argument("--cohort",choices=["已复现","扩样"],help="只查一个来源组")
    ap.add_argument("--limit",type=int,default=4,help="每组最多展示的实例数，不影响统计")
    ap.add_argument("--json",action="store_true",help="查询结果输出为 JSON")
    mode=ap.add_mutually_exclusive_group()
    for k,v in [("list","可用任务与结构"),("summary","完整速查表"),("refresh","更新速查表"),("check","核对台账和速查表")]:
        mode.add_argument("--"+k,action="store_true",help=v)
    args=ap.parse_args()
    filtered = args.exclude_problem or args.exclude_id or args.exclude_team or args.exclude_test_teams or args.cohort
    full = args.check or args.refresh or args.summary
    if args.limit < 0:
        ap.error("limit must be nonnegative")
    if full and filtered:
        ap.error("Full-library modes cannot be combined with holdout filters.")
    if (full or args.list) and (args.task or args.structure or args.trait or args.json):
        ap.error("Use query mode for these options.")
    try:
        all_rows=load()
        rows=training_rows(all_rows,args.exclude_problem,args.exclude_id,args.exclude_team,
                           args.exclude_test_teams,args.cohort)
    except ValueError as error:
        ap.error(str(error))
    if full:
        path=REF/"chart-counts.md"
        expected=overview(rows)
        if args.summary:
            print(expected,end="")
            return
        if args.refresh:
            path.write_text(expected,encoding="utf-8")
        if path.read_text(encoding="utf-8")!=expected:
            ap.error("Stale chart-counts.md. Review coding before --refresh.")
        print("图、篇、题",*coverage(rows),"　已复现 / 扩样",
              sum(r["cohort"]=="已复现" for r in rows),"/",sum(r["cohort"]=="扩样" for r in rows))
        return
    if args.list:
        for t,li in groups(rows,"task"):
            print(t, " / ".join(s for s,_ in groups(li,"structure")))
        print("已标特征", " / ".join(sorted({v for r in rows for v in r["traits"].split("|") if v})))
        return
    if not (args.task or args.structure or args.trait):
        ap.error("Choose --task, --structure, --trait, --summary or --list.")
    # Allow empty queries after exclusions without revealing the held-out vocabulary.
    if not filtered:
        for key,v in (("task",args.task),("structure",args.structure)):
            if v and not any(r[key]==v for r in rows):
                ap.error("Unknown "+key+". Use --list.")
    info=report(rows,args.task,args.structure,args.trait,args.limit)
    if args.json:
        print(json.dumps(info,ensure_ascii=False,indent=2))
    else:
        describe(info)


if __name__=="__main__":
    main()
