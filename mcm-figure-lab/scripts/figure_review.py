"""Audit Matplotlib artists against independent values and export checkable PDF/PNG pairs.

Use review(fig, checks) in plotting code. See references/figure-review.md.
Running this file as a script only verifies existing local issue reports and digests.
"""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import os
import re

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f，。；：、（）【】《》]")


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def _issue(issues, code, who, detail, severity="review"):
    item = dict(code=code, name=str(who), detail=str(detail), severity=severity)
    if item not in issues:
        issues.append(item)


def _compare(issues, label, name, actual, expected, rtol, atol):
    import numpy as np
    actual, expected = [np.ma.asarray(v, dtype=float).filled(np.nan) for v in (actual, expected)]
    if actual.shape != expected.shape:
        _issue(issues, "shape", name, f"{label} {actual.shape} vs {expected.shape}", "error")
        return
    close = np.isclose(actual, expected, equal_nan=True, atol=atol, rtol=rtol)
    if not close.all():
        idx = tuple(int(i) for i in np.argwhere(~close)[0])
        msg = f"{label}{idx} shows {actual[idx]:.10g}, expected {expected[idx]:.10g} ({int((~close).sum())} mismatches)"
        _issue(issues, "value", name, msg, "error")
    if np.isinf(actual).any() or not np.isfinite(actual).any():
        _issue(issues, "nonfinite", name, f"{label} has infinity or no finite values", "error")


def _inspect_series(fig, spec, issues, rtol, atol, cropped, bar_bases):
    import numpy as np
    kind, artist, ex, ey, name = spec
    actual_label = str(artist.get_label() or "")
    if name and not name.startswith("_") and actual_label and not actual_label.startswith("_") and actual_label != name:
        _issue(issues, "series-name", name, "Artist label is "+actual_label, "error")
    if kind in ("bar", "barh"):
        objects = list(artist.patches)
        if not objects:
            _issue(issues, "empty", name, "No bars", "error")
            return 0
        rects = np.asarray([p.get_bbox().bounds for p in objects])
        left, bottom, width, height = rects.T
        if kind == "bar":
            x, y, base = left + width/2, height, bottom
        else:
            x, y, base = width, bottom + height/2, left
        if name in bar_bases:
            _compare(issues,"base",name,base,bar_bases[name],rtol,atol)
        elif not np.allclose(base, 0, rtol=0, atol=atol):
            _issue(issues, "bar-base", name, "Nonzero bar origin. Check floating or stacked bars.")
        points = np.vstack((np.column_stack((left, bottom)),np.column_stack((left+width, bottom+height))))
    elif kind in ("line", "scatter"):
        objects = [artist]
        vals = artist.get_xydata() if kind == "line" else artist.get_offsets()
        points = np.ma.asarray(vals,dtype=float).filled(np.nan)
        x, y = points.T
    elif kind == "image":
        objects = [artist]
        _compare(issues, "matrix", name, artist.get_array(), ey, rtol, atol)
        xmin, xmax, ymin, ymax = artist.get_extent()
        points = np.array([[xmin, ymin],[xmax,ymax]],dtype=float)
        vals = np.ma.asarray(artist.get_array(),dtype=float).filled(np.nan)
        lo, hi = artist.get_clim()
        if vals.ndim == 2 and np.isfinite(vals).any() and lo is not None and hi is not None:
            if np.nanmin(vals) < lo-atol or np.nanmax(vals) > hi+atol:
                _issue(issues, "color-range", name, "Color limits truncate matrix values")
    else:
        raise ValueError(f"Unknown check kind {kind}")
    if kind != "image":
        _compare(issues,"x",name,x,ex,rtol,atol)
        _compare(issues,"y",name,y,ey,rtol,atol)
    ax = objects[0].axes
    if (ax is None or ax.figure is not fig or
            any(o.axes is not ax or not o.get_visible() or o.get_alpha()==0 for o in objects)
            or not ax.get_visible()):
        _issue(issues, "hidden", name, "Missing, detached or hidden marks", "error")
    elif name not in cropped and ax.name == "rectilinear":
        finite = points[np.isfinite(points).all(axis=1)]
        if len(finite):
            display = ax.transData.transform(finite)
            bbox = ax.get_window_extent()
            bad = ((display[:,0] < bbox.x0-0.6) | (display[:,0] > bbox.x1+0.6) |
                   (display[:,1] < bbox.y0-0.6) | (display[:,1] > bbox.y1+0.6))
            if bad.any():
                _issue(issues, "data-crop", name, f"{int(bad.sum())} points or bar corners outside the axes")
    return int(np.size(ey))


def _layout(fig, issues, english):
    from matplotlib.text import Text
    from matplotlib.transforms import Bbox
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    texts = []
    unit = fig.dpi/72
    legends = {id(t) for ax in fig.axes for lg in [ax.get_legend()] if lg for t in lg.get_texts()}
    # Tick locators may create labels beyond the visible limits. Only ticks that
    # the renderer selected count as page content. Exclude disabled axes too.
    skip=set()
    for ax in fig.axes:
        for axis in (ax.xaxis,ax.yaxis):
            visible={id(t) for t in axis.get_ticklabels(which="both")} if ax.axison and axis.get_visible() else set()
            low,high=sorted(axis.get_view_interval())
            eps=max(high-low,1e-20)*1e-10
            for tick in axis.get_major_ticks()+axis.get_minor_ticks():
                for t in (tick.label1,tick.label2):
                    if id(t) not in visible or not tick.get_visible() or not low-eps <= tick.get_loc() <= high+eps:
                        skip.add(id(t))
            if not ax.axison or not axis.get_visible():
                skip.update((id(axis.label),id(axis.offsetText)))
        if not ax.get_visible():
            skip.update(id(t) for t in ax.findobj(match=Text))
    for t in fig.findobj(match=Text):
        if id(t) in skip:
            continue
        s = t.get_text().strip()
        if not t.get_visible() or not s or t.get_alpha()==0:
            continue
        if t.axes is not None and not t.axes.get_visible():
            continue
        # Annotation.get_window_extent includes the arrow, which may cross the target.
        box = Text.get_window_extent(t,renderer)
        if min(box.width,box.height)<=0:
            continue
        if english and CJK.search(s):
            _issue(issues,"language",s,"CJK in paper artwork")
        if (box.x0 < -unit or box.y0 < -unit or box.x1 > fig.bbox.width+unit or
                box.y1 > fig.bbox.height+unit):
            _issue(issues,"text-crop",s,"Label crosses the page boundary")
        for prev, other in texts:
            overlap = Bbox.intersection(box,other)
            if (overlap is not None and min(overlap.width,overlap.height)>1.2*unit and
                    overlap.width*overlap.height > .10*min(box.width*box.height,other.width*other.height)):
                _issue(issues,"text-overlap",s,"Touches "+prev)
        texts.append((s,box))
        if t.axes is None or id(t) in legends or t not in t.axes.texts or t.get_bbox_patch() is not None:
            continue
        inner = box.expanded(.88,.66)
        for ax in fig.axes:
            if not ax.get_visible() or not ax.bbox.overlaps(inner):
                continue
            for group in ax.collections:
                from matplotlib.collections import PathCollection
                if not isinstance(group, PathCollection) or not group.get_visible() or group.get_alpha()==0:
                    continue
                coords=group.get_offset_transform().transform(group.get_offsets())
                if any(inner.contains(x,y) for x,y in coords):
                    _issue(issues,"label-on-mark",s,"Scatter point under the text")
            for line in ax.lines:
                if not line.get_visible() or line.get_alpha()==0:
                    continue
                if line.get_linestyle() in ("None","none",""," "):
                    if line.get_marker() not in ("None","none",""," "):
                        if any(inner.contains(x,y) for x,y in line.get_transform().transform(line.get_xydata())):
                            _issue(issues,"label-on-mark",s,"Point under the text")
                    continue
                if line.get_transform().transform_path(line.get_path()).intersects_bbox(inner,filled=False):
                    _issue(issues,"label-on-line",s,"Trace or reference line under the text")
                    break
    return len(texts)


def _visual_keys(fig, checks, issues):
    """Look for a contradicted legend, marks behind a key or scaled fixed ticks."""
    import numpy as np
    from matplotlib import colors, ticker
    from matplotlib.container import BarContainer
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    from matplotlib.collections import PathCollection

    def swatch(a):
        if isinstance(a,BarContainer):
            a = a.patches[0] if a.patches else None
        if isinstance(a, Line2D):
            return ("line", tuple(colors.to_rgba(a.get_color())[:3]), a.get_linestyle(), a.get_marker())
        if isinstance(a,Patch):
            return ("patch", tuple(a.get_facecolor()[:3]))
        if isinstance(a,PathCollection) and len(a.get_facecolors())==1:
            return ("point", tuple(map(float, a.get_facecolors()[0,:3])))
        return None

    for ax in fig.axes:
        if not ax.get_visible():
            continue
        for axis in (ax.xaxis, ax.yaxis):
            if (ax.images or not ax.axison or not axis.get_visible() or axis.get_scale()!="linear"
                    or not isinstance(axis.get_major_locator(), ticker.FixedLocator)
                    or isinstance(axis.get_major_formatter(),ticker.ScalarFormatter)):
                continue
            positions=[]; labels=[]
            low, high=sorted(axis.get_view_interval())
            for t in axis.get_major_ticks():
                if not low<=t.get_loc()<=high or not t.get_visible():
                    continue
                text = next((m.get_text() for m in (t.label1,t.label2) if m.get_visible()),"")
                if not text:
                    continue
                try:
                    labels.append(float(text.replace("−","-").replace(",","")))
                except ValueError:
                    positions=[]
                    break
                positions.append(t.get_loc())
            if len(positions)>=3 and not np.allclose(positions,labels):
                x=np.array(positions); y=np.array(labels)
                # Numeric category indices often represent uneven discrete settings.
                if np.allclose(x,np.arange(len(x))) and not np.allclose(x, y):
                    continue
                if np.allclose(np.diff(x),np.diff(x)[0]) and np.all(np.diff(x)>0):
                    _issue(issues,"tick-scale",axis.axis_name,"Fixed numeric labels differ from coordinates. Check units.")
        lg=ax.get_legend()
        if lg is None or not lg.get_visible():
            continue
        pairs=list(zip(*ax.get_legend_handles_labels()))
        key=getattr(lg,"legend_handles",getattr(lg,"legendHandles",[]))
        for handle, text in zip(key,lg.get_texts()):
            token=swatch(handle)
            matches={label for h,label in pairs if token is not None and swatch(h)==token}
            if len(matches)==1 and text.get_text() not in matches:
                _issue(issues,"legend",text.get_text(),"Key matches "+next(iter(matches))+". Check aliases.")
        opaque=lg.get_frame_on() and lg.get_frame().get_facecolor()[-1]>.55
        boxes=([lg.get_window_extent().expanded(.92,.85)] if opaque else
               [t.get_window_extent().expanded(.90,.78) for t in lg.get_texts()])
        for kind,artist,_,_,name in checks:
            if kind not in ("line","scatter") or artist.axes is not ax:
                continue
            if kind=="line":
                coords=artist.get_transform().transform(artist.get_xydata())
            else:
                coords=artist.get_offset_transform().transform(artist.get_offsets())
            for box in boxes:
                if not box.overlaps(ax.bbox):
                    continue
                x,y=coords.T
                inside=((x>box.x0)&(x<box.x1)&(y>box.y0)&(y<box.y1))
                if np.any(inside):
                    _issue(issues,"legend-cover",name,"Legend overlaps one or more observations")
                    break


def _separations(fig, cases, width, issues):
    """Measure declared point pairs at the intended placement width. No style edits."""
    import numpy as np
    from matplotlib.collections import PathCollection
    from matplotlib.lines import Line2D
    width = float(width if width is not None else fig.get_figwidth()*72)
    if not np.isfinite(width) or width<=0:
        raise ValueError("print_width_pt must be positive")
    scale=width/(72*fig.get_figwidth())
    def location(mark, index, name):
        ax=mark.axes
        if ax is None or ax.figure is not fig or not ax.get_visible() or not mark.get_visible() or mark.get_alpha()==0:
            raise ValueError("Marks must be visible on this figure")
        if ax.name=='3d':
            raise ValueError("Use the final 2-D projection for a spatial mark")
        def take(seq,default=0):
            return seq[index%len(seq)] if len(seq) else default
        if isinstance(mark,PathCollection):
            offsets=mark.get_offsets()
            if not 0<=index<len(offsets) or not len(mark.get_sizes()):
                raise ValueError("Expected a valid scatter offset and point size")
            center=mark.get_offset_transform().transform(offsets[index])
            path=take(mark.get_paths())
            bounds=path.get_extents()
            diameter=max(bounds.width,bounds.height)*np.sqrt(take(mark.get_sizes()))
            edge=take(mark.get_linewidths()) if len(mark.get_edgecolors()) else 0.
        elif isinstance(mark,Line2D):
            if mark.get_marker() in (None,'','None','none',' ') or mark.get_markevery() is not None:
                raise ValueError("Expected all markers visible on a Line2D")
            if not 0<=index<len(mark.get_xydata()):
                raise ValueError("No such marker index")
            center=mark.get_transform().transform(mark.get_xydata()[index])
            diameter=mark.get_markersize()
            edge=mark.get_markeredgewidth() if str(mark.get_markeredgecolor()).lower()!='none' else 0.
        else:raise ValueError("Use a 2-D scatter or marked Line2D")
        if not np.isfinite([*center,diameter,edge]).all() or diameter<=0:
            raise ValueError("Missing position or invalid marker size")
        if not fig.bbox.contains(*center) or (mark.get_clip_on() and not ax.bbox.contains(*center)):
            _issue(issues,"mark-outside",name,"A declared center is outside the visible bounds")
        return np.asarray(center,dtype=float),(diameter+edge)*scale/2
    out=[]
    for name,first,i,second,j,gap in cases:
        if not np.isfinite(gap) or gap<0:raise ValueError("Supply a nonnegative desired gap in printed points")
        p,r=location(first,i,name)
        q,s=location(second,j,name)
        distance=float(np.linalg.norm(p-q)*width/fig.bbox.width)
        clearance=float(distance-r-s)
        out.append(dict(name=name,width_pt=width,center_pt=distance,clearance_pt=clearance,desired_pt=float(gap)))
        # Equality at the requested gap is allowed. Display transforms can vary by a few ulps.
        if clearance<gap-1e-9:
            _issue(issues,'mark-spacing',name,f"Printed gap {clearance:.6g} pt, requested {gap:g} pt")
    return out




def review(fig, checks, *, cropped=(), english=True, rtol=1e-8, atol=1e-9, labels=(),
           bar_bases=None, separations=(), print_width_pt=None):
    """No mutation of data or style. A warning requests inspection, not rejection."""
    issues=[]
    labels_seen=_layout(fig,issues,english)
    checks=list(checks)
    _visual_keys(fig, checks,issues)
    bound=0
    checked=[]
    bar_bases={} if bar_bases is None else bar_bases
    for name in bar_bases:
        if sum(item[-1]==name and item[0] in ("bar","barh") for item in checks)!=1:
            raise ValueError("Bind one bar series per declared base: "+str(name))
    for entry in checks:
        n=_inspect_series(fig,entry,issues,rtol,atol,set(cropped),bar_bases)
        bound+=n
        checked.append(dict(kind=entry[0],name=entry[-1],values=n))
    for label,actual,expected in labels:
        if list(map(str,actual))!=list(map(str,expected)):
            _issue(issues,"labels",label,"Labels or order differ from source","error")
    if not checked:
        _issue(issues,"unbound","data","No numeric series supplied for validation")
    result=dict(series=checked,values=bound,labels_seen=labels_seen,issues=issues)
    if separations:result["separations"]=_separations(fig,separations,print_width_pt,issues)
    return result


def _pdf(path, issues, english):
    import pymupdf
    with pymupdf.open(path) as doc:
        if len(doc)!=1:
            _issue(issues,"page-count",path.name,f"Expected one page, found {len(doc)}","error")
        for page in doc:
            text=page.get_text()
            if not text.strip():
                _issue(issues,"pdf-text",path.name,"No selectable text. Inspect the rendered page.")
            elif english and CJK.search(text):
                _issue(issues,"pdf-language",path.name,"CJK in exported selectable text")
            pix=page.get_pixmap(matrix=pymupdf.Matrix(.75,.75),colorspace=pymupdf.csGRAY)
            if min(pix.samples,default=255)>248:
                _issue(issues,"blank",path.name,"Page appears empty","error")


def export(fig, checks, stem, *, sources=(), dpi=215, **options):
    """Write a candidate under a new name; never replace a previous run."""
    stem=Path(stem)
    targets=[Path(str(stem)+s) for s in (".pdf",".png",".review.json")]
    if any(p.exists() for p in targets):
        raise FileExistsError("Choose a new export name or run folder: "+str(stem))
    stem.parent.mkdir(parents=True,exist_ok=True)
    pdf,png,report=targets
    sources=list(map(Path,sources))
    if any(not p.is_file() for p in sources):
        raise FileNotFoundError("A declared source does not exist.")
    before={p:digest(p) for p in sources}
    result=review(fig,checks,**options)
    fig.savefig(pdf,metadata={"CreationDate":None,"ModDate":None})
    fig.savefig(png,dpi=dpi)
    _pdf(pdf,result["issues"],options.get("english",True))
    result["files"]=[]
    for p in sources+[pdf,png]:
        checksum=digest(p)
        if p in before and checksum!=before[p]:
            _issue(result["issues"],"stale",p.name,"Source changed while rendering","error")
        result["files"].append(dict(path=Path(os.path.relpath(p,report.parent)).as_posix(),
                                    sha256=checksum,role="source" if p in before else "output"))
    result["unresolved"]=len(result["issues"])
    report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return result


def verify(report):
    report=Path(report)
    result=json.loads(report.read_text(encoding="utf-8-sig"))
    issues=list(result["issues"])
    if not any(r["role"]=="output" for r in result["files"]):
        _issue(issues,"missing-output",report.name,"Report has no output files","error")
    for record in result["files"]:
        path=report.parent/record["path"]
        if not path.is_file() or digest(path)!=record["sha256"]:
            _issue(issues,"stale",record["path"],record["role"]+" missing or changed","error")
    return issues


if __name__=="__main__":
    ap=argparse.ArgumentParser(description="Check local figure reports and file freshness.")
    ap.add_argument("reports",nargs="+",type=Path,help="Trusted local .review.json or run directory")
    args=ap.parse_args()
    reports=[r for p in args.reports for r in (sorted(p.glob("*.review.json")) if p.is_dir() else [p])]
    if not reports:ap.error("No reports to review.")
    count=0
    for report in reports:
        issues=verify(report)
        print(report.name,len(issues))
        for item in issues:
            print(" ",item["code"],item["name"],item["detail"])
        count+=len(issues)
    raise SystemExit(int(bool(count)))
