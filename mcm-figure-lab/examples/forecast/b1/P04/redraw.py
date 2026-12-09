"""Rebuild the discrete forecast distribution using digitized histogram heights."""
import csv
import json
from pathlib import Path

import pymupdf as pdf
from plot_text import place_labels, save_at_paper_size

ROOT = Path(__file__).resolve().parent
BAR = (164/255,211/255,238/255)
BLACK = (0.04,0.04,0.04)
# Colours of the three reference lines and their duplicate keys in the source legend.
REF = [(4,(1,0,0)), (1,(0,128/255,0)), (8,(1,165/255,0))]


def draw(rows, revised=False):
    with pdf.open() as doc:
        page=doc.new_page(width=1132,height=880)
        left,top,right,base=146.8,64.5,1109.5,781.62
        def x(value):return 228.0+72.89*value
        def y(freq):return base-0.32161994*freq
        for row in rows:
            n=int(row['first_medal_countries']); count=float(row['estimated_frequency'])
            page.draw_rect((x(n-.5),y(count),x(n+.5),base), color=BLACK,fill=BAR,width=2.8)
        for value, colour in REF:
            page.draw_line((x(value),top),(x(value),base),color=colour,width=3.6,dashes='[13 8] 0')
        for value in range(0,13,2):
            page.draw_line((x(value),base),(x(value),base+10),color=BLACK,width=2.3)
        for freq in range(0,2001,250):
            page.draw_line((left-10,y(freq)),(left,y(freq)),color=BLACK,width=2.3)
        page.draw_rect((left,top,right,base),color=BLACK,width=2.2)
        # The original legend is slightly translucent where the upper interval limit crosses it.
        page.draw_rect((739,78,1095,207.9),color=(.8,.8,.8),fill=(1,1,1),fill_opacity=.80,
                       width=2.2,radius=.035)
        for i, (_,colour) in enumerate(REF):
            v=100.0+i*40.6
            page.draw_line((747,v),(807,v),color=colour,width=3.6,dashes='[13 8] 0')
        labels=json.loads((ROOT/'labels.json').read_text(encoding='utf-8'))
        if revised:
            peak=max(rows,key=lambda row:float(row['estimated_frequency']))
            n=int(peak['first_medal_countries'])
            height=y(float(peak['estimated_frequency']))
            labels.append({'text':f'Mode {n}','box':[x(n)-37.5,height-26.0,x(n)+37.5,height-9.2],'angle':0})
        place_labels(page,labels)
        save_at_paper_size(doc,ROOT/('variant.pdf' if revised else 'redraw.pdf'))


if __name__=='__main__':
    with (ROOT/'data.csv').open(encoding='utf-8',newline='') as stream:
        values=list(csv.DictReader(stream))
    draw(values)
    draw(values,revised=True)


