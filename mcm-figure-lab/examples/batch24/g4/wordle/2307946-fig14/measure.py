"""Re-measure published ink. Run `python measure.py /path/to/matching.pdf`."""
import argparse
import csv
import io
import json
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image


HERE = Path(__file__).resolve().parent
CASE = '2307946'


def ink_box(gray, search):
    left, top, right, bottom = map(int, search)
    yy, xx = np.where(gray[top:bottom, left:right] < 120)
    return [int(left + xx.min()), int(top + yy.min()), int(left + xx.max() + 1), int(top + yy.max() + 1)]


def measure(pdf_path):
    first = CASE == '2301192'
    page_number, xref, mask = (16, 149, 0) if first else (20, 67, 69)
    with pymupdf.open(pdf_path) as pdf:
        page = pdf[page_number - 1]
        if xref not in {im[0] for im in page.get_images()}:
            raise ValueError('The image IDs do not match this edition.')
        image = Image.open(io.BytesIO(pdf.extract_image(xref)['image'])).convert('RGB')
        if mask:
            opacity = Image.open(io.BytesIO(pdf.extract_image(mask)['image'])).convert('L')
            image = Image.composite(image, Image.new('RGB', image.size, 'white'), opacity)
    rgb = np.asarray(image).astype(np.int16)
    gray = np.asarray(image.convert('L'))
    if first:
        frame = [102, 18, 877, 418]
        xs = np.linspace(frame[0], frame[2], 9)
        ys = np.array([418,361,304,247,190,133,75,18]); ticks = np.arange(10000,80001,10000)
        blue = (rgb[:,:,2] - rgb[:,:,0] > 110) & (rgb[:,:,2] - rgb[:,:,1] > 100)
        searches = [('SSE','axis',90,[0,155,39,280]), ('Number of clusters (n)','axis',0,[240,445,715,486])]
        searches += [(str(k),'tick',0,[max(97,x-12),424,x+12,445]) for k, x in enumerate(xs, 1)]
        searches += [(str(y),'tick',0,[42,cy-13,99,cy+13]) for cy, y in zip(ys,ticks)]
    else:
        frame = [222.5,39.5,2082.5,1117.5]
        xs = np.array([306.5,518.5,729.5,940.5,1152.5,1363.5,1575.5,1786.5,1997.5])
        ys = np.array([1117.5,933.5,748.5,564.5,380.5,195.5]); ticks = np.arange(0,51,10)
        blue = (abs(rgb[:,:,0]-31)<15) & (abs(rgb[:,:,1]-119)<15) & (abs(rgb[:,:,2]-180)<15)
        searches = [('SSE','axis',90,[24,460,110,695]), ('Number of Clusters','axis',0,[860,1220,1450,1310])]
        searches += [(str(k),'tick',0,[x-40,1148,x+40,1210]) for k,x in enumerate(xs,1)]
        searches += [(str(y),'tick',0,[101,cy-36,195,cy+35]) for cy,y in zip(ys,ticks)]
    # Fit each straight segment on its interior, clear of stars and the orange marker.
    # Intersect the fitted centerline with each tick. Use both neighboring segments at bends.
    estimates = [[] for x in xs]
    for k,(x0,x1) in enumerate(zip(xs,xs[1:])):
        xx = np.arange(int(x0+.16*(x1-x0)),int(x1-.16*(x1-x0)))
        yy = [np.median(np.flatnonzero(blue[:,x])) for x in xx]
        line = np.polyfit(xx,yy,1)
        estimates[k].append(np.polyval(line,x0)); estimates[k+1].append(np.polyval(line,x1))
    to_sse = np.polyfit(ys,ticks,1)
    with (HERE/'visible_curve.csv').open('w',encoding='utf-8',newline='') as out:
        writer=csv.writer(out); writer.writerow(['k','x_pixel','y_pixel','estimated_sse'])
        for k,(x,e) in enumerate(zip(xs,estimates),1):
            y=float(np.mean(e)); value=np.polyval(to_sse,y)
            writer.writerow([k,round(x,3),round(y,3),int(round(value,-2)) if first else round(value,1)])
    layout = {'team':CASE,'size':list(image.size),'frame':frame,'x_ticks':xs.tolist(),'y_ticks':ys.tolist(),
              'labels':[{'text':s,'role':r,'angle':angle,'box':ink_box(gray,box)} for s,r,angle,box in searches]}
    (HERE/'layout.json').write_text(json.dumps(layout,indent=2),encoding='utf-8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('paper',type=Path)
    measure(parser.parse_args().paper)
