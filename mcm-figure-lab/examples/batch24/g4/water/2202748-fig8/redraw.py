"""Rebuild Fig. 8 from its 24 printed shares and measured text boxes."""
import csv
import json
from pathlib import Path
from shutil import copyfile
from vector_canvas import Drawing

ROOT = Path(__file__).resolve().parent
RESOURCES = ["Water", "Electricity"]
COLORS = [["#0070c0", "#c55a11", "#ffc000"], ["#4472c4", "#ed7d31", "#ffc000"]]

def render_original(rows):
    d = Drawing(ROOT/"redraw.pdf", 374, 157)
    layout = json.loads((ROOT/"layout.json").read_text(encoding="utf8"))
    # The paper placed the two native charts at different aspect ratios.
    panels = [(.18,4.83,181.02/533,151.30/295), (181.68,.33,192.15/506,155.90/336)]
    for p, frame in enumerate(panels):
        with d.frame(*frame):
            bottom, scale, right = [(224.5,2.3,520), (260.5,247/60,493)][p]
            for tick in range(0, [91,61][p],10):
                yy = bottom-tick*scale
                d.path([(60,yy),(right,yy)], "#d8d8d8", .85)
            rr = [r for r in rows if r["resource"]==RESOURCES[p]]
            for i,r in enumerate(rr):
                group, sector = divmod(i,3)
                x = ([[82,108,133],[197,222,248],[312,337,363],[427,452,478]][group][sector]
                     if p==0 else [81,105,129][sector]+108*group)
                h = float(r["share_percent"])*scale
                d.rect(x, bottom-h, [20,19][p], h, COLORS[p][sector])
            if p==1:
                d.path([(114,75.4),(141,65.2)],"#969696",.75)
                d.path([(414,66.5),(411,57.7)],"#969696",.75)
            for sector, x in enumerate(([147,224,320],[133,211,307])[p]):
                d.rect(x,[284,320][p],7,7,COLORS[p][sector])
            for role, text, bb in layout[p]:
                x,y,x2,y2=bb
                # Digits sometimes sit on coloured bars, which hide part of their
                # monochrome ink from a bounding-box detector.
                if role=="value":
                    x2=max(x2,x+(42 if len(text)==6 else 33))
                d.fitted((x,y,x2,y2),text,"Deng","#404040" if role=="value" else "#565656")
    d.save()

def render_variant():
    """The accepted grouped bars are the selected design for this case."""
    copyfile(ROOT/"redraw.pdf", ROOT/"variant.pdf")


if __name__=="__main__":
    with (ROOT/"shares.csv").open(encoding="utf8",newline="") as src:
        rows=list(csv.DictReader(src))
    render_original(rows)
    render_variant()
