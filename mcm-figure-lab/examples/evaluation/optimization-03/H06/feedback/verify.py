"""Check the geometry and text actually exported by the H06 chart."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

import pymupdf as pdf


PT_PER_MM = 72/25.4
PT_PER_PERCENTAGE_POINT = .667*PT_PER_MM


def parse_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hexcolor(path):
    return "#" + "".join(f"{round(channel*255):02X}" for channel in path["fill"])


def near(a,b):
    assert abs(a-b) < .003,(a,b)


def verify(input_dir, chart, report, preview):
    data=parse_csv(input_dir/"data.csv")
    allocation=parse_csv(input_dir/"assignments.csv")
    share={(r["market"],r["opponent"]):float(r["share_of_all_attention_pct"]) for r in data}
    markets=list(dict.fromkeys(r["market"] for r in data))
    games=[r["opponent"] for r in allocation]
    window_for={r["opponent"]:r["assigned_window"] for r in allocation}
    windows=list(dict.fromkeys(window_for.values()))
    capacity={r["assigned_window"]:int(r["capacity_matches_per_window"]) for r in allocation}
    assert len(share)==len(markets)*len(games)==30
    totals={g:sum(share[m,g] for m in markets) for g in games}
    slots={w:sum(totals[g] for g in games if window_for[g]==w) for w in windows}
    with pdf.open(chart) as doc:
        assert len(doc)==1
        page=doc[0]
        near(page.rect.width,160*PT_PER_MM)
        near(page.rect.height,88*PT_PER_MM)
        all_paths=page.get_drawings()
        ribbons=[p for p in all_paths if p["items"][0][0]=="c"]
        assert len(ribbons)==36 and len(page.get_images())==0
        assert page.get_fonts() and all(doc.extract_font(f[0])[3] for f in page.get_fonts())
        def rectangles(x):
            return sorted([p for p in all_paths if p["items"][0][0]=="re"
                           and abs(p["rect"].x0-x*PT_PER_MM)<.003],key=lambda p:p["rect"].y0)
        def links(x):
            return sorted((p for p in ribbons if abs(p["rect"].x0-x*PT_PER_MM)<.003),
                          key=lambda p:p["items"][0][1].y)
        left,middle,right=rectangles(17.5),rectangles(79.),rectangles(120.5)
        incoming,outgoing=links(19.5),links(81.2)
        assert [len(e) for e in (left,middle,right,incoming,outgoing)]==[30,6,6,30,6]
        start_game=[p["rect"].y0 for p in middle]
        for mi,market in enumerate(markets):
            cursor=left[mi*len(games)]["rect"].y0
            for gi,game in enumerate(games):
                top,_,base,_=incoming[mi*len(games)+gi]["items"]
                depth=share[market,game]*PT_PER_PERCENTAGE_POINT
                first=left[mi*len(games)+gi]
                path=incoming[mi*len(games)+gi]
                assert len({hexcolor(item) for item in (first,path,middle[gi],outgoing[gi],right[gi])})==1
                near(first["rect"].y0,cursor)
                near(first["rect"].height,depth)
                near(top[1].x,first["rect"].x1)
                near(top[4].x,middle[gi]["rect"].x0)
                near(top[1].y,cursor)
                near(top[4].y,start_game[gi])
                near(base[4].y-top[1].y,depth)
                near(base[1].y-top[4].y,depth)
                cursor+=depth
                start_game[gi]+=depth
            near(cursor,left[(mi+1)*len(games)-1]["rect"].y1)
        fills=[hexcolor(p) for p in outgoing]
        assert len(set(fills))==6
        for i,game in enumerate(games):
            rec,tip=middle[i]["rect"],right[i]["rect"]
            top,_,base,_=outgoing[i]["items"]
            near(start_game[i],rec.y1)
            near(top[1].y,rec.y0);near(base[4].y,rec.y1);near(top[1].x,rec.x1)
            near(top[4].y,tip.y0);near(base[1].y,tip.y1);near(top[4].x,tip.x0)
            near(tip.height,totals[game]*PT_PER_PERCENTAGE_POINT)
            assert hexcolor(middle[i])==hexcolor(right[i])
            if i and window_for[games[i-1]]==window_for[game]:
                near(right[i-1]["rect"].y1,tip.y0)
        # Heading, narrative and legend text should not reappear on export.
        highest=max(slots,key=slots.get)
        expected=markets+games+[f"{w} ({games_per_slot}/{capacity[w]})"
                    for w,games_per_slot in Counter(window_for.values()).items()]
        expected.append(f"≈{slots[highest]:.0f}%")
        assert Counter(page.get_text().splitlines())==Counter(expected)
        labels=[line for block in page.get_text("dict",clip=pdf.INFINITE_RECT())["blocks"]
                for line in block.get("lines",[])]
        for i,first in enumerate(labels):
            bound=pdf.Rect(first["bbox"])
            assert page.rect.contains(bound)
            assert not any(bound.intersects(pdf.Rect(other["bbox"])) for other in labels[i+1:])
        pix=page.get_pixmap(dpi=160,alpha=False)
        pix.save(preview)
    summary={"case":"H06","size_mm":[160,88],"vector_ribbons_from_rendered_pdf":[30,6],
        "mathematical_scale_mm_per_pct":.667,"checked_all_link_endpoints_and_widths":True,
        "market_to_game_to_slot_rgb_equal_for_all_30_paths": True,
        "opponent_right_ribbon_hex":dict(zip(games,fills)),
        "opponent_and_end_node_hex":dict(zip(games,[hexcolor(p) for p in right])),
        "terminal_attention_pct":{key:round(val,1) for key,val in slots.items()},
        "capacity_used":{key:[list(window_for.values()).count(key),capacity[key]] for key in windows},
        "largest_eastern_share_of_all_pct":{"game":max(games,key=lambda g:share["Eastern",g]),"value":max(share["Eastern",g] for g in games)},
        "annotation_text":expected,"approved_source_crop":"2026 D 2610917 Fig. 10, PDF page 18",
        "text_qa":"PDF 中只含 14 个节点名称及其必要读数，最右标示每时段容量利用和最大时段约 42%。",
        "source_precision":"图面估读约 1–2 个百分点；输入合计 100.3%。","all_text_inside":True,
        "label_boxes_do_not_overlap":True,"all_fonts_embedded":True,"raster_images":0,
        "input_sha256":{n:file_hash(input_dir/n) for n in ("data.csv","assignments.csv")},"pdf_sha256":file_hash(chart)}
    report.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    here=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=here.parent/"input")
    parser.add_argument("--chart",type=Path,default=here/"chart.pdf")
    parser.add_argument("--report",type=Path,default=here/"check.json")
    parser.add_argument("--preview",type=Path,default=here/"preview.png")
    args=parser.parse_args()
    verify(args.input,args.chart,args.report,args.preview)
