"""Read-only checks for threshold and difference labels in a plotted CSV.
Inputs must already have the intended units and row alignment. Decimal, round-half-even.
See references/source-precision.md for interpretation, limitations and examples.
"""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
import json
from pathlib import Path


def number(x):
    n=Decimal(str(x).strip().replace("−","-"))
    if not n.is_finite():
        raise ValueError("Finite decimal input required")
    return n


def inspect_pair(left, right=None, *, threshold=0, places=2, relation="gt"):
    """Compare operands versus the printed difference and the original decision."""
    values=[number(left)] if right is None else [number(left),number(right)]
    cut=number(threshold)
    if relation not in {"gt","ge","lt","le"} or not 0<=places<=15:
        raise ValueError("Use gt/ge/lt/le and 0..15 decimal places")

    def side(x,y):
        return {"gt":x>y, "ge":x>=y, "lt":x<y, "le":x<=y}[relation]

    def test(p):
        def fmt(v):return v.quantize(Decimal(1).scaleb(-p),rounding=ROUND_HALF_EVEN)
        shown=list(map(fmt,values));limit=fmt(cut);flags=[]
        original=[side(v,cut) for v in values]
        if cut!=limit:flags.append("rounded-threshold")
        for i,(v,s) in enumerate(zip(values,shown)):
            if s==limit and v!=cut:flags.append(f"hidden-margin-{i+1}")
            if side(s,limit)!=original[i]:flags.append(f"changed-decision-{i+1}")
        out=dict(display=list(map(str,shown)),decisions=original,issues=flags)
        if len(values)==2:
            a,b=values;v,w=shown
            if v-w!=fmt(a-b):flags.append("difference")
            if a!=b and v==w:flags.append("hidden-order")
            out.update(display_delta=str(v-w),source_delta_rounded=str(fmt(a-b)),
                       opposite_sides=original[0]!=original[1])
        return out
    with localcontext() as ctx:
        ctx.prec=max(34,32+max(abs(v.adjusted()) for v in values+[cut])*2)
        result=test(places)
        if result["issues"]:
            result["first_consistent_places"]=next((p for p in range(places+1,16)
                                                    if not test(p)["issues"]),None)
        return result


def scan(file,columns,keys,*,threshold,places,relation="gt"):
    if len(columns) not in (1,2) or len(set(columns))!=len(columns):
        raise ValueError("Choose one value column or two different aligned columns")
    result={"rows":0,"columns":list(columns),"threshold":str(threshold),"relation":relation,
            "places":places,"review":[],"opposite_sides":[]}
    seen=set()
    with Path(file).open(encoding="utf-8-sig",newline="") as stream:
        reader=csv.DictReader(stream)
        names=reader.fieldnames or []
        if len(set(names))!=len(names) or not set([*keys,*columns])<=set(names):
            raise ValueError("Unknown or duplicate column name")
        for i,r in enumerate(reader,2):
            # A truncated comparison must not be reinterpreted as a single value.
            if None in r or any(r[k] is None or not r[k].strip() for k in columns):
                raise ValueError(f"Missing comparison value or unexpected CSV field at record {i}")
            key=tuple(r[k] for k in keys) if keys else (str(i),)
            if key in seen or any(not item or not item.strip() for item in key):
                raise ValueError(f"Duplicate or missing row key at record {i}")
            seen.add(key)
            try:
                entry=inspect_pair(*(r[k] for k in columns),threshold=threshold,places=places,relation=relation)
            except (ValueError,ArithmeticError) as exc:
                raise ValueError(f"Invalid numeric input for {key}") from exc
            result["rows"]+=1
            if entry.get("opposite_sides"):result["opposite_sides"].append(key)
            if entry["issues"]:result["review"].append(dict(key=key,**entry))
    if not seen:raise ValueError("Empty comparison table")
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file",type=Path)
    parser.add_argument("--columns",nargs="+",required=True)
    parser.add_argument("--keys",nargs="+",default=[])
    parser.add_argument("--threshold",required=True)
    parser.add_argument("--places",type=int,default=2)
    parser.add_argument("--relation",choices=("gt","ge","lt","le"),default="gt")
    print(json.dumps(scan(**vars(parser.parse_args())),ensure_ascii=False,indent=2))
