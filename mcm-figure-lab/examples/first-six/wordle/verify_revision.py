"""Check the month outlines and registered phase masks in the two revision PDFs."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf
from PIL import Image

HERE = Path(__file__).resolve().parent


def render(team,w,h):
    with pymupdf.open(HERE/team/'redraw.pdf') as document:
        page=document[0]
        assert len(document)==1 and not page.get_images()
        fonts=sorted({row[3].split('+')[-1] for row in page.get_fonts()})
        assert fonts and all(font.startswith('DejaVuSans') for font in fonts)
        for b in page.get_text('dict')['blocks']:
            for line in b.get('lines',[]):
                for span in line['spans']:
                    assert page.rect.contains(pymupdf.Rect(span['bbox'])),span
        pix=page.get_pixmap(matrix=pymupdf.Matrix(w/page.rect.width,h/page.rect.height))
        image=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
    return np.array(image.resize((w,h)),dtype=int)


def calendar_test():
    w,h=1631,1037
    redraw=render('2318036',w,h)
    first=pd.Timestamp('2022-01-07')
    last=pd.Timestamp('2022-12-31')
    splits={m:0 for m in range(2,13)}
    halves={0:pd.Timestamp('2022-01-03'),1:pd.Timestamp('2022-06-27')}
    for date in pd.date_range(first,last):
        for n,vertical in [(date+pd.Timedelta(days=7),True),(date+pd.Timedelta(days=1),False)]:
            if n>last or n.month==date.month or (not vertical and date.weekday()==6):
                continue
            for d,later in [(date,False),(n,True)]:
                half=int(d.month>=7)
                col=(d-halves[half]).days//7
                if vertical:
                    x,y=col+int(not later),6.5-d.weekday()
                else:
                    x,y=col+.5,6-d.weekday()+int(later)
                base=.192 if half else .542
                ux=round(w*(.080+.888*x/27))
                uy=round(h*(1-base-.285*(y+.04)/(7.94+.04)))
                near=redraw[uy-2:uy+3,ux-2:ux+3]
                assert np.linalg.norm(near-np.array([39,49,47]),axis=2).min()<5,(d,ux,uy)
            splits[n.month]+=1
    return {'months':12,'month_changes':len(splits),'neighbor_edge_checks':sum(splits.values()),
            'half_year_split_neighbor_edges':splits[7],
            'note':'Both sides of each adjoining pair verified on the exported vector page, including separated June and July halves.'}


def phase_test():
    a=render('2309397',1149,618)
    b=np.asarray(Image.open(HERE/'2309397'/'original.png').convert('RGB'),dtype=int)
    completed={}
    for label,rgb,x in [('growth',[255,228,225],85),('rapid_decline',[255,248,220],210),
                        ('gradual_decline',[229,230,250],712)]:
        assert a[554,x].tolist()==b[554,x].tolist()==rgb
        # Within the chart bounding box, identify interior pixels close to the
        # measured modal RGB. The threshold excludes borders and antialiased ink.
        fresh=np.linalg.norm(a[17:574,55:1140]-rgb,axis=2)<9
        source=np.linalg.norm(b[17:574,55:1140]-rgb,axis=2)<9
        score=float((fresh&source).sum()/(fresh|source).sum())
        completed[label]={'rgb':rgb,'mask_intersection_over_union_at_rgb_distance_9':round(score,5)}
    return completed


if __name__=='__main__':
    for team,checks in [('2318036',calendar_test()),('2309397',phase_test())]:
        (HERE/team/'revision-check.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf-8')
        print(team,checks)
