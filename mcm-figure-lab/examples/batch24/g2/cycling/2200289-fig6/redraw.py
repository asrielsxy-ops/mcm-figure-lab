from pathlib import Path
import numpy as np
import pymupdf
from scipy.interpolate import CubicSpline
from matplotlib import font_manager
from matplotlib.path import Path as MplPath
from matplotlib.textpath import TextPath

# Independent geometric reconstruction in image-plane coordinates.
OUT = Path(__file__).resolve().parent
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="930" height="697.25" viewBox="0 0 930 697.25">',
         '<rect width="930" height="697.25" fill="white"/>']

def line(d, width=2.5, dash=''):
    extra = f' stroke-dasharray="{dash}"' if dash else ''
    parts.append(f'<path d="{d}" fill="none" stroke="black" stroke-width="{width}"{extra}/>')

def filled(d):
    parts.append(f'<path d="{d}" fill="black" fill-rule="evenodd"/>')

def smooth(points):
    p = np.array(points,float)
    t = np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    f = CubicSpline(t,p)
    d = [f'M {p[0,0]} {p[0,1]}']
    for i,dt in enumerate(np.diff(t)):
        a = p[i]+f(t[i],1)*dt/3
        b = p[i+1]-f(t[i+1],1)*dt/3
        d.append('C '+' '.join(f'{v:.2f}' for v in (*a,*b,*p[i+1])))
    return ' '.join(d)

def arrow(tail,tip,length,halfwidth,width=2.5):
    tip, tail = np.array(tip,float),np.array(tail,float)
    u=(tip-tail)/np.linalg.norm(tip-tail)
    normal=np.array([-u[1],u[0]])
    base=tip-u*length
    line(f'M {tail[0]} {tail[1]} L {base[0]} {base[1]}',width)
    triangle=[tip,base+normal*halfwidth,base-normal*halfwidth]
    filled('M '+' L '.join(f'{x:.2f} {y:.2f}' for x,y in triangle)+' Z')

def glyph(text, box, font='cmr10',rot=None):
    prop = font_manager.FontProperties(family=font)
    path = TextPath((0,0),text, size=32,prop=prop)
    bounds=path.get_extents()
    x,y,w,h=box
    codes={MplPath.MOVETO:'M',MplPath.LINETO:'L',MplPath.CURVE3:'Q',MplPath.CURVE4:'C'}
    commands=[]
    for v,code in path.iter_segments(curves=True,simplify=False):
        if code==MplPath.CLOSEPOLY:
            commands.append('Z');continue
        verts=v.reshape(-1,2).copy()
        verts[:,0]=x+(verts[:,0]-bounds.x0)*w/bounds.width
        verts[:,1]=y+(bounds.y1-verts[:,1])*h/bounds.height
        commands.append(codes[code]+' '+' '.join(f'{n:.2f}' for n in verts.flat))
    if rot: parts.append(f'<g transform="rotate({rot} {x} {y})">')
    filled(' '.join(commands))
    if rot: parts.append('</g>')

# Edges of the turn and dashed osculating arc, measured at visible landmarks.
line(smooth([(0,470),(90,425),(180,391),(260,370.5),(350,356),(425,352),
             (475,352),(540,357),(621,370),(700,391),(800,428),(900,480),(930,498.5)]))
line(smooth([(0,614),(90,582),(180,563),(260,555.5),(290,555),(350,558),
             (410,566),(465,579),(540,602),(621,638.5),(700,686),(720,700.5)]))
# Materialize every dash. PDF converters differ in their handling of SVG dash arrays.
arc_landmarks = np.array([(122,698),(150,663.5),(180,635),(220,609),(260,588),(290,577),
                          (320,569.5),(365,564),(394,564),(415,567),(440,572),(465,580),
                          (500,602),(520,621.5),(540,655.5),(548,681),(551,699)])
knots=np.r_[0,np.cumsum(np.linalg.norm(np.diff(arc_landmarks,axis=0),axis=1))]
curve=CubicSpline(knots,arc_landmarks)
points=curve(np.linspace(0,knots[-1],2200))
length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
for start in np.arange(0,length[-1],15):
    run=np.linspace(start,min(start+10,length[-1]),8)
    x=np.interp(run,length,points[:,0])
    y=np.interp(run,length,points[:,1])
    line('M '+' L '.join(f'{a:.2f} {b:.2f}' for a,b in zip(x,y)),2.5)
# Independently constructed silhouette. The wheels, frame joints, rider pose and
# contact points use measured locations. The outline designs and fine detail are
# simplified. No source-page pixels or traced outlines are loaded.
def ellipse(cx,cy,rx,ry,angle=0,fill='black',edge='none',width=1):
    parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" '
                 f'transform="rotate({angle} {cx} {cy})" fill="{fill}" '
                 f'stroke="{edge}" stroke-width="{width}"/>')

def tubes(d,width):
    parts.append(f'<path d="{d}" fill="none" stroke="black" stroke-width="{width}" '
                 'stroke-linecap="round" stroke-linejoin="round"/>')

# Wheels and frame. Hollow rims allow the course edge to remain visible through them.
ellipse(379.4,407,62.8,74.5,-31,'none','black',10.8)
ellipse(663.5,437.3,113.5,88.8,18,'none','black',15.7)
front=(374,408); rear=(652,443); crank=(528,452)
tubes('M 374 408 Q 391 370 411 313 L 418 275',7.4)
tubes('M 415 293 L 571 314 L 527 449 Z',8.8)
tubes('M 571 314 L 651 443 L 526 447',6)
tubes('M 569 315 L 597 248 Q 601 238 615 234',7.8)
filled('M 563 225 Q 572 217 589 219 L 631 217 Q 650 214 664 219 Q 657 227 642 228 L 632 236 Q 624 238 614 235 Q 602 239 593 229 L 571 229 Q 562 230 563 225 Z')
tubes('M 419 269 L 393 264 Q 370 257 365 272 Q 364 288 381 295 L 392 301',6.3)
tubes('M 416 269 Q 407 293 403 305 Q 389 293 388 271 M 390 300 L 395 327',1.8)
tubes('M 574 302 Q 587 300 597 331',2)
ellipse(*front,5.4,5.4)
ellipse(*crank,22,17,8,'none','black',5.1)
ellipse(*rear,9,8)
ellipse(667.7,447.6,20,14,8,'none','black',2.9)
tubes('M 524 469 L 649 480 L 663 455 M 530 438 L 650 428',2.1)
tubes('M 648 431 L 656 440 L 653 450 L 660 458 L 649 477 L 642 470 L 650 454',6.3)
tubes('M 659 439 L 683 450 M 655 444 L 676 460 M 659 437 L 674 430',1.8)
# Two legs at different phases of the pedal cycle.
filled('M 468 191 Q 503 193 516 210 L 490 277 Q 481 297 488 312 L 515 369 Q 522 384 519 403 L 516 435 L 498 443 Q 500 413 494 399 L 464 351 Q 447 330 445 307 Q 444 279 453 243 Z')
filled('M 492 435 Q 504 439 516 431 L 526 445 Q 524 455 514 457 L 477 468 Q 469 468 461 461 Q 452 453 465 449 L 484 445 Z')
filled('M 492 185 Q 527 177 540 194 Q 532 218 523 243 L 501 297 Q 493 309 503 323 L 541 368 L 565 402 Q 573 411 571 419 L 553 434 Q 538 425 527 410 L 486 368 Q 467 348 454 327 Q 449 313 458 295 L 484 244 Z')
filled('M 551 416 Q 558 417 567 405 Q 576 405 580 414 L 576 423 L 564 435 L 548 446 L 535 447 Q 525 442 534 433 Z')
# Chest and hips, forward-reaching arms, face and helmet use independent contours.
filled('M 337 142 Q 354 129 385 125 L 439 121 Q 482 118 504 126 Q 530 138 541 159 Q 549 176 538 200 Q 531 214 519 220 L 488 206 Q 474 204 457 208 L 419 210 Q 398 208 377 198 L 352 182 L 335 170 Z')
filled('M 384 176 Q 407 176 414 188 Q 416 203 405 220 L 381 247 L 369 263 L 351 259 Q 351 249 363 235 L 379 213 Q 389 199 384 176 Z')
filled('M 402 173 Q 426 177 429 192 Q 426 214 412 231 L 393 251 Q 387 257 390 263 L 381 275 L 366 273 Q 358 268 364 257 L 374 239 L 390 216 Q 401 198 402 173 Z')
filled('M 348 246 Q 358 239 366 245 L 375 257 L 369 270 L 361 274 L 355 269 L 351 278 L 345 278 Q 338 275 339 265 Q 339 251 348 246 Z')
filled('M 311 131 Q 326 121 339 134 L 353 144 L 360 168 L 347 183 L 330 181 L 318 189 L 311 184 L 306 173 L 301 174 L 300 165 L 302 151 Z')
filled('M 288 145 Q 287 126 302 111 Q 315 100 334 95 L 339 104 Q 342 116 337 129 L 324 141 L 307 148 L 295 159 Q 288 163 288 153 Z')
# Force and velocity annotations are consciously drawn above the silhouette.
arrow((574.3,89.7),(386.2,89.7),24.5,6.25,2.45)
glyph('v',(472.2,47.2,15.9,15.7))
arrow((512,494.5),(465.4,581.0),23.5,6.15)
glyph('f',(451.9,505.5,12,24))
glyph('n',(462.7,525.8,9.6,11.9),'DejaVu Sans')
arrow((683,546.6),(848,618.5),24.6,6.0)
glyph('f',(762.3,533.4,12.4,24.2))
glyph('τ',(772,553.1,10,12.2),'DejaVu Sans')
arrow((344.2,698.4),(416.8,565.8),20.2,5.1,1.9)
glyph('R',(345.0,644.9,16.4,20.3),rot=-62)
parts.append('</svg>')
with pymupdf.open('svg',''.join(parts).encode()) as vector:
    (OUT/'redraw.pdf').write_bytes(vector.convert_to_pdf())
