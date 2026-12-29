"""Run with WATERFLEET_ATLAS pointing at atlas.json for snapshot checks."""

from copy import deepcopy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("fort", ROOT / "jobs" / "fort.py")
fort = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fort)
ATLAS = Path(os.environ.get("WATERFLEET_ATLAS", ROOT / "atlas.json"))


def line(key, a, b, heights, name="Fort River", arc=4):
    rows = [[a + (b-a)*i/(len(heights)-1), 0, h+1, h, h, h, h+1]
            for i, h in enumerate(heights)]
    return dict(id=key, owner="fort", name=name, arc=arc, length=abs(a-b),
                points=[[a, 0], [b, 0]], survey=rows)


def area(key, x, minor=421, code=6):
    ring = [[x, 0], [x+10, 0], [x+10, 10], [x, 10], [x, 0]]
    return dict(id=key, owner="fort", name="Fort River" if minor == 412 else "",
                minor=minor, code=code, area=100, rings=[ring])


def packet(streams=(), areas=(), structures=(), candidates=()):
    return dict(streams=list(streams), areas=list(areas),
                structures=list(structures), candidates=list(candidates))


def records(atlas):
    result = fort.build(atlas)
    json.dumps(result, allow_nan=False)
    return {r["id"]: r for r in result}


class FortTests(unittest.TestCase):
    def setUp(self):
        missing = patch.object(fort, "_MAP", ROOT / "absent-map.json")
        missing.start()
        self.addCleanup(missing.stop)

    def test_pool_and_foreign_reach_resolve_adverse_slope(self):
        upstream = line("up", 0, 30, [2, 2, 3, 4])
        lower = line("down", 80, 40, [1, 1, 2, 2])
        lower["owner"] = "other"
        tributary = line("branch", 0, -30, [2, 3, 4, 5], "")
        atlas = packet([lower, tributary, upstream], [area("pool", 30), area("wide", 80, 412)])
        before = deepcopy(atlas)
        result = records(atlas)
        self.assertEqual(atlas, before)
        self.assertNotIn("down", result)
        self.assertEqual(result["up"]["direction"], 1)
        self.assertEqual(result["up"]["status"], "review")
        self.assertEqual(result["branch"]["direction"], -1)
        upstream["points"].reverse()
        upstream["survey"].reverse()
        self.assertEqual(records(atlas)["up"]["direction"], -1)

    def test_dry_flat_and_invalid(self):
        tiny = line("tiny", 0, 3, [-6.52, -7.16], "", 5)
        flat = line("flat", 10, 60, [0]*5, "")
        bad = line("bad", 60, 100, [2, 1, float("nan"), 0])
        result = records(packet([tiny, flat, bad]))
        self.assertEqual(result["tiny"]["regime"], "intermittent")
        self.assertEqual(result["flat"]["status"], "review")
        self.assertEqual(result["bad"]["regime"], "protected")
        self.assertTrue(all(r["direction"] == 0 for r in result.values()))

    def test_masks_and_holes(self):
        marsh = area("marsh", 0, 111, 2)
        marsh["rings"].append([[1, 1], [1, 2], [2, 2], [1, 1]])
        atlas = packet(areas=[marsh, area("river", 20, 412), area("pond", 40)])
        before = deepcopy(atlas)
        self.assertEqual([r["treatment"] for r in fort.build(atlas)],
                         ["wetland", "river", "open"])
        self.assertEqual(atlas, before)

    def test_reject_underpass_and_missing_map(self):
        crossing = dict(id="A08015", owner="fort", ref="63W", xy=[861.24, 3649],
                        carries="OTHER NORWTTUCK BP", crosses="HWY S EAST ST",
                        kind="Girder and Floorbeam System", length_raw=32.5,
                        roads=[[0.34, 0, "South East Street", 3]])
        atlas = packet(structures=[crossing])
        self.assertIsNone(records(atlas)["A08015"]["bearing_deg"])
        roads = [["South East Street", 3, [860.9, 3664.6, 860.9, 3635.7]]]
        result = fort._structure(crossing, roads, atlas)
        self.assertIsNone(result["road_index"])
        self.assertIsNone(result["span_m"])
        self.assertEqual(result["status"], "protect")

    def test_tangent_and_segment_clamping(self):
        roads = [["Route", 1, [0, 0, 0, 0, 10, 0]]]
        self.assertEqual(fort._axis(roads, 0, "Route", 1, [13, 4]), (5, (10, 0), 90))
        self.assertIsNone(fort._axis(roads, 0, "stale", 1, [0, 0]))
        paths = [("bank", [[-1, -2], [0, -2], [1, -2]])]
        self.assertEqual(list(fort._intercepts((0, 0), 0, paths)), [("bank", 2)])

    def test_candidate_is_never_inventory(self):
        candidate = dict(id="X054", owner="fort", line="L12644.0", road=642,
                         roadName="Cranberry Lane", roadClass=1, xy=[3141.16, 2668.36],
                         nearest=[1095.96, "A08005"])
        result = records(packet(candidates=[candidate]))["X054"]
        self.assertEqual(result["disposition"], "inspect")
        self.assertIn("culvert", result["notes"])


@unittest.skipUnless(ATLAS.is_file(), "GIS packet unavailable")
class SnapshotTests(unittest.TestCase):
    def test_amherst(self):
        data = ATLAS.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         "f696732fd3c7fbe97329eb0ea9c00611da1786206404dbdd1aff3bbf78f153ff")
        atlas = json.loads(data)
        output = fort.build(atlas)
        expected = [r["id"] for group in ("streams", "areas", "structures", "candidates")
                    for r in atlas[group] if r["owner"] == "fort"]
        self.assertCountEqual([r["id"] for r in output], expected)
        self.assertEqual(len(output), 50)
        by_id = records(atlas)
        self.assertEqual(output, list(by_id.values()))
        for r in output:
            self.assertTrue(r["notes"] and r["evidence"])
            self.assertIn(r["status"], ("ready", "review", "protect"))
        for key in ("L15274.0", "L15275.0", "L15216.0"):
            self.assertEqual(by_id[key]["direction"], -1)
        self.assertEqual(by_id["L20136.0"]["direction"], 1)
        self.assertEqual(by_id["L20136.0"]["status"], "review")
        self.assertEqual(by_id["P10362.0"]["treatment"], "river")
        self.assertEqual(by_id["A08004"]["form"], "culvert")
        self.assertEqual(by_id["A08031"]["form"], "truss")
        for key in ("A08015", "A08031"):
            self.assertIsNone(by_id[key]["road_index"])
        if fort._MAP.is_file():
            self.assertEqual(by_id["A08004"]["road_index"], 2042)
            self.assertIn("offset", by_id["A08004"]["notes"])
            self.assertAlmostEqual(by_id["A08004"]["bearing_deg"], 6.34)
            self.assertIn("P10362.0", " ".join(by_id["A08004"]["evidence"]))
            self.assertEqual(by_id["A08014"]["road_index"], 8629)
