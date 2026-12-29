"""Check cross-figure states of discrete objects and the area of the corresponding step curve."""
import argparse,json,sys
from decimal import Decimal as D
from pathlib import Path

def num(x):
    if isinstance(x,bool) or not isinstance(x,(int,float,str,D)):
        raise ValueError("Expected numeric time or weight")
    a=D(str(x))
    if not a.is_finite():
        raise ValueError("Non-finite value")
    return a

def check(record):
    rows=record["spans"]
    if not rows or not record.get("frames"):
        raise ValueError("Need spans and at least one frame")
    spans={}
    for row in rows:
        ident=row["id"]
        if not isinstance(ident,str) or not ident or ident in spans:
            raise ValueError("Empty or duplicate object ID")
        a,b,w=map(num,[row["start"],row["stop"],row.get("weight",1)])
        if b<a or w<0:
            raise ValueError("Invalid duration or weight for "+ident)
        spans[ident]=a,b,w
    last=None
    for frame in record["frames"]:
        t=num(frame["time"])
        if last is not None and t<=last:
            raise ValueError("Frame times must increase")
        last=t
        # Starts at time t have already entered. Stops at time t fire at this decision.
        before={i for i,(a,b,w) in spans.items() if a<=t<=b}
        exits={i for i,(a,b,w) in spans.items() if t==b}
        for k,expected in [("before",before),("exits",exits),("after",before-exits)]:
            val=frame[k]
            if not isinstance(val,list) or len(val)!=len(expected) or set(val)!=expected:
                raise ValueError(f"{t} {k} expected {sorted(expected)}, read {val}")
    total=sum((b-a)*w for a,b,w in spans.values())
    if "steps" in record:
        cursor=min(a for a,b,w in spans.values())
        points=sorted({v for a,b,w in spans.values() for v in (a,b)})
        area=D(0)
        for u,v,n in record["steps"]:
            u,v,n=map(num,[u,v,n])
            if u!=cursor or v<=u or v>points[-1]:
                raise ValueError("Gap, overlap or reversed interval")
            for t in [u]+[p for p in points if u<p<v]:
                expect=sum(w for a,b,w in spans.values() if a<=t<b)
                if n!=expect:
                    raise ValueError(f"Step at {t} expected {expect}, read {n}")
            area+=(v-u)*n
            cursor=v
        if cursor!=points[-1] or area!=total:
            raise ValueError("Incomplete time coverage or area mismatch")
    if "area" in record and num(record["area"])!=total:
        raise ValueError(f"Total weighted duration should be {total}")
    return dict(objects=len(rows),frames=len(record["frames"]),weighted_duration=str(total))

if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("file",type=Path)
    args=arg.parse_args()
    try:
        print(json.dumps(check(json.loads(args.file.read_text(encoding="utf-8-sig"),parse_float=D))))
    except (ValueError,KeyError,TypeError,ArithmeticError) as exc:
        sys.exit("Timeline check failed: "+str(exc))

