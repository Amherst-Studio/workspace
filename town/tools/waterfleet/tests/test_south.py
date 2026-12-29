"""Run with WATERFLEET_ATLAS pointing to a scratch packet if not installed."""
import copy
import importlib.util
import json
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("south", ROOT / "jobs" / "south.py")
south = importlib.util.module_from_spec(spec)
spec.loader.exec_module(south)
ATLAS = Path(os.environ.get("WATERFLEET_ATLAS", ROOT / "atlas.json"))


def reach(key, heights, x=0, owner="south", name="Plum Brook", arc=4):
    rows = [[x + i, 0, *([h] * 5)] for i, h in enumerate(heights)]
    return dict(id=key, owner=owner, name=name, arc=arc, survey=rows,
                points=[p[:2] for p in rows])


class SouthTests(unittest.TestCase):
    def test_plum_muddy_junction_excerpt(self):
        # First, middle and last centre heights from the supplied index.
        # Repeat each across the fixture section to isolate junction logic.
        def excerpt(key, name, samples):
            return dict(id=key, owner="south", arc=4, name=name,
                        points=[p[:2] for p in samples],
                        survey=[[x, y, *([h] * 5)] for x, y, h in samples])

        join = [-803.12, 5470.1, -52.63]
        streams = [
            excerpt("L17926.0", "Muddy Brook", [
                join, [-126.65, 6252.6, -44.86], [-573.59, 7204.5, -37.19]]),
            excerpt("L20554.0", "Plum Brook", [
                join, [-322.62, 5147.87, -52.0], [198.78, 5451.12, -50.03]]),
            excerpt("L20556.0", "Plum Brook", [
                join, [-1003.94, 5445.84, -53.32], [-973.63, 5317.18, -53.99]]),
        ]
        rows = south.build(dict(streams=streams))
        self.assertEqual([r["direction"] for r in rows], [-1, -1, 1])
        self.assertGreater(rows[2]["width_m"], rows[1]["width_m"])
        self.assertTrue(all(r["status"] == "review" for r in rows))

    def test_named_continuation_across_boundary(self):
        feeder = reach("up", [10, 9, 8, 7, 6], owner="fort")
        flat = reach("flat", [6] * 5, 4)
        other = reach("tributary", [6, 7, 8, 9, 10], 8, name="", arc=5)
        rows = south.build(dict(streams=[feeder, flat, other]))
        self.assertEqual([r["id"] for r in rows], ["flat", "tributary"])
        self.assertEqual((rows[0]["direction"], rows[0]["status"]), (1, "review"))
        self.assertEqual((rows[1]["direction"], rows[1]["regime"]), (-1, "intermittent"))

    def test_inconsistent_named_grade_and_missing_support(self):
        lines = [reach("a", [8, 7, 6, 5, 4]), reach("b", [4, 5, 6, 7, 8], 4),
                 reach("bad", [1, float("nan"), 4], 40),
                 reach("flat", [1] * 6, 50)]
        rows = south.build(dict(streams=lines))
        json.dumps(rows, allow_nan=False)
        for r in rows:
            self.assertEqual((r["direction"], r["status"]), (0, "review"))

    def test_robust_to_endpoint_spike_and_reversal(self):
        line = reach("x", [-40, 9, 8, 7, 6, 5, 4, 3, 2])
        for direction in (1, -1):
            result, = south.build(dict(streams=[line]))
            self.assertEqual((result["direction"], result["status"]), (direction, "review"))
            line["survey"].reverse()
            line["points"].reverse()

    def test_holes_and_masks(self):
        rings = [[[0, 0], [8, 0], [8, 8], [0, 8], [0, 0]],
                 [[1, 1], [1, 2], [2, 2], [1, 1]]]
        atlas = dict(areas=[dict(owner="south", id=str(m), code=c, minor=m, rings=rings)
                            for c, m in [(2, 111), (6, 421), (6, 412), (1, 421101)]])
        original = copy.deepcopy(atlas)
        rows = south.build(atlas)
        self.assertEqual(atlas, original)
        self.assertEqual([r["treatment"] for r in rows], ["wetland", "open", "river", "open"])
        self.assertTrue(all("holes" in r["notes"] for r in rows))

    def test_structure_requires_alignment(self):
        line = reach("x", [8, 7, 6, 5, 4])
        bridge = dict(id="A08023", kind="Culvert (includes frame culverts)",
                      category="Short Span Bridge", length_raw=1.5, crosses="WATER PLUMB BROOK",
                      carries="HWY BAY RD", xy=[2, 0], roads=[[0, 0, "Bay Road", 3]])
        road = ["Bay Road", 3, [0, 2, 4, -2]]
        row = south._structure(bridge, [road], [line])
        self.assertEqual((row["form"], row["bearing_deg"], row["span_m"]), ("culvert", 45, None))
        bridge["roads"].append([0, 1, "Bay Road", 3])
        for roads in ([], [road, road], [["Bay Road", 3, [0, 1, 4, 1]]]):
            row = south._structure(bridge, roads, [line])
            self.assertIsNone(row["road_index"])
            self.assertIsNone(row["bearing_deg"])

    @unittest.skipUnless(ATLAS.is_file(), "GIS packet unavailable")
    def test_packet(self):
        atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
        expected = {r["id"] for group in ("streams", "areas", "structures", "candidates")
                    for r in atlas[group] if r["owner"] == "south"}
        rows = south.build(atlas)
        json.dumps(rows, allow_nan=False)
        by_id = {r["id"]: r for r in rows}
        self.assertEqual(set(by_id), expected)
        self.assertEqual(len(rows), len(expected))
        for r in rows:
            self.assertTrue(r["notes"] and all(r["evidence"]))
            if "disposition" in r:
                self.assertEqual((r["status"], r["disposition"]), ("review", "inspect"))
            if "form" in r:
                self.assertIsNone(r["span_m"])
                self.assertEqual(r["status"], "review")
        self.assertEqual(len(rows), 67)
        self.assertEqual(by_id["L16197.0"]["direction"], 0)
        for key in ("L16506.0", "L16689.0", "L17926.0", "L20554.0", "L19097.0"):
            self.assertEqual(by_id[key]["direction"], -1, key)
        self.assertEqual(by_id["L20556.0"]["direction"], 1)
        self.assertEqual(by_id["P3064.0"]["status"], "review")
        self.assertEqual(by_id["A08034"]["form"], "unknown")
        self.assertEqual(by_id["A08016"]["form"], "girder")
        for key in ("A08023", "A08024", "A08035"):
            self.assertEqual(by_id[key]["form"], "culvert")
        if south._MAP.is_file():
            self.assertEqual(by_id["A08024"]["road_index"], 591)
            for r in rows:
                if "form" in r:
                    self.assertTrue(0 <= r["bearing_deg"] < 180)
                if "disposition" in r:
                    self.assertIn("reproduced", r["evidence"][-1])
