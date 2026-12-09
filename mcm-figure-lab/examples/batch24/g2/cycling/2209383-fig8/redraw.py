from pathlib import Path
from html import escape
import numpy as np
import pymupdf
from matplotlib import font_manager
from matplotlib.path import Path as MplPath
from matplotlib.textpath import TextPath
from scipy.interpolate import CubicSpline

# Coordinates are measured in the 720 by 400 image plane; there is no physical scale.
OUT = Path(__file__).resolve().parent
W, H = 720, 400
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="400" viewBox="0 0 720 400">']

def stroke(d, color, width):
    parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" />')

def smooth(points):
    """Cubic segments through measured center-line landmarks, using arc-length knots."""
    p = np.asarray(points, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    f = CubicSpline(t,p)
    output = [f'M {p[0,0]} {p[0,1]}']
    for i, dt in enumerate(np.diff(t)):
        a = p[i] + f(t[i],1)*dt/3
        b = p[i+1] - f(t[i+1],1)*dt/3
        output.append('C '+' '.join(f'{v:.2f}' for v in (*a,*b,*p[i+1])))
    return ' '.join(output)

def lettering(text, box):
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    family = 'Comic Sans MS' if 'Comic Sans MS' in fonts else 'DejaVu Sans'
    path = TextPath((0,0),text, size=48, prop=font_manager.FontProperties(family=family))
    bounds = path.get_extents()
    x, y, w, h = box
    commands = []
    letters = {MplPath.MOVETO:'M',MplPath.LINETO:'L',MplPath.CURVE3:'Q',MplPath.CURVE4:'C'}
    for vertices, code in path.iter_segments(curves=True, simplify=False):
        if code == MplPath.CLOSEPOLY:
            commands.append('Z'); continue
        values = vertices.reshape(-1,2).copy()
        values[:,0] = x+(values[:,0]-bounds.x0)*w/bounds.width
        values[:,1] = y+(bounds.y1-values[:,1])*h/bounds.height
        commands.append(letters[code]+' '+' '.join(f'{v:.2f}' for v in values.flat))
    parts.append(f'<path aria-label="{escape(text)}" d="{" ".join(commands)}" fill="#ae1da2"/>')

parts.append('<rect width="720" height="400" fill="#fcfdfe"/>')
parts.append('<ellipse cx="514" cy="511" rx="470" ry="489" fill="#f0fcfc"/>')
# The graph-paper texture is represented by two levels of evenly spaced vector rules.
for coord in np.arange(1.5,W+1,10.05):
    stroke(f'M {coord} 0 V 400','#e4e8eb',0.95)
    stroke(f'M {coord+0.85} 0 V 400','#eff1f2',0.6)
for coord in np.arange(6.5,H+1,9.95):
    stroke(f'M 0 {coord} H 720','#e1e7e9',0.95)
    stroke(f'M 0 {coord+0.85} H 720','#eef1f3',0.6)
# The two dark course boundaries and the three orange portions are individual strokes.
outer = smooth([(33.1,400),(33.1,249),(33.5,177),(36,141),(39,120),(44.5,100),(54,80),
                (70,60),(94,40),(130,24),(166,16),(200,12.9),(223,12.9),(269.5,12.9)])
stroke(outer,'#232426',7.2)
stroke('M 269.5 12.9 H 720','#e88533',8.4)
stroke('M 33.1 247.2 V 400','#ef8b3c',7.8)
stroke('M 167.4 400 L 167.4 183.3 Q 167.4 136 222.5 135 H 720','#202a2a',5.5)
stroke('M 167.4 183.3 Q 167.4 135.4 222.5 135','#ec8737',7.8)
# The original uses short, square purple marks for the dashed diagonal.
start=np.array([83.1,59.3])
end=np.array([445.6,403.2])
length=np.linalg.norm(end-start)
unit=(end-start)/length
for offset in np.arange(0,length,10.6):
    a=start+offset*unit
    b=start+min(offset+4.8,length)*unit
    stroke(f'M {a[0]:.2f} {a[1]:.2f} L {b[0]:.2f} {b[1]:.2f}','#373b77',4.3)
route = smooth([(44.1,401),(55.7,350),(72.8,300),(96,250),(128.3,200),
                (143.6,180),(161.1,160),(181.1,140),(204,120),(230.5,100),
                (261.5,80),(299.3,60),(347.5,40),(382,30),(405.5,24),(427.7,20),
                (447.5,16.9),(470.3,14.6),(488,14.5),(515,14.5)])
stroke(route+' H 720','#a515a5',5.6)
lettering('Geometric Apex',(318.5,212.4,286.3,37.3))
parts.append('</svg>')
with pymupdf.open('svg',''.join(parts).encode()) as vector:
    (OUT/'redraw.pdf').write_bytes(vector.convert_to_pdf())
