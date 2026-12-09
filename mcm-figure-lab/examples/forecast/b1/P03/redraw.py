"""Rebuild both panels from the 2028 Monte Carlo interval table and bar centres."""
import csv
import json
from pathlib import Path

import pymupdf as pdf
from plot_text import place_labels, save_at_paper_size

ROOT = Path(__file__).resolve().parent
INK = (0.09, 0.09, 0.09)
FRAME = (0.22, 0.22, 0.22)
BLUE = (125/255, 167/255, 202/255)
ORANGE = (1, 174/255, 76/255)


def draw(rows, revised=False):
    with pdf.open() as doc:
        page = doc.new_page(width=1372, height=692)
        base, top = 625.8, 50.2
        panels = [('total', 87.8, 133.4, 685.3, 3.8565, BLUE, range(0,141,20)),
                  ('gold', 755.5, 800.3, 1352.7, 10.3421, ORANGE, range(0,51,10))]
        marks = []
        for key, left, first, right, yscale, paint, ticks in panels:
            for i, row in enumerate(rows):
                x = first+63.14*i
                low, high = (float(row[f'{key}_{tail}']) for tail in ('p025','p975'))
                centre = float(row[f'{key}_visual_center'])
                y_top, y_low = base-high*yscale, base-low*yscale
                page.draw_rect((x-18.9, base-centre*yscale, x+18.9, base), color=None, fill=paint)
                page.draw_line((x, y_top), (x, y_low), color=INK, width=2.45)
                for y in (y_top, y_low):
                    page.draw_line((x-7.9, y), (x+7.9, y), color=INK, width=2.15)
                    if row['noc']=='USA':
                        marks.append((x, y))
                page.draw_line((x,base), (x,base+6.1), color=FRAME, width=1.7)
            for tick in ticks:
                y = base-yscale*tick
                page.draw_line((left-6.1,y),(left,y),color=FRAME,width=1.7)
            page.draw_rect((left, top, right, base), color=FRAME, width=1.7)
        if revised:
            for x,y in marks:
                page.draw_circle((x,y),5.0,color=INK,width=1.5)
        place_labels(page,json.loads((ROOT/'labels.json').read_text(encoding='utf-8')))
        save_at_paper_size(doc, ROOT/('variant.pdf' if revised else 'redraw.pdf'))


if __name__=='__main__':
    with (ROOT/'data.csv').open(encoding='utf-8',newline='') as stream:
        values=list(csv.DictReader(stream))
    draw(values)
    draw(values, revised=True)
