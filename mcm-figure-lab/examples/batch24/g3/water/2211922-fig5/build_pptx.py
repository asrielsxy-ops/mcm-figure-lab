"""Create editable.pptx offline from diagram.json (requires python-pptx)."""
import io
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
from pptx import Presentation

ROOT = Path(__file__).resolve().parent
NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "p14": "http://schemas.microsoft.com/office/powerpoint/2010/main"}
for prefix, uri in NS.items():
    ET.register_namespace(prefix, uri)
EMU = 9525
SIDES = {"top": 0, "left": 1, "bottom": 2, "right": 3}


def sub(parent, tag, **attrs):
    ns, name = tag.split(":")
    return ET.SubElement(parent, f"{{{NS[ns]}}}{name}", {k:str(v) for k,v in attrs.items()})


def pos(properties, box, flips=None, group=False):
    xf = sub(properties, "a:xfrm", **(flips or {}))
    x,y,w,h = [round(v*EMU) for v in box]
    sub(xf,"a:off",x=x,y=y)
    sub(xf,"a:ext",cx=w,cy=h)
    if group:
        sub(xf,"a:chOff",x=x,y=y)
        sub(xf,"a:chExt",cx=w,cy=h)


def fill(parent, color):
    if color:
        sub(sub(parent, "a:solidFill"), "a:srgbClr",val=color)
    else:
        sub(parent, "a:noFill")


def shape(tree, shape_id, name, box, geom="rect", face=None, border=None,
          thickness=0, rounding=0, dash=False, textbox=False):
    sh = sub(tree, "p:sp")
    nv = sub(sh, "p:nvSpPr")
    sub(nv, "p:cNvPr", id=shape_id,name=name)
    sub(nv, "p:cNvSpPr", **({"txBox":"1"} if textbox else {}))
    sub(nv, "p:nvPr")
    sp = sub(sh, "p:spPr")
    pos(sp,box)
    geo = sub(sp, "a:prstGeom",prst=geom)
    adjustments = sub(geo, "a:avLst")
    if rounding:
        sub(adjustments, "a:gd",name="adj",fmla=f"val {round(100000*rounding/min(box[2:]))}")
    fill(sp,face)
    line = sub(sp,"a:ln",w=round(thickness*EMU),cap="flat")
    fill(line,border)
    if dash:
        seg=sub(line,"a:custDash")
        sub(seg,"a:ds",d="800000",sp="300000")
    return sh


def label(parent,text,font,size,color,bold=False,italic=False,align="ctr",linegap=None):
    body=sub(parent,"p:txBody")
    sub(body,"a:bodyPr",wrap="none",anchor="ctr",lIns="0",rIns="0",tIns="0",bIns="0")
    sub(body,"a:lstStyle")
    for content in text.splitlines():
        p=sub(body,"a:p")
        pp=sub(p,"a:pPr",algn=align)
        if linegap:
            spc=sub(pp,"a:lnSpc")
            sub(spc,"a:spcPts",val=round(linegap*75))
        run=sub(p,"a:r")
        props=sub(run,"a:rPr",lang="en-US",sz=round(size*75),
                  b=int(bold),i=int(italic),dirty=0)
        fill(props,color)
        sub(props,"a:latin",typeface=font)
        sub(run,"a:t").text=content
        sub(p,"a:endParaRPr",lang="en-US",sz=round(size*75))


def connector(tree, shape_id, edge, node_ids):
    sx,sy=edge["start"]; tx,ty=edge["end"]
    sh=sub(tree,"p:cxnSp")
    nv=sub(sh,"p:nvCxnSpPr")
    name=lambda ep:ep[0] if ep else "external"
    sub(nv,"p:cNvPr",id=shape_id,name=f"Water flow: {name(edge['source'])} → {name(edge['target'])}")
    pins=sub(nv,"p:cNvCxnSpPr")
    for key,tag in [("source","stCxn"),("target","endCxn")]:
        if edge[key]:
            node,side=edge[key]
            sub(pins,"a:"+tag,id=node_ids[node],idx=SIDES[side])
    sub(nv,"p:nvPr")
    props=sub(sh,"p:spPr")
    flips={**({"flipH":1} if sx>tx else {}), **({"flipV":1} if sy>ty else {})}
    pos(props,[min(sx,tx),min(sy,ty),abs(tx-sx),abs(ty-sy)],flips)
    sub(sub(props,"a:prstGeom",prst="line"),"a:avLst")
    line=sub(props,"a:ln",w=round(edge["shaft"]*EMU),cap="flat")
    fill(line,edge["color"])
    sub(line,"a:prstDash",val="solid")
    sub(line,"a:headEnd",type="none")
    # Short block-like arrows in the second source use a broad, stubby tip.
    sub(line,"a:tailEnd",type="triangle",w="med" if edge["shaft"]<8 else "sm",
        len="sm" if edge["head_length"]/edge["shaft"]<2 else "med")


def math_group(tree, shape_id, group):
    gp=sub(tree,"p:grpSp")
    nv=sub(gp,"p:nvGrpSpPr")
    sub(nv,"p:cNvPr",id=shape_id,name=group["label"])
    sub(nv,"p:cNvGrpSpPr")
    sub(nv,"p:nvPr")
    pieces=group["pieces"]
    boxes=[[i["x"],i["y"]-i["size"]*.90,max(i["size"]*.75,len(i["text"])*i["size"]*.56),i["size"]*1.25] for i in pieces]
    x=min(b[0] for b in boxes); y=min(b[1] for b in boxes)
    pos(sub(gp,"p:grpSpPr"),[x,y,max(b[0]+b[2] for b in boxes)-x,
                              max(b[1]+b[3] for b in boxes)-y],group=True)
    for i,(piece,box) in enumerate(zip(pieces,boxes),1):
        t=piece["text"]
        part=shape(gp,shape_id+i,group["label"]+" "+t,box,textbox=True)
        label(part,t,"Cambria",piece["size"],"000000",italic=any(c.isalpha() for c in t),align="l")
    return shape_id+len(pieces)+1


def render(tree,spec):
    idx=2
    for f in spec["frames"]:
        shape(tree,idx,"Reservoir control volume",f["box"],border=f["color"],thickness=f["width"],dash=True)
        idx+=1
    node_ids={}
    for n in spec["nodes"]:
        sh=shape(tree,idx,n["text"].replace("\n"," "),n["box"],"roundRect" if n["radius"] else "rect",
                 n["fill"],n["stroke"],n["lw"],n["radius"])
        label(sh,n["text"],n["font"],n["size"],n["ink"],bold=n["bold"],linegap=n["linegap"])
        node_ids[n["id"]]=idx
        idx+=1
    for e in spec["edges"]:
        connector(tree,idx,e,node_ids)
        idx+=1
    for group in spec["math"]:
        idx=math_group(tree,idx,group)


def main():
    spec=json.loads((ROOT/"diagram.json").read_text(encoding="utf-8"))
    layout=Presentation()
    layout.slides.add_slide(layout.slide_layouts[6])
    blank=io.BytesIO()
    layout.save(blank)
    blank.seek(0)
    with ZipFile(blank) as source, ZipFile(ROOT/"editable.pptx","w",ZIP_DEFLATED) as dest:
        for name in source.namelist():
            raw=source.read(name)
            if name=="ppt/slides/slide1.xml":
                slide=ET.fromstring(raw)
                render(slide.find("p:cSld/p:spTree",NS),spec)
                raw=ET.tostring(slide, encoding="utf-8",xml_declaration=True)
            elif name=="ppt/presentation.xml":
                pres=ET.fromstring(raw)
                sz=pres.find("p:sldSz",NS)
                sz.set("cx",str(round(spec["width"]*EMU)))
                sz.set("cy",str(round(spec["height"]*EMU)))
                raw=ET.tostring(pres, encoding="utf-8",xml_declaration=True)
            dest.writestr(name,raw)


if __name__=="__main__":
    main()
