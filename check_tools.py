"""mcm-figure-lab v0.2.0 离线回归验收。

用法  python -B -X utf8 check_tools.py "mcm-figure-lab"
请使用已装好 NumPy、Matplotlib、PyMuPDF 的 Python，只测试可信的本地 Skill。
脚本只读 Skill 的 scripts 和 references。样例、输出和绘图缓存都在临时目录中。
每个用例单列结果。全部通过时退出码为 0，失败时为 1，调用或环境错误为 2。
"""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import importlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import warnings


TOOLS = ("chart_evidence", "figure_review", "mark_review", "crop_review",
         "decision_precision", "paper_review", "timeline_check", "compare_deadlines")


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8-sig")
    return path


def codes(result):
    return {issue["code"] for issue in result["issues"]}


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(dir=TEMP))

    def cli(self, tool, *args, status=0):
        cmd = [sys.executable, "-B", "-X", "utf8", str(ROOT / "scripts" / (tool + ".py"))]
        proc = subprocess.run(cmd + list(map(str, args)), cwd=self.dir, timeout=60,
                              capture_output=True, encoding="utf-8")
        self.assertEqual(proc.returncode, status,
                         f"{tool} {args}\n{proc.stderr[-2000:]}\n{proc.stdout[-1200:]}")
        return proc.stdout

    def chart(self, *args):
        return json.loads(self.cli("chart_evidence", "--task", "类别比较",
                                   "--structure", "同量分组", "--json", *args))


class ChartEvidence(Case):
    def test_ledger_and_summary(self):
        self.cli("chart_evidence", "--check")
        rows = chart_evidence.load()
        self.assertEqual((len({r["id"] for r in rows}), len({r["team"] for r in rows}),
                          len({r["problem"] for r in rows})), (500, 148, 25))
        self.assertEqual(Counter(r["cohort"] for r in rows), {"已复现": 136, "扩样": 364})
        self.assertEqual(len(chart_evidence.training_rows(rows, exclude_test_teams=True)), 490)

    def test_votes_and_tags(self):
        result = self.chart("--limit", 0, "--trait", "成对", "--trait", "验证")
        self.assertEqual(result["size"], [18, 17, 12])
        self.assertEqual(result["examples"], [])
        self.assertEqual(result["tags"]["matched"], [2, 2, 2])
        profile = result["profile"]
        self.assertEqual(profile["leaders"], [["柱条"]] * 3)
        self.assertEqual(profile["sensitivity"], 12)
        family = next(f for f in profile["families"] if f["family"] == "柱条")
        self.assertEqual(family["coverage"], [15, 14, 10])
        self.assertEqual(family["shares"], [15/18, 14/17, 9.75/12])

    def test_holdouts_and_empty_query(self):
        result = self.chart("--exclude-problem", "2022-b", "--exclude-team", "2330646",
                            "--exclude-id", "2024-C-2416613-fig7", "--exclude-test-teams",
                            "--cohort", "已复现", "--limit", 40)
        self.assertEqual({r["id"] for r in result["examples"]},
                         {"2023-C-2314151-fig9", "2022-A-2209466-fig12", "2023-Z-2330610-fig5.2"})
        self.assertEqual(result["size"], [3, 3, 3])
        empty = json.loads(self.cli("chart_evidence", "--task", "类别比较",
                                   "--structure", "依赖关系", "--json"))
        self.assertEqual(empty["size"], [0, 0, 0])
        self.assertEqual(empty["profile"]["families"], [])
        self.assertEqual(empty["examples"], [])
        self.assertEqual({(c["task"] == "类别比较", c["structure"] == "依赖关系")
                          for c in empty["conditions"]}, {(True, False), (False, True)})

    def test_program_rejects_invalid_filters(self):
        for args in [("--check", "--exclude-test-teams"), ("--task", "类别比较", "--limit", -1),
                     ("--list", "--exclude-id", "invalid"), ("--list", "--exclude-team", "-1"),
                     ("--list", "--exclude-problem", "2023"), ("--task", "unknown")]:
            with self.subTest(args=args):
                self.cli("chart_evidence", *args, status=2)

    def test_corrupt_ledger_on_private_copies(self):
        src = ROOT / "references"
        shutil.copyfile(src / "figures.jsonl", self.dir / "figures.jsonl")
        with (src / "chart-cases.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        for problem, altered in [("duplicate", rows + [rows[0]]), ("missing", rows[1:]),
                                 ("parts", [dict(rows[0], parts="")] + rows[1:]),
                                 ("proof", [dict(rows[0], proof_sha256="x")] + rows[1:])]:
            with self.subTest(problem=problem):
                with (self.dir / "chart-cases.csv").open("w", encoding="utf-8", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=rows[0])
                    writer.writeheader()
                    writer.writerows(altered)
                with self.assertRaises(ValueError):
                    chart_evidence.load(self.dir)


class DecisionPrecision(Case):
    def test_cli_review_for_rounding_and_reversal(self):
        path = self.dir / "读数.csv"
        path.write_text("key,a,b\n甲,15.158,14.7549\n乙,15.0023,14.9982\n丙,15.4,15.1\n",
                        encoding="utf-8-sig")
        before = path.read_bytes()
        out = json.loads(self.cli("decision_precision", path, "--columns", "a", "b",
                                  "--keys", "key", "--threshold", 15, "--places", 2))
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(out["rows"], 3)
        self.assertEqual(out["opposite_sides"], [["甲"], ["乙"]])
        a, b = out["review"]
        self.assertEqual((a["key"], a["display_delta"], a["source_delta_rounded"],
                          a["first_consistent_places"]), (["甲"], "0.41", "0.40", 3))
        self.assertEqual(a["issues"], ["difference"])
        self.assertEqual(b["decisions"], [True, False])
        self.assertTrue({"hidden-margin-1", "hidden-margin-2", "changed-decision-1",
                         "hidden-order"} <= set(b["issues"]))

    def test_equality_half_even_and_precision_limit(self):
        inspect = decision_precision.inspect_pair
        for relation in ("gt", "ge", "lt", "le"):
            self.assertEqual(inspect("−1.235", threshold="-1.235", relation=relation)["decisions"],
                             [relation in ("ge", "le")])
        self.assertEqual(inspect("1.225", "1.235")["display"], ["1.22", "1.24"])
        self.assertIn("rounded-threshold", inspect("0", threshold=".001")["issues"])
        self.assertIsNone(inspect("1e-16", places=15)["first_consistent_places"])
        for kwargs in (dict(relation="="), dict(places=-1), dict(places=16), dict(threshold="NaN")):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                inspect("1", **kwargs)

    def test_reject_bad_keys_columns_and_values(self):
        file = self.dir / "bad.csv"
        for text in ("id,x,y\n", "id,x,x\nA,1,2", "id,x,y\nA,1,2\nA,3,4",
                     "id,x,y\n ,1,2", "id,x,y\nA,NaN,0", "id,x,y\nA,2,", "id,x,y\nA,2,inf"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                file.write_text(text, encoding="utf-8")
                decision_precision.scan(file, ["x", "y"], ["id"], threshold=0, places=2)

    def test_reject_truncated_second_operand(self):
        path = self.dir / "short.csv"
        for row in ("A,1.30,2,0", "A,1.30"):
            path.write_text("key,left,right\n" + row + "\n", encoding="utf-8")
            with self.subTest(row=row), self.assertRaises(ValueError):
                decision_precision.scan(path, ["left", "right"], ["key"], threshold=1, places=2)
        self.cli("decision_precision", path, "--columns", "left", "right", "--keys", "key",
                 "--threshold", 1, status=1)


class TimelineCheck(Case):
    def setUp(self):
        super().setUp()
        self.record = {
            "spans": [dict(id="A", start=0, stop=2, weight="1.5"),
                      dict(id="B", start=1, stop=3), dict(id="C", start=2, stop=2),
                      dict(id="D", start=2, stop=4, weight=".5")],
            "frames": [dict(time=1, before=["B", "A"], exits=[], after=["A", "B"]),
                       dict(time=2, before=list("ABCD"), exits=["A", "C"], after=["B", "D"]),
                       dict(time=4, before=["D"], exits=["D"], after=[])],
            "steps": [[0, 1, 1.5], [1, 2, 2.5], [2, 3, 1.5], [3, 4, .5]], "area": 6
        }

    def test_simultaneous_events_and_weighted_steps(self):
        file = write_json(self.dir / "time.json", self.record)
        result = json.loads(self.cli("timeline_check", file))
        self.assertEqual((result["objects"], result["frames"]), (4, 3))
        self.assertEqual(Decimal(result["weighted_duration"]), 6)

    def test_reject_frame_and_duration_errors(self):
        r = self.record
        span, frame = r["spans"][0], r["frames"][1]
        for patch in (dict(spans=[]), dict(frames=[]), dict(spans=r["spans"] + [span]),
                      dict(spans=[dict(span, stop=-1)]), dict(spans=[dict(span, weight=-1)]),
                      dict(frames=[dict(frame, before=list("ABC"))]),
                      dict(frames=[dict(frame, after=list("BB"))]),
                      dict(frames=[dict(frame, exits=["A"])]), dict(frames=[frame, frame]),
                      dict(frames=[dict(frame, time=True)]), dict(area="NaN"), dict(area="6.01")):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                timeline_check.check(dict(r, **patch))

    def test_reject_steps_even_if_total_area_matches(self):
        for steps in ([[0, 4, 1.5]], [[0, 1, 1.5], [2, 3, 1.5]], [[0, 1, 1.5], [0, 2, 1.5]],
                      [[0, 1, 1.5]], [[0, 1, 1.5], [1, 1, 0]]):
            with self.subTest(steps=steps), self.assertRaises(ValueError):
                timeline_check.check(dict(self.record, steps=steps))
        self.cli("timeline_check", write_json(self.dir / "bad.json",
                 dict(self.record, steps=[[0, 4, 1.5]])), status=1)


class CompareDeadlines(Case):
    def test_right_continuous_area_vs_final_gain(self):
        path = self.dir / "time.csv"
        path.write_text("time,base,alternative\n0,0,0\n1,.2,.5\n3,.6,.7\n4,.95,.80\n",
                        encoding="utf-8-sig")
        info = json.loads(self.cli("compare_deadlines", path))
        self.assertEqual(Decimal(info["cutoff"]), 4)
        self.assertEqual(Decimal(info["mean_time_saved"]), Decimal("0.7"))
        self.assertEqual(Decimal(info["deadline_gain_pp"]), -15)
        self.assertIs(info["opposite_signs"], True)

    def test_cutoff_jump_has_no_earlier_area(self):
        result = compare_deadlines.compare([dict(time=0, base=0, alternative=0),
                                            dict(time="1.25", base=".4", alternative=".45")])
        self.assertEqual(Decimal(result["mean_time_saved"]), 0)
        self.assertEqual(Decimal(result["deadline_gain_pp"]), 5)
        self.assertIs(result["opposite_signs"], False)

    def test_reject_invalid_cdfs_and_time_grid(self):
        row = dict(time=0, base=".3", alternative=".4")
        end = dict(row, time=2)
        for rows in ([], [row], [row, row], [dict(row, time=1), end], [row, end, dict(end, time=1)],
                     [row, dict(end, base=".2")], [row, dict(end, alternative=".3")],
                     [row, dict(end, time="NaN")], [row, dict(end, base=1.1)],
                     [dict(row, base=-.1), end], [row, dict(time=2, base=.5)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                compare_deadlines.compare(rows)
        file = self.dir / "falling.csv"
        file.write_text("time,base,alternative\n0,.3,.4\n1,.2,.4\n", encoding="utf-8")
        self.cli("compare_deadlines", file, status=1)


def vector_page(file, *, shift=0, pages=1):
    """Generate positioned words and six 20 pt squares, without external fonts or images."""
    with pdf.open() as doc:
        for _ in range(pages):
            page = doc.new_page(width=200, height=100)
            page.insert_text((20 + shift, 20), "West", fontsize=10)
            page.insert_text((120, 20), "East", fontsize=10)
            for i, color in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1),
                                       (1, 1, 1), (0, 0, 0), (1, 1, 1))):
                x, y = 20.25 + i % 3 * 20, 40.25 + i // 3 * 20
                page.draw_rect((x, y, x+20, y+20), color=None, fill=color)
        doc.save(file)
    return file


class MarkReview(Case):
    def setUp(self):
        super().setUp()
        self.file = vector_page(self.dir / "slots.pdf")
        self.slot = {"name": "left", "box": [10, 5, 55, 30], "text": ["West"],
                     "probes": [dict(box=[23, 43, 37, 57], rgb="#ff0000", present=True),
                                dict(box=[23, 43, 37, 57], rgb="0000ff", present=False)]}
        self.spec = dict(size_pt=[200, 100], slots=[self.slot,
                         dict(name="vacant", box=[80, 5, 110, 30], text=[])])

    def test_text_and_pixel_probes_cli(self):
        plan = write_json(self.dir / "slots.json", self.spec)
        good = json.loads(self.cli("mark_review", self.file, plan))
        self.assertEqual(good, dict(slots=2, probes=2, issues=[]))
        self.slot["text"] = ["East"]
        self.slot["probes"][0]["present"] = False
        bad = json.loads(self.cli("mark_review", self.file, write_json(plan, self.spec), status=1))
        self.assertEqual({e["kind"]: e["observed"] for e in bad["issues"]},
                         {"text": ["West"], "colour": True})

    def test_reject_empty_slot_name(self):
        for name in ("", "  ", None):
            with self.subTest(name=name), self.assertRaises(ValueError):
                mark_review.check(self.file, dict(self.spec, slots=[dict(self.slot, name=name)]))

    def test_reject_nonfinite_size(self):
        with self.assertRaises(ValueError):
            mark_review.check(self.file, dict(self.spec, size_pt=[float("nan"), 100]))

    def test_reject_duplicate_slots_invalid_page_box_or_probe(self):
        bad_probe = dict(self.slot["probes"][0], present=1)
        for patch in (dict(size_pt=[199, 100]), dict(slots=[]), dict(slots=[self.slot]*2),
                      dict(slots=[dict(self.slot, box=[0, 1, 220, 4])]),
                      dict(slots=[dict(self.slot, probes=[bad_probe])])):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                mark_review.check(self.file, dict(self.spec, **patch))
        with self.assertRaises(ValueError):
            mark_review.check(vector_page(self.dir / "two.pdf", pages=2), self.spec)


class CropReview(Case):
    def setUp(self):
        super().setUp()
        self.file = vector_page(self.dir / "crop.pdf")
        self.rect = [20.25, 40.25, 80.25, 80.25]
        self.rgb = np.array([[[255, 0, 0], [0, 255, 0], [0, 0, 255]],
                             [[255]*3, [0]*3, [255]*3]], dtype=np.uint8)

    def test_rgb_gray_orientation_and_tolerance(self):
        check = crop_review.check
        result = check(self.file, self.rgb, self.rect, scale=3)
        self.assertEqual((result["samples"], result["different"], result["max_delta"]), (6, 0, 0))
        self.assertEqual(check(self.file, self.rgb[::-1], self.rect)["different"], 6)
        gray = np.array([[255, 0, 245]], dtype=np.uint8)
        rect = [20.25, 60.25, 80.25, 80.25]
        bad = check(self.file, gray, rect, tolerance=9)
        self.assertEqual((bad["different"], bad["max_delta"], bad["examples"]), (1, 10, [[0, 2]]))
        self.assertEqual(check(self.file, gray, rect, tolerance=10)["different"], 0)

    def test_reject_bad_matrix_box_or_sampling(self):
        for arr in (self.rgb.astype(float), self.rgb[:, :, :2], self.rgb[:0], self.rgb.ravel()):
            with self.subTest(shape=arr.shape, dtype=arr.dtype), self.assertRaises(ValueError):
                crop_review.check(self.file, arr, self.rect)
        for patch in (dict(scale=0), dict(scale=.01), dict(scale=1000), dict(tolerance=-1),
                      dict(tolerance=256), dict(rect_pt=[0, 0, 250, 70])):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                crop_review.check(self.file, self.rgb, **dict({"rect_pt": self.rect}, **patch))


class FigureReview(Case):
    def axes(self):
        fig = plt.figure(figsize=(4, 2), dpi=100)
        self.addCleanup(plt.close, fig)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_axis_off()
        return fig, ax

    def test_numeric_binding_bar_origins_and_matrix(self):
        fig, ax = self.axes()
        bars = ax.bar([1, 3], [2, 4], bottom=[2, 1], label="Stack")
        horiz = ax.barh([2, 5], [1, 3], label="Other")
        checks = [("bar", bars, [1, 3], [2, 4], "Stack"),
                  ("barh", horiz, [1, 3], [2, 5], "Other")]
        review = figure_review.review
        good = review(fig, checks, bar_bases={"Stack": [2, 1]})
        self.assertEqual((good["values"], good["issues"]), (4, []))
        self.assertIn("bar-base", codes(review(fig, checks)))
        self.assertIn("value", codes(review(fig, checks, bar_bases={"Stack": [1, 2]})))
        with self.assertRaises(ValueError):
            review(fig, checks, bar_bases={"unknown": [1, 1]})
        fig, ax = self.axes()
        image = ax.imshow([[1, 2], [3, 4]], vmin=1, vmax=3)
        bad = review(fig, [("image", image, None, [[1, 2], [4, 3]], "Grid")])
        self.assertEqual(bad["values"], 4)
        self.assertTrue({"color-range", "value"} <= codes(bad))

    def test_detect_wrong_hidden_cropped_and_unbound_data(self):
        fig, ax = self.axes()
        line, = ax.plot([0, 1, 2], [1, 3, 2], label="A")
        dots = ax.scatter([1, 2], [4, 5], visible=False)
        ax.set_xlim(-.5, 1.5)
        checks = [("line", line, [0, 1, 2], [1, 2, 3], "B"),
                  ("scatter", dots, [1], [4, 5], "Points")]
        labels = [("groups", ["a", "b"], ["b", "a"])]
        bad = figure_review.review(fig, checks, labels=labels)
        errors = {e["code"] for e in bad["issues"] if e["severity"] == "error"}
        self.assertTrue({"shape", "value", "labels", "series-name", "hidden"} <= errors)
        self.assertIn("data-crop", codes(bad))
        self.assertNotIn("data-crop", codes(figure_review.review(fig, checks, cropped=["B"])))
        self.assertIn("unbound", codes(figure_review.review(fig, [])))
        with self.assertRaises(ValueError):
            figure_review.review(fig, [("unknown", line, [], [], "X")])

    def test_layout_and_legend(self):
        fig, ax = self.axes()
        ax.set(xlim=(0, 1), ylim=(0, 1))
        line, = ax.plot([0, .5, 1], [.5, .5, .5], label="A")
        dots = ax.scatter([.2], [.2], label="B")
        ax.legend([line], ["Wrong"], loc="center", framealpha=1)
        ax.text(.2, .2, "point", va="center", ha="center")
        ax.text(.2, .5, "trace", va="center", ha="center")
        ax.text(.2, .5, "duplicate", va="center", ha="center")
        ax.text(1.1, .2, "outside")
        checks = [("line", line, [0, .5, 1], [.5, .5, .5], "A"),
                  ("scatter", dots, [.2], [.2], "B")]
        bad = figure_review.review(fig, checks)
        self.assertTrue({"legend", "legend-cover", "text-overlap", "text-crop",
                         "label-on-mark", "label-on-line"} <= codes(bad), bad["issues"])

    def test_mixed_legend_correct_labels(self):
        fig, ax = self.axes()
        ax.set(xlim=(0, 4), ylim=(0, 6))
        line, = ax.plot([1, 3], [2, 2], label="Line")
        dots = ax.scatter([2], [1], label="Samples")
        bars = ax.bar([1], [1], label="Count")
        ax.legend(loc="upper right")
        checks = [("line", line, [1, 3], [2, 2], "Line"),
                  ("scatter", dots, [2], [1], "Samples"),
                  ("bar", bars, [1], [1], "Count")]
        self.assertEqual(figure_review.review(fig, checks)["issues"], [])

    def test_language_option_and_disabled_axes(self):
        fig, ax = self.axes()
        ax.set_xlabel("类别")
        label = ax.text(.1, .7, "类别")
        line, = ax.plot([0, 1], [1, 1])
        checks = [("line", line, [0, 1], [1, 1], "_line")]
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Glyph .* missing from font.*")
            self.assertIn("language", codes(figure_review.review(fig, checks)))
            self.assertNotIn("language", codes(figure_review.review(fig, checks, english=False)))
            label.set_visible(False)
            self.assertNotIn("language", codes(figure_review.review(fig, checks)))

    def test_printed_spacing_at_boundary_and_scaled_width(self):
        fig, ax = self.axes()
        ax.set(xlim=(0, 144), ylim=(0, 72))
        line, = ax.plot([10, 15], [10, 10], "o", markersize=8, markeredgewidth=0)
        dots = ax.scatter([14], [10], s=64, linewidths=0)
        checks = [("line", line, [10, 15], [10, 10], "L"),
                  ("scatter", dots, [14], [10], "P")]
        # At 144 pt the first two centres are 5 pt apart. Each printed radius is 2 pt.
        pairs = [("equal", line, 0, line, 1, 1), ("close", line, 0, dots, 0, 1)]
        report = figure_review.review(fig, checks, separations=pairs, print_width_pt=144)
        self.assertAlmostEqual(report["separations"][0]["center_pt"], 5)
        self.assertAlmostEqual(report["separations"][0]["clearance_pt"], 1)
        self.assertAlmostEqual(report["separations"][1]["clearance_pt"], 0)
        self.assertEqual([(e["code"], e["name"]) for e in report["issues"]],
                         [("mark-spacing", "close")])
        full = figure_review.review(fig, checks, separations=pairs, print_width_pt=288)
        self.assertAlmostEqual(full["separations"][0]["clearance_pt"], 2)
        for width, index, gap in [(0, 0, 0), (144, 2, 0), (144, 0, -1)]:
            with self.subTest(width=width, index=index, gap=gap), self.assertRaises(ValueError):
                figure_review.review(fig, checks, print_width_pt=width,
                                     separations=[("bad", dots, index, line, 1, gap)])

    def test_export_verify_and_detect_stale_files(self):
        src = self.dir / "input.csv"
        src.write_text("x,y\n1,2\n2,4\n3,3\n", encoding="utf-8")
        with src.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        fig, ax = self.axes()
        ax.set(xlim=(0, 4), ylim=(0, 6))
        ax.text(.25, 5, "Gain")
        line, = ax.plot([1, 2, 3], [2, 4, 3], "o-", label="Gain")
        checks = [("line", line, [int(r["x"]) for r in rows], [int(r["y"]) for r in rows], "Gain")]
        stem = self.dir / "out" / "F01"
        with self.assertRaises(FileNotFoundError):
            figure_review.export(fig, checks, stem, sources=[self.dir / "missing.csv"])
        result = figure_review.export(fig, checks, stem, dpi=100, sources=[src])
        report = stem.with_suffix(".review.json")
        graphic, preview = stem.with_suffix(".pdf"), stem.with_suffix(".png")
        self.assertEqual(json.loads(report.read_text(encoding="utf-8")), result)
        self.assertEqual((result["unresolved"], result["values"]), (0, 3))
        with pdf.open(graphic) as doc:
            self.assertEqual(len(doc), 1)
            self.assertIn("Gain", doc[0].get_text())
        pix = pdf.Pixmap(str(preview))
        self.assertEqual((pix.width, pix.height), (400, 200))
        self.assertEqual(figure_review.verify(report), [])
        self.cli("figure_review", report.parent)
        with self.assertRaises(FileExistsError):
            figure_review.export(fig, checks, stem)
        src.write_text("changed", encoding="utf-8")
        preview.unlink()
        self.assertEqual({(e["code"], Path(e["name"]).name) for e in figure_review.verify(report)},
                         {("stale", "input.csv"), ("stale", "F01.png")})
        self.cli("figure_review", report, status=1)
        self.cli("figure_review", self.dir, status=2)


class PaperReview(Case):
    def setUp(self):
        super().setUp()
        self.path = self.dir / "plan.json"
        self.plan = dict(
            width_pt=200, height_pt=250, captions="titles.json", palette={"base": "#FF0000"},
            questions={"q1": "Locate", "q2": "Interpret"},
            align={"axis": dict(labels=["West", "East"], axis="x", tolerance=.01)},
            items=[dict(id="F1", answers=["q1"], expect=["West"], roles={"red": "base"},
                        align=["axis"], swatches=["base"], caption_contains=["Start"]),
                   dict(id="F2", after=["F1"], align=["axis"], roles={"red": "base"}),
                   dict(id="P", kind="text", answers=["q2"], location="Section 2")])
        write_json(self.path, self.plan)

    def files(self, shift=0):
        write_json(self.dir / "titles.json", dict(F1="Start here", F2="End here"))
        vector_page(self.dir / "F1.pdf")
        vector_page(self.dir / "F2.pdf", shift=shift)

    def test_plan_only_before_files_and_structural_errors(self):
        state = json.loads(self.cli("paper_review", self.path, "--plan-only"))
        self.assertEqual(state["coverage"], {"q1": ["F1"], "q2": ["P"]})
        self.assertEqual((state["mode"], state["issues"], state["height_pt"]), ("plan", [], None))
        items = self.plan["items"]
        items[0].update(after=["F2"], answers=["wrong"])
        items[1].update(roles={"red": "alternative"})
        items[2].update(location="")
        items.append(items[1])
        bad = paper_review.check(write_json(self.path, self.plan), plan_only=True)
        self.assertTrue({"order", "question-id", "meaning", "locate", "duplicate", "coverage"}
                        <= codes(bad))

    def test_measure_then_render_proof(self):
        self.files()
        before = set(self.dir.iterdir())
        measured = json.loads(self.cli("paper_review", self.path, "--measure"))
        self.assertEqual(set(self.dir.iterdir()), before)
        self.assertEqual(measured["height_pt"], 200)
        self.assertEqual(measured["max_relative_displacement"], {"axis": 0})
        layout, = measured["layout"]
        self.assertEqual((layout["items"], layout["used_pt"], layout["free_pt"]),
                         (["F1", "F2"], 248, 2))
        out = self.dir / "proof.pdf"
        result = json.loads(self.cli("paper_review", self.path, "--proof", out))
        self.assertEqual(result["proof_pages"], [["F1", "F2"]])
        with pdf.open(out) as doc:
            self.assertEqual(len(doc), 1)
            self.assertEqual((doc[0].rect.width, doc[0].rect.height), (344, 394))
            words = [w[4] for w in doc[0].get_text("words")]
            self.assertEqual(words.count("West"), 2)
            self.assertLess(words.index("Start"), words.index("End"))
        with self.assertRaises(FileExistsError):
            paper_review.proof(self.path, out)
        self.plan["height_pt"] = 247
        pages = paper_review.proof(write_json(self.path, self.plan))
        self.assertEqual([p["items"] for p in pages], [["F1"], ["F2"]])
        self.plan["height_pt"] = 116
        with self.assertRaises(ValueError):
            paper_review.proof(write_json(self.path, self.plan))

    def test_detect_drift_missing_text_colour_and_wrong_report(self):
        self.files(shift=10)
        write_json(self.dir / "titles.json", {"orphan": "Unknown"})
        write_json(self.dir / "wrong.review.json",
                   dict(issues=[], files=[dict(path="F2.pdf", role="output", sha256="0"*64)]))
        self.plan["items"][0].update(review="wrong.review.json", expect=["North"])
        self.plan["palette"]["base"] = "#123456"
        self.plan["items"].append(dict(id="missing"))
        out = self.dir / "must-not-exist.pdf"
        bad = json.loads(self.cli("paper_review", write_json(self.path, self.plan), "--proof", out,
                                  status=1))
        self.assertFalse(out.exists())
        self.assertAlmostEqual(bad["max_relative_displacement"]["axis"], .05)
        self.assertTrue({"alignment", "binding", "stale", "missing", "color", "word", "caption",
                         "caption-detail", "orphan"} <= codes(bad), bad["issues"])

    def test_reject_invalid_page_dimensions(self):
        self.files()
        for field, value in (("width_pt", -1), ("height_pt", 0), ("width_pt", "NaN"),
                             ("height_pt", "Infinity"), ("width_pt", True)):
            path = write_json(self.path, dict(self.plan, **{field: value}))
            for action in (paper_review.check, paper_review.proof):
                with self.subTest(field=field, value=value, action=action.__name__):
                    with self.assertRaises(ValueError):
                        action(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", type=Path, help="mcm-figure-lab 根目录")
    args = parser.parse_args()
    global ROOT, TEMP, np, plt, pdf
    ROOT = args.skill.resolve()
    scripts = ROOT / "scripts"
    inputs = [scripts / (name + ".py") for name in TOOLS]
    inputs += [ROOT / "references" / name for name in
               ("chart-cases.csv", "figures.jsonl", "chart-counts.md")]
    for path in inputs:
        if not path.is_file():
            parser.error(f"缺少待测文件 {path}")
    sys.dont_write_bytecode = True
    start = Path.cwd()
    with tempfile.TemporaryDirectory(prefix="mcm-tools-") as temp:
        TEMP = Path(temp).resolve()
        os.environ.update(MPLBACKEND="Agg", MPLCONFIGDIR=str(TEMP / "mpl"),
                          PYTHONIOENCODING="utf-8", TEMP=str(TEMP), TMP=str(TEMP), TMPDIR=str(TEMP))
        try:
            os.chdir(TEMP)
            import numpy as np
            import matplotlib
            import matplotlib.pyplot as plt
            import pymupdf as pdf
            sys.path.insert(0, str(scripts))
            for name in TOOLS:
                module = importlib.import_module(name)
                if Path(module.__file__).resolve() != (scripts / (name + ".py")).resolve():
                    parser.error(f"模块路径不符 {module.__file__}")
                globals()[name] = module
            print(f"Skill  {ROOT}\nPython {sys.version.split()[0]}   NumPy {np.__version__}   "
                  f"Matplotlib {matplotlib.__version__}   PyMuPDF {pdf.VersionBind}", flush=True)
            suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
            result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
            return int(not result.wasSuccessful())
        except ImportError as exc:
            parser.error(f"无法导入依赖或脚本 {exc}")
        finally:
            os.chdir(start)


if __name__ == "__main__":
    sys.exit(main())
