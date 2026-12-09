"""Draw PDF primitives in a top-down coordinate system; subset the TrueType fonts."""
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
import os

import pymupdf
from PIL import ImageFont

FONT_FILES = {"Deng": "Deng.ttf", "Times": "times.ttf", "Palatino": "pala.ttf",
              "Serif": "georgia.ttf", "Sans": "segoeui.ttf", "Bold": "segoeuib.ttf"}

FALLBACK_FILES = {"Deng": "DejaVuSans.ttf", "Times": "DejaVuSerif.ttf",
                  "Palatino": "DejaVuSerif.ttf", "Serif": "DejaVuSerif.ttf",
                  "Sans": "DejaVuSans.ttf", "Bold": "DejaVuSans-Bold.ttf"}

@lru_cache
def font_path(name):
    """MCM_FIGURE_FONT_DIR selects a directory with the original Windows TTFs.

    A missing face uses Matplotlib's bundled DejaVu face of the same role.
    This keeps text editable and embedded, with different glyph outlines.
    """
    override = os.environ.get("MCM_FIGURE_FONT_DIR")
    windows = os.environ.get("WINDIR")
    directory = Path(override) if override else (Path(windows)/"Fonts" if windows else None)
    if directory and directory.is_dir():
        filename = FONT_FILES[name].casefold()
        matched = next((p for p in directory.iterdir() if p.is_file() and p.name.casefold()==filename), None)
        if matched:
            return matched
    import matplotlib
    return Path(matplotlib.get_data_path())/"fonts"/"ttf"/FALLBACK_FILES[name]

@lru_cache
def load_face(name):
    path = font_path(name)
    return pymupdf.Font(fontfile=str(path)), ImageFont.truetype(str(path),size=512)

def color_op(color, operation):
    rgb=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    return " ".join(f"{v:.5f}" for v in rgb)+" "+operation

class Drawing:
    def __init__(self, file, width, height):
        self.file = file
        self.doc = pymupdf.open()
        self.page = self.doc.new_page(width=width,height=height)
        self.ops=[f"1 0 0 -1 0 {height} cm"]
        self.faces=set()
        self.rect(0,0,width,height,"#ffffff")

    @contextmanager
    def frame(self,x,y,xs=1,ys=1):
        self.ops.append(f"q {xs:.7f} 0 0 {ys:.7f} {x:.6f} {y:.6f} cm")
        try:
            yield
        finally:
            self.ops.append("Q")

    def rect(self,x,y,w,h,color):
        self.ops.extend([color_op(color,"rg"),f"{x:.4f} {y:.4f} {w:.4f} {h:.4f} re f"])

    def path(self,points,color,width=.7,closed=False,fill=False,dash=None):
        ops=["q", color_op(color,"rg" if fill else "RG"),f"{width} w"]
        if dash:
            ops.append("["+" ".join(map(str,dash))+"] 0 d")
        ops.append(f"{points[0][0]:.4f} {points[0][1]:.4f} m")
        ops.extend(f"{x:.4f} {y:.4f} l" for x,y in points[1:])
        if closed:
            ops.append("h")
        ops.extend(["f" if fill else "S","Q"])
        self.ops.extend(ops)

    def text(self,x,baseline,text,size,face="Sans",color="#1d3038",align="left"):
        font,_ = load_face(face)
        if face not in self.faces:
            self.page.insert_font(fontname="F"+face,fontfile=str(font_path(face)))
            self.faces.add(face)
        width=font.text_length(text,fontsize=size)
        x -= {"left":0,"right":width,"center":width/2}[align]
        encoded="".join(f"{font.has_glyph(ord(ch)):04x}" for ch in text)
        self.ops.extend([color_op(color,"rg"),
                         f"BT /F{face} {size} Tf 1 0 0 -1 {x:.5f} {baseline:.5f} Tm <{encoded}> Tj ET"])

    def fitted(self,box,text,face,color="#000000"):
        _,font=load_face(face)
        mask,offset=font.getmask2(text,mode="L",anchor="ls")
        left,top,right,bottom=mask.getbbox()
        left+=offset[0]
        right+=offset[0]
        top+=offset[1]
        bottom+=offset[1]
        x,y,x2,y2=box
        sx,sy=(x2-x)/(right-left),(y2-y)/(bottom-top)
        with self.frame(x-left*sx,y-top*sy,sx,sy):
            self.text(0,0,text,512,face,color)

    def dot(self,x,y,radius,color):
        from math import cos,sin,pi
        vertices=[(x+radius*cos(i*pi/16),y+radius*sin(i*pi/16)) for i in range(32)]
        self.path(vertices,color,closed=True,fill=True)

    def save(self):
        ref=self.doc.get_new_xref()
        self.doc.update_object(ref,"<<>>")
        self.doc.update_stream(ref,"\n".join(self.ops).encode("ascii"))
        self.page.set_contents(ref)
        self.doc.subset_fonts()
        self.doc.save(str(self.file),garbage=4,deflate=True)
        self.doc.close()
