"""Run with unittest discovery. EASTMAN_ATLAS may point at a scratch atlas."""

import copy
import importlib.util
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("eastman", ROOT / "jobs" / "eastman.py")
eastman = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(eastman)
ATLAS = Path(os.environ.get("EASTMAN_ATLAS", ROOT / "atlas.json"))


def reach(heights, *, name="Eastman Brook", arc=4):
    points = [[i * 10, 0] for i in range(len(heights))]
    return dict(id="test", owner="eastman", points=points, arc=arc, name=name,
                survey=[p + [z + 1, z + .2, z, z + .2, z + 1]
                        for p, z in zip(points, heights)])


class EastmanTests(unittest.TestCase):
    def test_orientation_and_deck_spike(self):
        stream = reach([20 - i if i != 8 else 65 for i in range(18)])
        for sign in (1, -1):
            row, = eastman.build({"streams": [stream]})
            self.assertEqual((row["direction"], row["status"]), (sign, "ready"))
            self.assertEqual(row["width_m"], 3.6)
            stream["points"].reverse()
            stream["survey"].reverse()

    def test_flat_missing_or_invalid_survey(self):
        for heights in ([1, 1, 1], [], [3, float("nan"), 1], [0, 2, 1, 0, -1, 2]):
            row, = eastman.build({"streams": [reach(heights)]})
            self.assertEqual((row["direction"], row["status"]), (0, "review"))
            json.dumps(row, allow_nan=False)

    def test_weak_grade_uses_other_owner_without_emitting_it(self):
        # A single low endpoint must not set flow by itself.
        stream = reach([-50.89] + [-49.4] * 11, name="", arc=5)
        alone, = eastman.build({"streams": [stream]})
        self.assertEqual(alone["direction"], 0)
        mill = dict(reach([-51, -52, -53], name="Mill River"), id="M", owner="mill",
                    points=[[0, 0], [0, 10], [0, 20]])
        row, = eastman.build({"streams": [mill, stream]})
        self.assertEqual((row["direction"], row["regime"], row["status"]),
                         (-1, "intermittent", "review"))
        self.assertIn("protected Mill River", row["notes"])

    def test_holes_masks_and_unknown_codes(self):
        rings = [[[0, 0], [20, 0], [20, 20], [0, 20], [0, 0]],
                 [[2, 2], [2, 3], [3, 3], [3, 2], [2, 2]]]
        areas = [dict(owner="eastman", id=str(i), code=c, minor=m, rings=rings)
                 for i, (c, m) in enumerate([(6, 421), (2, 0), (6, 412), (99, 0)])]
        before = copy.deepcopy(areas)
        rows = eastman.build({"areas": areas})
        self.assertEqual([r["treatment"] for r in rows], ["open", "wetland", "river", "protected"])
        self.assertEqual(rows[-1]["status"], "protect")
        self.assertEqual(before, areas)

    def test_alignment_requires_matching_geometry(self):
        site = dict(owner="eastman", id="B", kind="Culvert (includes frame culverts)",
                    category="Bridge (NBI)", length_raw=7.6, xy=[10, 0], crosses="WATER",
                    roads=[[0, 0, "", 3]])
        atlas = {"structures": [site], "streams": [reach([3, 2, 1])]}
        for coords, expected in (([10, 5, 10, -5], 0), ([0, 1, 20, 1], None),
                                 ([50, 10, 50, -10], None), ([10, 0, 10, 0], None)):
            data = json.dumps({"roads": [["", 3, coords]]})
            with patch.object(Path, "read_text", return_value=data):
                _, row = eastman.build(atlas)
            self.assertEqual(row["bearing_deg"], expected)
            self.assertEqual(row["road_index"], 0 if expected == 0 else None)
            self.assertEqual(row["form"], "culvert")
            self.assertIsNone(row["span_m"])
            self.assertEqual(row["status"], "review")

    def test_missing_map_and_unconfirmed_trail(self):
        candidate = dict(id="X056", owner="eastman", line="L15755.0", road=752,
                         roadName="", roadClass=0, xy=[-1669.62, -1988.05],
                         nearest=[284.04, "A08028"])
        with patch.object(Path, "read_text", side_effect=FileNotFoundError):
            row, = eastman.build({"candidates": [candidate]})
        self.assertEqual((row["disposition"], row["status"]), ("inspect", "review"))
        self.assertIn("752", row["notes"])

    @unittest.skipUnless(ATLAS.is_file(), "atlas unavailable")
    def test_atlas_snapshot(self):
        atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
        before = copy.deepcopy(atlas)
        rows = eastman.build(atlas)
        self.assertEqual(atlas, before)
        self.assertEqual(rows, eastman.build(atlas))
        json.dumps(rows, allow_nan=False)
        expected = [r["id"] for layer in ("streams", "areas", "structures", "candidates")
                    for r in atlas[layer] if r["owner"] == "eastman"]
        self.assertCountEqual([r["id"] for r in rows], expected)
        records = {r["id"]: r for r in rows}
        self.assertEqual(len(records), 28)
        for row in rows:
            self.assertTrue(row["notes"] and row["evidence"])
            if "direction" in row:
                reverse = row["id"] in ("L9234.0", "L14400.1", "L15678.0")
                self.assertEqual(row["direction"], -1 if reverse else 1, row["id"])
                self.assertGreater(row["width_m"], 0)
            if "disposition" in row:
                self.assertEqual(row["disposition"], "inspect")
            if "treatment" in row:
                self.assertEqual(row["treatment"], "open")
        self.assertEqual(records["L14118.0"]["status"], "review")
        self.assertIn("Both ends clipped", records["L14400.1"]["notes"])
        self.assertIn("off-map", records["L15202.0"]["notes"])
        self.assertIn("mismatch", records["A08013"]["notes"])
        for key, form, index, bearing in (("A08009", "culvert", 3886, 170.98),
                                          ("A08013", "slab", 3890, 48.56),
                                          ("A08027", "culvert", 3888, 180.66)):
            row = records[key]
            self.assertEqual((row["form"], row["road_index"]), (form, index))
            self.assertAlmostEqual(row["bearing_deg"], bearing, places=1)
            self.assertIsNone(row["span_m"])
