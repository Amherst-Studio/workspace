"""Run from waterfleet with unittest discovery, including atlas checks when present."""

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("hop", ROOT / "jobs" / "hop.py")
hop = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(hop)
ATLAS = Path(os.environ.get("WATERFLEET_ATLAS", ROOT / "atlas.json"))


def line(key, points, heights, name="Hop Brook", arc=4, owner="hop"):
    return dict(id=key, name=name, points=points, length=15 * (len(points)-1),
                owner=owner, arc=arc,
                survey=[[*p, *([z] * 5)] for p, z in zip(points, heights, strict=True)])


def indexed(atlas):
    before = copy.deepcopy(atlas)
    records = hop.build(atlas)
    assert atlas == before
    json.dumps(records, allow_nan=False)
    return {r["id"]: r for r in records}


class HopTest(unittest.TestCase):
    def test_outlet_beats_reversed_grade_and_flat_tributary(self):
        river = dict(id="river", owner="fort", name="Fort River", code=6,
                     rings=[[[0, 0], [0, 5], [-5, 0], [0, 0]]])
        mouth = line("mouth", [[x, 0] for x in range(0, 61, 15)], range(5, 0, -1))
        head = line("head", [[75, 0], [60, 0]], [1, 1])
        branch = line("branch", [[60, 0], [60, 15]], [1, 1], "Montague Brook")
        atlas = dict(streams=[head, branch, mouth], areas=[river])
        records = indexed(atlas)
        self.assertEqual(set(records), {"head", "branch", "mouth"})
        self.assertEqual(records["mouth"]["direction"], -1)
        self.assertIn("opposes", records["mouth"]["notes"])
        self.assertEqual(records["head"]["direction"], 1)
        self.assertEqual(records["branch"]["direction"], -1)
        self.assertEqual(records["branch"]["status"], "review")
        self.assertGreater(records["mouth"]["width_m"], records["head"]["width_m"])
        atlas["streams"].reverse()
        self.assertEqual(records, indexed(atlas))

    def test_local_trend_order_and_seasonal_channel(self):
        points = [[0, y] for y in range(0, 91, 15)]
        reach = line("seasonal", points, range(7), "Baby Carriage Brook", 5)
        for direction in (-1, 1):
            record = indexed(dict(streams=[reach]))["seasonal"]
            self.assertEqual(record["direction"], direction)
            self.assertEqual(record["regime"], "intermittent")
            self.assertIn("dry", record["notes"])
            reach["survey"].reverse()
            reach["points"].reverse()

    def test_unsupported_grade_is_inactive(self):
        for heights in ([0, 0, 3, 0, 0], [0]*5, [0, 1, 2, float("nan"), 4]):
            reach = line("level", [[0, y] for y in range(5)], heights)
            record = indexed(dict(streams=[reach]))["level"]
            self.assertEqual(record["direction"], 0)
            self.assertIsNone(record["width_m"])
            self.assertEqual(record["status"], "review")

    def test_area_masks_holes_and_river(self):
        rings = [[[0, 0], [9, 0], [9, 9], [0, 0]], [[3, 1], [4, 2], [4, 1], [3, 1]]]
        for code, minor, treatment in [(2, 111, "wetland"), (6, 421, "open"),
                                       (6, 412, "river"), (1, 0, "open"), (8, 0, "protected")]:
            area = dict(id="P", owner="hop", code=code, minor=minor, rings=rings, name="")
            result = indexed(dict(areas=[area]))["P"]
            self.assertEqual(result["treatment"], treatment)
            self.assertIn("holes", result["notes"])

    def test_station_road_requires_matching_alignment(self):
        bridge = dict(id="A08033", owner="hop", xy=[1768.8, 5328.55],
                      kind="Stringer/Multi-beam or Girder", length_raw=9.4,
                      roads=[[1.53, 3977, "Station Road", 1]])
        reach = line("L20343.0", [[1769.72, 5325.18], [1770.66, 5349.79]], [-46, -47])
        atlas = dict(streams=[reach], structures=[bridge])
        with patch.object(hop, "_MAP", ROOT / "absent.json"):
            self.assertIsNone(indexed(atlas)["A08033"]["road_index"])
        if hop._MAP.is_file():
            result = indexed(atlas)["A08033"]
            self.assertEqual(result["road_index"], 3977)
            self.assertAlmostEqual(result["bearing_deg"], 92.32)
            self.assertIsNone(result["span_m"])
            self.assertEqual(result["status"], "review")
            reach["points"] = [[1764, 5329], [1772, 5329]]
            self.assertIsNone(indexed(atlas)["A08033"]["bearing_deg"])

    def test_unverified_intersection_with_foreign_channel(self):
        reach = line("other", [[0, 0], [0, 15]], [1, 2], owner="south")
        candidate = dict(id="X", line="other", xy=[0, 7], road=641, roadClass=1,
                         roadName="Pilgrims Way", nearest=[1568.06, "A08033"], owner="hop")
        records = indexed(dict(streams=[reach], candidates=[candidate]))
        self.assertEqual(list(records), ["X"])
        self.assertEqual(records["X"]["disposition"], "inspect")
        self.assertEqual(records["X"]["status"], "review")

    @unittest.skipUnless(ATLAS.is_file(), "snapshot unavailable")
    def test_snapshot(self):
        raw = ATLAS.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "f696732fd3c7fbe97329eb0ea9c00611da1786206404dbdd1aff3bbf78f153ff")
        atlas = json.loads(raw)
        records = indexed(atlas)
        expected = {r["id"] for group in ("streams", "areas", "structures", "candidates")
                    for r in atlas[group] if r["owner"] == "hop"}
        self.assertEqual(set(records), expected)
        self.assertEqual(len(hop.build(atlas)), 76)
        for reach in atlas["streams"]:
            reach["points"].reverse()
            reach["survey"].reverse()
        reversed_records = indexed(atlas)
        for record in records.values():
            self.assertTrue(record["evidence"] and record["notes"])
            if "direction" in record:
                self.assertIn(record["direction"], (-1, 1))
                self.assertGreater(record["width_m"], 0)
                flipped = reversed_records[record["id"]]
                self.assertEqual(flipped["direction"], -record["direction"])
                self.assertEqual(flipped["width_m"], record["width_m"])
            if "disposition" in record:
                self.assertEqual(record["disposition"], "inspect")
        for key in ("L13909.0", "L14817.0", "L15881.0", "L19412.0"):
            self.assertEqual(records[key]["direction"], 1)
        for key in ("L15776.0", "L16657.0", "L17339.0", "L15331.0", "L16790.0"):
            self.assertEqual(records[key]["direction"], -1)
        self.assertEqual(records["P860.0"]["treatment"], "wetland")
        self.assertEqual(records["A08030"]["form"], "girder")
        self.assertIsNone(records["A08030"]["bearing_deg"])
        self.assertEqual(records["A08033"]["status"], "review")
