"""Optional check for positioned, labelled objects in a single-page vector PDF.
python mark_review.py figure.pdf slots.json
Spec: size_pt [width,height], slots [{name,box,text,probes:[{box,rgb,present}]}].
Coordinates are points from top left. Compare tokens by centre and check visible
colour in small, independently chosen rectangles. See references/paper-plan.md.
"""
from pathlib import Path
import json,sys,math
import pymupdf as pdf

def check(file,spec):
    slots=spec['slots']
    names=[s['name'] for s in slots]
    if not names or any(n is None or not str(n).strip() for n in names) or len(names)!=len(set(names)):
        raise ValueError('Specify unique, nonempty named slots')
    defects=[]
    checked=0
    with pdf.open(file) as doc:
        if len(doc)!=1: raise ValueError('Expected one PDF page')
        p=doc[0]
        if len(spec['size_pt'])!=2 or any(
            isinstance(a,bool) or not isinstance(a,(int,float)) or not math.isfinite(a)
            or a<=0 or abs(a-b)>.2
            for a,b in zip(spec['size_pt'],[p.rect.width,p.rect.height])):
            raise ValueError('Page differs from the declared dimensions')
        def box(v):
            b=pdf.Rect(v)
            if b.is_empty or not p.rect.contains(b):raise ValueError(f'Invalid box {v}')
            return b
        words=p.get_text('words')
        for s in slots:
            b=box(s['box'])
            actual=[w[4] for w in words if pdf.Point((w[0]+w[2])/2,(w[1]+w[3])/2) in b]
            if actual!=s['text']:
                defects.append(dict(name=s['name'],kind='text',expected=s['text'],observed=actual))
            for sw in s.get('probes',[]):
                rgb=bytes.fromhex(sw['rgb'].lstrip('#'))
                if len(rgb)!=3 or type(sw['present']) is not bool:raise ValueError('Expected RGB and boolean')
                pix=p.get_pixmap(clip=box(sw['box']),matrix=pdf.Matrix(3,3),alpha=False,colorspace=pdf.csRGB)
                raw=pix.samples
                count=sum(all(abs(raw[i+j]-rgb[j])<=5 for j in range(3)) for i in range(0,len(raw),3))
                seen=count>=5
                if seen!=sw['present']:
                    defects.append(dict(name=s['name'],kind='colour',rgb=sw['rgb'],expected=sw['present'],observed=seen))
                checked+=1
    return dict(slots=len(names),probes=checked,issues=defects)

if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit(__doc__)
    report=check(sys.argv[1],json.loads(Path(sys.argv[2]).read_text(encoding='utf-8-sig')))
    print(json.dumps(report,ensure_ascii=False,indent=2))
    sys.exit(bool(report['issues']))

