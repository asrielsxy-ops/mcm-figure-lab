"""Check a declared figure sequence against local PDFs. Optional fixed-width proof.
See references/paper-plan.md. All paths in a plan are relative to that plan.
"""
import argparse
import math
import json
from pathlib import Path
import sys
try:
    from .figure_review import verify
except ImportError:
    from figure_review import verify


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def vector_colors(page):
    for path in page.get_drawings():
        for field in ("color","fill"):
            rgb=path.get(field)
            if rgb and len(rgb)==3:
                yield "#"+"".join(f"{round(v*255):02x}" for v in rgb)


def dimensions(plan):
    values = (plan.get("width_pt", 450), plan.get("height_pt", 648))
    try:
        w, h = map(float, values)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Invalid page dimensions") from exc
    if any(isinstance(n, bool) for n in values) or not all(math.isfinite(n) and n > 0 for n in (w, h)):
        raise ValueError("Page dimensions must be positive and finite")
    return w, h


def check(path, *, plan_only=False):
    if not plan_only:
        import pymupdf as pdf
    path=Path(path)
    plan=read(path)
    root=path.parent
    captions=read(root/plan["captions"]) if plan.get("captions") and not plan_only else {}
    width, _ = dimensions(plan)
    findings=[]
    def flag(code,who,desc):
        findings.append({"code":code,"item":who,"detail":desc})
    if not plan.get("items"):
        flag("empty","plan","No paper items")
    seen=set()
    coverage={k:[] for k in plan.get("questions",{})}
    anchors={}
    metrics=[]
    roles={}
    for it in plan.get("items",[]):
        key=it["id"]
        if key in seen:
            flag("duplicate",key,"Duplicate object id")
        for req in it.get("after",[]):
            if req not in seen:
                flag("order",key,"Expected earlier in the paper: "+req)
        seen.add(key)
        for q in it.get("answers",[]):
            if q not in coverage:
                flag("question-id",key,q)
            else:
                coverage[q].append(key)
        for role,value in it.get("roles",{}).items():
            if role in roles and value!=roles[role]:
                flag("meaning",key,f"{role}: {value} vs {roles[role]}")
            roles.setdefault(role,value)
        if it.get("kind")=="text":
            if not it.get("location"):
                flag("locate",key,"Give the paragraph or appendix location")
            continue
        if plan_only:
            continue
        file=root/it.get("file",key+".pdf")
        if not file.is_file():
            flag("missing",key,file.name)
            continue
        if it.get("review"):
            report=root/it["review"]
            if not report.is_file():
                flag("report",key,"Missing export report")
            else:
                outputs={(report.parent/rec["path"]).resolve() for rec in read(report)["files"] if rec["role"]=="output"}
                if file.resolve() not in outputs:
                    flag("binding",key,"Figure not covered by this report")
                for issue in verify(report):
                    flag(issue["code"],key,issue["name"]+" / "+issue["detail"])
        with pdf.open(file) as doc:
            if len(doc)!=1:
                flag("pages",key,"Expected a one-page figure")
                continue
            page=doc[0]
            cap=captions.get(key,it.get("caption",""))
            if "captions" in plan and not cap.strip():
                flag("caption",key,"No corresponding caption")
            text=" ".join(page.get_text().split())
            for term in it.get("expect",[]):
                if term not in text:
                    flag("word",key,"Missing in graphic: "+term)
            for term in it.get("caption_contains",[]):
                if term not in cap:
                    flag("caption-detail",key,term)
            if it.get("swatches"):
                observed=set(vector_colors(page))
                for role in it["swatches"]:
                    swatch=plan.get("palette",{}).get(role,"").lower()
                    if swatch not in observed:
                        flag("color",key,role+" "+swatch+" not found in vector strokes/fills")
            for group in it.get("align",[]):
                cfg=plan["align"][group]
                axis=cfg.get("axis","x")
                start=0 if axis=="x" else 1
                span=page.rect.width if start==0 else page.rect.height
                words=page.get_text("words")
                pts=[]
                for label in cfg["labels"]:
                    positions=[(w[start]+w[start+2])/(2*span) for w in words if w[4]==label]
                    if len(positions)!=1:
                        flag("anchor",key,group+" requires a unique "+label)
                        break
                    pts.append(positions[0])
                else:
                    if any(b<=a for a,b in zip(pts,pts[1:])):
                        flag("axis-order",key,group)
                    anchors.setdefault(group,{})[key]=pts
            metrics.append(dict(id=key,height_pt=round(page.rect.height*width/page.rect.width,3)))
    for q,locs in coverage.items():
        if not locs:
            flag("coverage",q,"No location for "+str(plan["questions"][q]))
    for key in captions.keys()-seen:
        flag("orphan",key,"Unmatched caption")
    drift={}
    for name,cfg in ([] if plan_only else plan.get("align",{}).items()):
        coords=anchors.get(name,{})
        if len(coords)<2:
            flag("alignment",name,"Need two comparable axes")
            continue
        delta=max((max(v)-min(v) for v in zip(*coords.values())),default=0)
        drift[name]=round(delta,7)
        if delta>cfg.get("tolerance",.01):
            flag("alignment",name,f"Maximum displacement {delta:.2%} of page")
    return dict(mode="plan" if plan_only else "exports",coverage=coverage,width_pt=width,graphics=metrics,
                height_pt=None if plan_only else round(sum(m["height_pt"]for m in metrics),3),
                max_relative_displacement=drift,issues=findings)


def proof(path,out=None,font_file=None):
    """Keep declared order, figure scale and separate captions. Never shrink to fill."""
    import pymupdf as pdf
    path=Path(path)
    out=Path(out) if out is not None else None
    if out is not None and out.exists():
        raise FileExistsError("Keep the previous proof. Choose a fresh file.")
    plan=read(path);root=path.parent
    captions=read(root/plan["captions"]) if plan.get("captions") else {}
    w, h = dimensions(plan)
    if font_file:
        font=pdf.Font(fontfile=str(font_file))
    else:
        font=pdf.Font(fontname="tiro")
    def measure(t):
        return font.text_length(t,fontsize=10)
    def wrap(label):
        if any(not font.has_glyph(ord(c)) for c in label if not c.isspace()):
            raise ValueError("Use --font with a local font covering all caption characters")
        lines=[];s=""
        for word in label.split():
            run=(s+" "+word).strip()
            if measure(run)>w:
                if not s or measure(word)>w:raise ValueError("Split long captions into words")
                lines.append(s);run=word
            s=run
        return lines+[s] if s else lines
    y=h
    pages=[]
    measured=[]
    with pdf.open() as book:
        for it in plan["items"]:
            if it.get("kind")=="text":continue
            key=it["id"]
            cap=captions.get(key,it.get("caption",""))
            lines=wrap((key+"   "+cap).strip())
            with pdf.open(root/it.get("file",key+".pdf")) as doc:
                if len(doc)!=1:raise ValueError("Expected a single page: "+key)
                fh=w*doc[0].rect.height/doc[0].rect.width
                block=fh+5+12*len(lines)
                if block>h:raise ValueError(key+" exceeds the column height")
                if y+block>h or it.get("new_page"):
                    p=book.new_page(width=w+144,height=h+144)
                    p.insert_font(fontname="Paper",fontbuffer=font.buffer)
                    pages.append([]);y=0
                    measured.append(dict(items=[],blocks=[],capacity_pt=h))
                    p.insert_text((w/2+69,h+109),str(len(pages)),fontsize=10,fontname="Paper")
                pages[-1].append(key)
                entry=measured[-1]
                entry["items"].append(key)
                entry["blocks"].append(dict(id=key,top_pt=round(y,3),height_pt=round(block,3),caption_lines=len(lines)))
                entry["used_pt"]=round(y+block,3)
                entry["free_pt"]=round(h-y-block,3)
                if out is None:
                    y+=block+14
                    continue
                p.show_pdf_page(pdf.Rect(72,72+y,72+w,72+y+fh),doc,0)
                for i,line in enumerate(lines):
                    p.insert_text((72,72+y+fh+14+i*12),line,fontname="Paper",fontsize=10)
                y+=block+14
        if not pages:raise ValueError("No graphics in plan")
        if out is None:return measured
        book.subset_fonts()
        book.save(out,garbage=4,deflate=True)
    return pages


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan",type=Path)
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--proof",type=Path)
    group.add_argument("--measure",action="store_true",help="Measure pages with captions and spacing, no output PDF")
    group.add_argument("--plan-only",action="store_true",help="Check the declared sequence before the PDFs exist")
    parser.add_argument("--font",type=Path)
    args=parser.parse_args()
    result=check(args.plan,plan_only=args.plan_only)
    if args.measure and not result["issues"]:
        result["layout"]=proof(args.plan,None,args.font)
    if args.proof and not result["issues"]:
        result["proof_pages"]=proof(args.plan,args.proof,args.font)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    sys.exit(int(bool(result["issues"])))
