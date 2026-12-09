"""Typeset supplied strings with a portable embedded font at measured ink bounds."""
from pathlib import Path
import matplotlib
import numpy as np
import pymupdf as pdf


def place_labels(page, labels, colour=(0.105, 0.105, 0.105)):
    typeface = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf' / 'DejaVuSans.ttf'
    font = pdf.Font(fontfile=str(typeface))
    with pdf.open() as words:
        placements = []
        for row in labels:
            value = row['text']
            size = 56
            width = font.text_length(value, fontsize=size) + 35
            word = words.new_page(width=width, height=82)
            # At paper size Poppler can round a hairline glyph stroke up to a full pixel.
            # These roles reproduce the source ink more closely in both-reader testing.
            fill_only = value.startswith('95% CI for') or value.startswith('Predicted ')
            ink_style = ({'color': (0, 0, 0)} if fill_only else
                         {'color': colour, 'fill': colour, 'render_mode': 2,
                          'border_width': .012 if len(value)>25 else .022})
            word.insert_text((10, 62), value, fontsize=size, fontname='ChartFont',
                             fontfile=str(typeface), **ink_style)
            pix = word.get_pixmap(colorspace=pdf.csGRAY, alpha=False)
            mask = np.frombuffer(pix.samples, dtype='uint8').reshape(pix.height, pix.width)
            y, x = np.nonzero(mask < 150)
            # Only the independently typeset vector glyphs enter the final PDF.
            ink = pdf.Rect(x.min()-.3, y.min()-.3, x.max()+1.3, y.max()+1.3)
            target = pdf.Rect(row['box'])
            if row['angle']==45:
                # Glyph ink occupies only part of a rotated bounding rectangle.
                # Adjust its frame using the independently rendered letter shapes.
                actual = np.column_stack((x+.5, y+.5))
                corners = np.array([[ink.x0,ink.y0],[ink.x1,ink.y0],
                                    [ink.x0,ink.y1],[ink.x1,ink.y1]])
                matrix = np.array([[1,-1],[1,1]]) / np.sqrt(2)
                outer, painted = corners @ matrix, actual @ matrix
                ratios = (painted - outer.min(axis=0))/np.ptp(outer,axis=0)
                lo, hi = ratios.min(axis=0), ratios.max(axis=0)
                span = np.array([target.width,target.height]) / (hi-lo)
                origin = np.array([target.x0,target.y0]) - lo*span
                target = pdf.Rect(*origin,*(origin+span))
            placements.append((row, word.number, ink, target))
        for row, number, ink, target in placements:
            page.show_pdf_page(target, words, number, clip=ink,
                               rotate=row['angle'], keep_proportion=False)


def save_at_paper_size(doc, destination, scale=4):
    width, height = doc[0].rect.width, doc[0].rect.height
    with pdf.open() as final:
        page = final.new_page(width=width/scale, height=height/scale)
        page.show_pdf_page(page.rect, doc, 0)
        final.subset_fonts()
        final.save(destination, garbage=4, deflate=True, no_new_id=True)


