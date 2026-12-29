"""Central fixtures plus optional v1 integration via WATERFLEET_ATLAS."""

import copy
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("central", ROOT / "jobs" / "central.py")
central = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(central)
ATLAS = Path(os.environ.get("WATERFLEET_ATLAS", ROOT / "atlas.json"))
GAME = ROOT.parents[2] / "src" / "map.json"


def reach(key, heights, start=0, owner="central", arc=4, name=""):
    survey = [[start + 15*i, 0, *([h]*5)] for i, h in enumerate(heights)]
    return dict(id=key, owner=owner, arc=arc, name=name, survey=survey,
                points=[p[:2] for p in survey], length=15*(len(heights)-1))


def indexed(**atlas):
    return {r["id"]: r for r in central.build(atlas)}


def offset(point, points):
    x, y = point
    result = math.inf
    for (a, b), (c, d) in zip(points, points[1:]):
        u, v = c-a, d-b
        if u or v:
            t = max(0, min(1, ((x-a)*u + (y-b)*v)/(u*u + v*v)))
            result = min(result, math.hypot(x-a-t*u, y-b-t*v))
    return result


def inside(point, loop):
    x, y = point
    return sum((b > y) != (d > y) and x < a + (c-a)*(y-b)/(d-b)
               for (a, b), (c, d) in zip(loop, loop[1:] + loop[:1])) % 2


class CentralTests(unittest.TestCase):
    def test_reverse_and_terrain_spike(self):
        line = reach("hill", [5, 4, 3, 12, 2, 1, 0])
        line["survey"][0][4] = -50
        for direction in (1, -1):
            result = central.build({"streams": [line]})[0]
            self.assertEqual(result["direction"], direction)
            self.assertEqual(result["status"], "review")
            self.assertIn("9.00 m", result["notes"])
            line["points"].reverse()
            line["survey"].reverse()

    def test_hold_unsupported_flow(self):
        for heights in ([], [1, 0], [1, 1, 1], [1, math.nan, 0],
                        [8, 2, 2, 3, 4, 5, 6, 6, 0]):
            result = indexed(streams=[reach("a", heights)])["a"]
            self.assertEqual((result["direction"], result["status"]), (0, "review"))
            json.dumps(result, allow_nan=False)

    def test_cross_owner_junction_and_seasonality(self):
        line = reach("trunk", [5, 4, 3, 2, 1], 60, name="Adams Brook")
        left = reach("left", [9, 8, 7, 6, 5], owner="eastman")
        right = reach("right", [10, 9, 8, 7, 5], owner="fort")
        right["points"][0][1] = 10
        result = indexed(streams=[left, line, right])
        self.assertEqual(set(result), {"trunk"})
        self.assertGreater(result["trunk"]["width_m"], indexed(streams=[line])["trunk"]["width_m"])
        self.assertIn("left", str(result["trunk"]["evidence"]))
        seasonal = reach("dry", [3, 4, 5], arc=5)
        r = indexed(streams=[seasonal])["dry"]
        self.assertEqual((r["regime"], r["direction"], r["status"]), ("intermittent", -1, "review"))

    def test_conflicting_junction_holds_flow(self):
        lines = [reach(key, [5, 4, 3, 2, 1]) for key in ("a", "b", "c")]
        for i, line in enumerate(lines):
            for j, (point, section) in enumerate(zip(line["points"], line["survey"])):
                point[1] = section[1] = i*j
        for row in central.build({"streams": lines}):
            self.assertEqual((row["direction"], row["status"]), (0, "review"))
            self.assertIn("junction", row["notes"])

    def test_protected_channel(self):
        line = reach("custom", [3, 2, 1], name="Mill River")
        row = indexed(streams=[line])["custom"]
        self.assertEqual((row["regime"], row["status"]), ("protected", "protect"))
        self.assertIsNone(row["width_m"])

    def test_areas_and_holes(self):
        rings = [[[0, 0], [5, 0], [0, 5], [0, 0]],
                 [[1, 1], [1, 2], [2, 1], [1, 1]]]
        for code, minor, expected in [(6, 421, "open"), (1, 421101, "open"),
                                      (2, 111, "wetland"), (6, 412, "river"),
                                      (99, 0, "protected")]:
            area = dict(id="p", owner="central", code=code, minor=minor, rings=rings)
            before = copy.deepcopy(area)
            self.assertEqual(indexed(areas=[area])["p"]["treatment"], expected)
            self.assertEqual(area, before)
        area.update(code=6, rings=[rings[0][:-1]])
        self.assertEqual(indexed(areas=[area])["p"]["status"], "protect")

    def test_crossings_remain_unverified(self):
        road = dict(id="X011", owner="central", line="L14400.2", road=854,
                    roadName="North Pleasant Street", roadClass=3,
                    xy=[-1062.86, -1144.31], nearest=[1053.99, "A08025"])
        path = dict(road, id="X012", road=6809, roadName="", roadClass=-2,
                    xy=[-1057.53, -1144.13])
        other = dict(path, owner="mill", line="other", id="X999")
        bridge = dict(id="future", owner="central", length_raw=23.6, roads=[[3, 854, "", 3]])
        result = indexed(candidates=[road, path, other], structures=[bridge])
        self.assertEqual(set(result), {"X011", "X012", "future"})
        self.assertIn("X012", result["X011"]["notes"])
        self.assertNotIn("X999", result["X011"]["notes"])
        self.assertEqual(result["X012"]["disposition"], "inspect")
        self.assertEqual(result["future"]["status"], "protect")
        for field in ("road_index", "bearing_deg", "span_m"):
            self.assertIsNone(result["future"][field])


@unittest.skipUnless(ATLAS.is_file(), "atlas unavailable")
class AtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = ATLAS.read_bytes()
        cls.atlas = json.loads(data)
        cls.snapshot = hashlib.sha256(data).hexdigest() == (
            "f696732fd3c7fbe97329eb0ea9c00611da1786206404dbdd1aff3bbf78f153ff")

    def test_coverage(self):
        before = copy.deepcopy(self.atlas)
        rows = central.build(self.atlas)
        self.assertEqual(self.atlas, before)
        self.assertEqual(central.build(self.atlas), rows)
        json.dumps(rows, allow_nan=False)
        keys = [r["id"] for group in ("streams", "areas", "structures", "candidates")
                for r in self.atlas[group] if r["owner"] == "central"]
        self.assertCountEqual([r["id"] for r in rows], keys)
        for r in rows:
            self.assertTrue(r["notes"] and r["evidence"])
            self.assertIn(r["status"], {"ready", "review", "protect"})
        if self.snapshot:
            self.assertEqual(len(rows), 48)
            records = indexed(**self.atlas)
            for line in self.atlas["streams"]:
                if line["owner"] == "central":
                    key = line["id"]
                    reverse = key in {"L15873.0", "L14400.0", "L14400.2"}
                    self.assertEqual(records[key]["direction"], -1 if reverse else 1, key)
            self.assertIn("Fort River", str(records["L15873.0"]["evidence"]))
            self.assertEqual(records["L15456.0"]["status"], "review")
            self.assertEqual(records["P7362.0"]["status"], "protect")

    @unittest.skipUnless(GAME.is_file(), "game map unavailable")
    def test_map_alignment(self):
        if not self.snapshot:
            self.skipTest("map indices are snapshot-specific")
        game = json.loads(GAME.read_text(encoding="utf-8"))
        lines = {r["id"]: r["points"] for r in self.atlas["streams"]}
        for c in self.atlas["candidates"]:
            if c["owner"] == "central":
                name, kind, coords = game["roads"][c["road"]]
                self.assertEqual((name, kind), (c["roadName"], c["roadClass"]))
                points = list(zip(coords[::2], coords[1::2]))
                for polyline in (points, lines[c["line"]]):
                    self.assertLess(offset(c["xy"], polyline), 0.03, c["id"])
        lakes = {i: list(zip(v[::2], v[1::2])) for i, (kind, v) in
                 enumerate(game["areas"]) if kind == "lake"}
        for area in self.atlas["areas"]:
            if area["owner"] == "central":
                hits = [i for i, loop in lakes.items()
                        if any(inside(p, loop) for p in area["rings"][0])]
                expected = central._EXISTING_LAKES.get(area["id"])
                self.assertEqual(hits, [] if expected is None else [expected], area["id"])
