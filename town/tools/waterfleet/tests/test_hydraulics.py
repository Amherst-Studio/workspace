"""Run with unittest discover. WATERFLEET_ATLAS may point to a scratch copy."""

import copy
import importlib.util
import json
import math
import os
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("hydraulics", ROOT / "jobs/hydraulics.py")
hydraulics = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(hydraulics)
build = hydraulics.build
ATLAS = Path(os.environ.get("WATERFLEET_ATLAS", ROOT / "atlas.json"))


def line(key, *xyz):
    return dict(id=key, arc=4, survey=[
        [x, y, h + 1, h + .5, h, h + .5, h + 1] for x, y, h in xyz
    ])


def ready(key, direction=1, width=3):
    return dict(id=key, status="ready", direction=direction,
                width_m=width, regime="flowing")


class Hydraulics(unittest.TestCase):
    def setUp(self):
        self.stream = line("a", (0, 0, 2), (10, 0, 1), (20, 0, 0))
        self.atlas = {"streams": [self.stream]}

    def test_reverse_bend_in_south_coordinates(self):
        s = line("b", (4, 5, -5), (4, 0, -4.99), (9, 0, -4.98))
        a, b, c = build({"streams": [s]}, [ready("b", -1)])["b"]["samples"]
        self.assertEqual([p[:2] for p in (a, b, c)], [[4, 5], [4, 0], [9, 0]])
        self.assertAlmostEqual(a[4], 0)
        self.assertGreater(a[5], 0)
        self.assertLess(b[4], 0)
        self.assertAlmostEqual(b[4], -b[5])
        self.assertLess(c[4], 0)
        self.assertEqual(c[5], 0)
        self.assertLess(a[3], c[3])

    def test_confluence_at_interior_station(self):
        self.atlas["streams"].append(line("b", (10, 0, .7), (10, -10, .6)))
        records = [ready("a", width=8), ready("b", -1, 1), {"id": "area"}]
        before = copy.deepcopy((self.atlas, records))
        out = build(self.atlas, records)
        self.assertEqual(before, (self.atlas, records))
        self.atlas["streams"].reverse()
        self.assertEqual(out, build(self.atlas, records[::-1]))
        a, b = out["a"]["samples"], out["b"]["samples"]
        self.assertEqual(a[1][:4], b[0][:4])
        self.assertEqual((a[1][6], b[0][6]), (8, 1))
        self.assertGreaterEqual(b[1][3], a[1][3])
        self.assertGreaterEqual(a[0][3], a[1][3])
        self.assertGreaterEqual(a[1][3], a[2][3])

    def test_crossing_interpolation_uses_chainage(self):
        s = line("s", (0, 0, 6), (10, 0, 12), (20, 0, 12),
                 (30, 0, 12), (30, 15, 1.5))
        for hint in ({"structures": [{"xy": [20, 0], "crosses": "WATER BROOK"}]},
                     {"candidates": [{"line": "s", "xy": [20, 0]}]}):
            out = build(dict(streams=[s], **hint), [ready("s")])["s"]
            self.assertIn("crossing_interpolated", out["flags"])
            self.assertIn("grade_difference_over_1m_review", out["flags"])
            self.assertAlmostEqual(out["samples"][2][3], out["samples"][0][3] - 2)
            self.assertEqual(s["survey"][2][4], 12)

    def test_low_banks_after_pooling(self):
        s = line("a", (0, 0, 1), (10, 0, 5))
        out = build(dict(streams=[s]), [ready("a")])["a"]
        self.assertIn("water_above_centre_over_30cm_review", out["flags"])
        self.assertIn("possible_overbank_review", out["flags"])

    def test_flat_pool_and_unsupported_crossing(self):
        s = line("a", (0, 0, 1), (10, 0, 1))
        out = build(dict(streams=[s], candidates=[dict(line="a", xy=[5, 0])]),
                    [ready("a")])["a"]
        self.assertIn("unbracketed_crossing", out["flags"])
        self.assertIn("no_net_drop_review", out["flags"])
        for p in out["samples"]:
            self.assertEqual(p[4:6], [0, 0])

    def test_cycle_does_not_disable_adjacent_stream(self):
        self.atlas["streams"].extend([
            line("b", (20, 0, 0), (0, 0, 2)),
            line("c", (20, 0, 0), (20, 10, -1))])
        out = build(self.atlas, list(map(ready, "abc")))
        self.assertTrue(out["c"]["active"])
        for key in "ab":
            self.assertFalse(out[key]["active"])
            self.assertIn("flow_cycle_review", out[key]["flags"])

    def assert_inactive(self, records):
        out = build(self.atlas, records)["a"]
        self.assertFalse(out["active"])
        self.assertEqual(out["samples"], [])
        self.assertTrue(out["flags"])
        json.dumps(out, allow_nan=False)

    def test_inactive_decisions(self):
        self.assert_inactive([])
        for change in [dict(status="protect"), dict(status="review"),
                       dict(regime="protected"), dict(regime="intermittent"),
                       dict(direction=0), dict(direction=True), dict(width_m=None),
                       dict(width_m=0), dict(width_m=math.inf)]:
            with self.subTest(change=change):
                self.assert_inactive([ready("a") | change])

    def test_real_clipped_intermittent(self):
        self.stream.update(arc=5, survey=[
            [3275.53, 2627.79, -6.26, -6.22, -6.52, -6.95, -7.01],
            [3272.61, 2628.07, -6.93, -6.91, -7.16, -7.36, -7.24]])
        self.assert_inactive([ready("a")])

    def test_bad_surveys(self):
        row = self.stream["survey"][0]
        for survey in ([], [row], [row, row], [row, [1, 2]],
                       [row, [1, 0, 1, 2, math.nan, 2, 1]]):
            self.stream["survey"] = survey
            self.assert_inactive([ready("a")])

    def test_ambiguous_id(self):
        with self.assertRaises(ValueError):
            build(self.atlas, [ready("a"), ready("a", -1)])
        self.atlas["streams"].append(self.stream)
        with self.assertRaises(ValueError):
            build(self.atlas, [])

    @unittest.skipUnless(ATLAS.is_file(), "atlas not present")
    def test_atlas_with_synthetic_decisions(self):
        # Stress both orientations without asserting real flow or readiness.
        atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
        records = []
        for s in atlas["streams"]:
            rows = s["survey"]
            records.append(ready(s["id"], 1 if rows[0][4] >= rows[-1][4] else -1))
        result = build(atlas, records)
        json.dumps(result, allow_nan=False)
        self.assertEqual(set(result), {s["id"] for s in atlas["streams"]})
        joins = {}
        for s, r in zip(atlas["streams"], records):
            channel = result[s["id"]]
            self.assertEqual(channel["active"], s["arc"] == 4, s["id"])
            if not channel["active"]:
                self.assertFalse(channel["samples"])
                continue
            samples = channel["samples"]
            self.assertEqual(len(samples), len(s["survey"]))
            for p, row in zip(samples, s["survey"]):
                self.assertEqual(p[:2], row[:2])
                self.assertLess(p[2], p[3])
                self.assertLessEqual(math.hypot(*p[4:6]), 2.500001)
                self.assertEqual(p[6], r["width_m"])
                self.assertEqual(joins.setdefault(tuple(p[:2]), p[2:4]), p[2:4])
            levels = [p[3] for p in samples[::r["direction"]]]
            self.assertEqual(levels, sorted(levels, reverse=True))


if __name__ == "__main__":
    unittest.main()
