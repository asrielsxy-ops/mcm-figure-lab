"""Draw Brunei's GGDP trajectories from the yearly digitised chart values."""
import csv
import json
from pathlib import Path

from matplotlib.font_manager import findfont, FontProperties
import numpy as np
import pymupdf as pdf


ROOT=Path(__file__).resolve().parent
WIDTH,HEIGHT=1026,537
BLUE=(0,176/255,240/255)
ORANGE=(237/255,125/255,49/255)
TYPE=(89/255,)*3


def put_text(page,labels):
    path=str(findfont(FontProperties(family=["Times New Roman","Liberation Serif","STIXGeneral"])))
    font=pdf.Font(fontfile=path)
    with pdf.open() as glyphs:
        records=[]
        for value, box, angle in labels:
            p=glyphs.new_page(width=font.text_length(value,fontsize=60)+30,height=120)
            p.insert_text((8,78),value,fontname="Serif",fontfile=path,fontsize=60,color=TYPE)
            pic=p.get_pixmap(colorspace=pdf.csGRAY)
            pixels=np.frombuffer(pic.samples,np.uint8).reshape(pic.height,pic.width)
            ys,xs=np.nonzero(pixels<180)
            ink=pdf.Rect(xs.min()-.15,ys.min()-.15,xs.max()+1.15,ys.max()+1.15)
            target=pdf.Rect(box)
            if angle==45:
                # Match the envelope of the letters at 45 degrees, not the
                # surrounding rotated rectangle.
                points=np.column_stack((xs+.5,ys+.5))
                corners=np.array([[ink.x0,ink.y0],[ink.x1,ink.y0],[ink.x0,ink.y1],[ink.x1,ink.y1]])
                transform=np.array([[1,-1],[1,1]])/np.sqrt(2)
                outer=corners@transform
                projected=(points@transform-outer.min(axis=0))/np.ptp(outer,axis=0)
                lo,hi=projected.min(axis=0),projected.max(axis=0)
                span=np.array((target.width,target.height))/(hi-lo)
                first=np.array((target.x0,target.y0))-lo*span
                target=pdf.Rect(*first,*(first+span))
            records.append((p.number,ink,target,angle))
        for n,ink,target,angle in records:
            page.show_pdf_page(target,glyphs,n,clip=ink,rotate=angle,keep_proportion=False)


def render(rows,variant):
    def x(year):
        return 104.8+(year-1970)*7
    def y(billions):
        return 419.0-.89286*billions
    labels=[(r["text"],r["ink_box"],r["angle"]) for r in json.loads((ROOT/"text-layout.json").read_text())]
    with pdf.open() as draft:
        page=draft.new_page(width=WIDTH,height=HEIGHT)
        page.draw_line((103,419),(1017,419),color=(217/255,)*3,width=1.65)
        for field,colour in [("unchanged_approx_billion",BLUE),("reformed_approx_billion",ORANGE)]:
            line=[]
            for row in rows:
                if row[field]=="":
                    if len(line)>1:
                        page.draw_polyline(line,color=colour,width=2.25,lineJoin=1,lineCap=1)
                    line=[]
                    continue
                line.append((x(int(row["year"])),y(float(row[field]))))
            if len(line)>1:
                page.draw_polyline(line,color=colour,width=2.25,lineJoin=1,lineCap=1)
        # The printed recovery year and its existing guide locate the comparison.
        row=next(r for r in rows if int(r["year"])==2077)
        center=(x(2077),y(float(row["reformed_approx_billion"])))
        page.draw_line((center[0],419),(center[0],center[1]+1),color=(118/255,113/255,113/255),
                       width=1.8,dashes="[2 2] 0")
        page.draw_line((227,61.5),(269,61.5),color=BLUE,width=2.35,lineCap=1)
        page.draw_line((227,100.1),(269,100.1),color=ORANGE,width=2.35,lineCap=1)
        if variant:
            page.draw_circle(center,5.3,color=ORANGE,width=1.8)
            labels.append(("2077",[center[0]+10,center[1]+7,center[0]+51,center[1]+22],0))
        put_text(page,labels)
        with pdf.open() as out:
            panel_width=258.09
            printed=out.new_page(width=panel_width,height=panel_width*HEIGHT/WIDTH)
            printed.show_pdf_page(printed.rect,draft,keep_proportion=False)
            out.subset_fonts()
            out.save(ROOT/("variant.pdf" if variant else "redraw.pdf"),garbage=4,deflate=True,no_new_id=True)


if __name__=="__main__":
    with (ROOT/"data.csv").open(encoding="utf-8",newline="") as stream:
        values=list(csv.DictReader(stream))
    for variant in (False,True):
        render(values,variant)
