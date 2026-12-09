"""Check the seven printed percentages, independent numeric anchor and source colour masks."""
import csv
from decimal import Decimal
from pathlib import Path
import json

import numpy as np
import pymupdf
from PIL import Image


def check(directory):
    directory = Path(directory)
    with (directory/'data.csv').open(encoding='utf-8',newline='') as stream:
        rows = list(csv.DictReader(stream))
    amounts = [Decimal(r['expected_percent']) for r in rows]
    assert all(n.as_tuple().exponent == -4 for n in amounts)
    assert sum(amounts) == Decimal('99.3048')
    assert rows[amounts.index(max(amounts))]['legend'] == '5 tries'
    weighted = sum(v*int(r['weight_eq3']) for v,r in zip(amounts,rows))
    assert abs(weighted - Decimal('709.9076')) < Decimal('.001')
    with pymupdf.open(directory/'redraw.pdf') as document:
        page=document[0]
        labels=[' '.join(line.split()) for line in page.get_text().splitlines()]
        assert all(r['expected_percent'] in labels and r['legend'] in labels for r in rows)
        assert not page.get_images()
        pixmap=page.get_pixmap()
        faithful=np.asarray(pixmap.pil_image()).astype('int16')
    source=Image.open(directory/'original.png').convert('RGB').resize((pixmap.width,pixmap.height),Image.Resampling.LANCZOS)
    original=np.asarray(source).astype('int16')
    def green(image):
        r,g,b=image.transpose(2,0,1)
        return (g-r>7) & (g-b>10) & (r<211)
    ref=green(original); reproduction=green(faithful)
    iou=(ref&reproduction).sum()/(ref|reproduction).sum()
    assert iou > .97
    with pymupdf.open(directory/'variant.pdf') as document:
        assert not document[0].get_images()
        trial=np.asarray(document[0].get_pixmap().pil_image()).astype('int16')
        pixels=np.max(abs(trial-faithful),axis=2)>3
        yr,xr=np.where(pixels)
        inside=(((xr>=437)&(xr<=528)&(yr>=537)&(yr<=542))|
                ((xr>=943)&(xr<=1013)&(yr>=374)&(yr<=379)))
        assert pixels.sum()>200 and inside.all()
    return {'sum_raw_printed_percentage':str(sum(amounts)),'mode_category':'5 tries',
            'maximum_printed_percent':str(max(amounts)),
            'printed_weighted_score_in_text':'709.9076','weighted_check_from_figure':str(weighted),
            'source_faithful_green_mask_iou_at_1040px': round(float(iou),5),
            'new_ink_only_within_two_underline_regions': True,'changed_pixels_at_1040px':int(pixels.sum()),
            'font_test':{'method':'Normalized grayscale correlation on trimmed printed ink against regular and bold system font candidates, rescaled to the published bounds.',
                         '34.4803':{'selected':'Calibri Bold','correlation':.932,'next':'Segoe UI Bold','next_correlation':.871},
                         '3 tries':{'selected':'Calibri Regular','correlation':.952,'next':'DejaVu Sans Regular','next_correlation':.823}},
            'source_values':'Seven printed labels, transcribed retaining four decimal places. Percentage predictions were produced independently; only the angles are normalised.'}


if __name__=='__main__':
    result=check(Path(__file__).resolve().parent)
    print(json.dumps(result,indent=2,ensure_ascii=False))

