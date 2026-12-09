"""Check filled vector profiles against a panel-specific color plan.

Usage: python check_radar_colors.py figure.pdf palette.json
Use normalized top-left PDF coordinates for each panel's box. The minimum span
is a fraction of panel width and height, used to exclude marker/legend swatches.
This checks vector paint; review a paper-width render for visual legibility.
"""
import argparse
import json
from pathlib import Path

import pymupdf


def rgb_hex(components):
    if components is None:
        return None
    return "#" + "".join(f"{round(255 * component):02X}" for component in components)


def check_page(page, plan):
    paths = page.get_drawings()
    results = []
    for panel in plan["panels"]:
        x0, y0, x1, y1 = panel["box"]
        if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
            raise ValueError("Panel boxes must lie within the normalized page.")
        span = panel["min_span"]
        if not 0 < span <= 1:
            raise ValueError("Specify a minimum relative span for the data profile.")
        box = pymupdf.Rect(x0*page.rect.width, y0*page.rect.height,
                           x1*page.rect.width, y1*page.rect.height)
        profiles = [p for p in paths if box.contains(p["rect"]) and
                    p["rect"].width >= span*box.width and p["rect"].height >= span*box.height]
        checks = {}
        for role, component in (("stroke", "color"), ("fill", "fill")):
            reference = panel[role]
            checks[role] = any(rgb_hex(p.get(component)) == reference["rgb"].upper()
                               and abs(p[role+"_opacity"]-reference["opacity"]) < 0.006
                               for p in profiles)
        results.append({"panel":panel["name"], **checks})
    if not results:
        raise ValueError("The color plan needs at least one panel.")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    with pymupdf.open(args.pdf) as doc:
        result = check_page(doc[plan.get("page", 1)-1], plan)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if all(r["stroke"] and r["fill"] for r in result) else 1)
