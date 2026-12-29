"""Run with MILL_ATLAS pointing at a scratch copy if atlas.json is absent."""
import copy
import importlib.util
import json
import os
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("mill", ROOT / "jobs" / "mill.py")
mill = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mill)
ATLAS = Path(os.environ.get("MILL_ATLAS", ROOT / "atlas.json"))


def reach(key, x, heights, name="", arc=4, owner="mill"):
    rows = [[x + i * 10, 0, z + 1, z, z, z, z + 1] for i, z in enumerate(heights)]
    return dict(id=key, name=name, arc=arc, owner=owner, survey=rows,
                length=10 * (len(rows)-1), points=[p[:2] for p in rows])


def records(**groups):
    return {item["id"]: item for item in mill.build(groups)}


class MillTests(unittest.TestCase):
    def setUp(self):
        local = patch.object(mill, "_MAP")
        self.source = local.start()
        self.addCleanup(local.stop)
        self.map_data(roads=[], areas=[])

    def map_data(self, **data):
        self.source.open.return_value.__enter__.return_value.read.return_value = json.dumps(data)

    def test_direction_width_and_support(self):
        high = reach("high", 0, [1, 2, 3, 4, 5, 6])
        low = reach("low", 100, [6, 5, 4, 3, 2, 1], arc=5)
        flat = reach("flat", 200, [1, 1.02])
        bad = reach("bad", 300, [1, float("nan"), 3])
        hump = reach("hump", 400, [6, 5, 12, 3, 2, 1])
        result = records(streams=[high, low, flat, bad, hump])
        self.assertEqual(result["high"]["direction"], -1)
        self.assertEqual(result["low"]["direction"], 1)
        self.assertEqual(result["low"]["regime"], "intermittent")
        self.assertLess(result["low"]["width_m"], result["high"]["width_m"])
        self.assertEqual(result["hump"]["status"], "review")
        for key in ("flat", "bad"):
            self.assertEqual(result[key]["direction"], 0)
            self.assertIsNone(result[key]["width_m"])
            self.assertEqual(result[key]["status"], "review")
        json.dumps(result, allow_nan=False)

    def test_cross_owner_flow_and_order(self):
        link = reach("link", 0, [0, 0.01])
        downstream = reach("exit", 10, [0.01, -1, -2, -3, -4], owner="central")
        result = records(streams=[link, downstream])
        self.assertEqual(set(result), {"link"})
        self.assertEqual(result["link"]["direction"], 1)
        self.assertEqual(result["link"]["status"], "review")
        link["points"].reverse()
        link["survey"].reverse()
        self.assertEqual(records(streams=[downstream, link])["link"]["direction"], -1)

    def test_mill_split_and_rejoin(self):
        lines = [reach(k, 0, [5, 4, 3, 2, 1], "Mill River")
                 for k in ("L15633.0", "L15634.0")]
        lines[1]["points"][2][1] = 15
        lines.append(reach("out", 40, [1, 0, -1, -2, -3], "Mill River"))
        for item in records(streams=lines).values():
            self.assertEqual(item["regime"], "protected")
            self.assertEqual(item["direction"], 1)
            self.assertNotIn("conflicting", item["notes"])

    def test_treatments_and_existing_water(self):
        ring = [[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]]
        hole = [[2, 2], [2, 3], [3, 3], [2, 2]]
        areas = [dict(id=k, name="", owner="mill", area=99.5, code=c, minor=m,
                      rings=[ring, hole]) for k, c, m in
                 [("pond", 6, 421), ("wide", 6, 412), ("marsh", 2, 111), ("res", 1, 421101)]]
        original = copy.deepcopy(areas)
        result = records(areas=areas)
        self.assertEqual([r["treatment"] for r in result.values()],
                         ["open", "river", "wetland", "open"])
        self.assertEqual(areas, original)
        self.map_data(areas=[["lake", [-1, -1, 4, -1, 4, 4, -1, 4]]])
        result = records(areas=areas, streams=[reach("brook", 0, [4, 3, 2, 1, 0])])
        self.assertEqual(result["brook"]["status"], "protect")
        self.assertEqual(result["pond"]["treatment"], "protected")
        self.assertEqual(result["marsh"]["treatment"], "wetland")

    def test_water_between_vertices_and_inside_hole(self):
        lakes = list(mill._lakes({"areas": [["lake", [3, 3, 7, 3, 7, 7, 3, 7]]]}))
        self.assertTrue(mill._overlap([[0, 5], [10, 5]], lakes))
        outer = [[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]]
        hole = [[2, 2], [8, 2], [8, 8], [2, 8], [2, 2]]
        self.assertTrue(mill._overlap(outer, lakes, []))
        self.assertFalse(mill._overlap(outer, lakes, [hole]))

    def test_structure_projection_and_stale_hints(self):
        self.map_data(roads=[["State Street", 1, [0, 10, 0, 10, 0, -10]]])
        bridge = dict(id="A08029", ref="0PB", owner="mill", xy=[0, 0],
                      carries="HWY STATE ST", crosses="WATER MILL RIVER",
                      category="Bridge (NBI)", kind="Culvert (includes frame culverts)",
                      length_raw=15.2, roads=[[0, 0, "State Street", 1]])
        item = records(structures=[bridge])["A08029"]
        self.assertEqual((item["road_index"], item["bearing_deg"]), (0, 0))
        self.assertEqual((item["form"], item["status"]), ("culvert", "protect"))
        self.assertIsNone(item["span_m"])
        bridge["roads"][0][2] = "Other"
        item = records(structures=[bridge])["A08029"]
        self.assertIsNone(item["road_index"])
        self.assertIsNone(item["bearing_deg"])

    def test_candidate_no_map(self):
        self.source.open.side_effect = FileNotFoundError
        trail = dict(id="X050", owner="mill", line="L13766.0", road=2932,
                     roadName="", roadClass=0, xy=[919.99, -1745.84], nearest=[1442.08, "A08007"])
        item = records(candidates=[trail])["X050"]
        self.assertEqual((item["status"], item["disposition"]), ("review", "inspect"))
        self.assertIn("trail", item["notes"])


@unittest.skipUnless(ATLAS.is_file(), "atlas not installed")
class SnapshotTests(unittest.TestCase):
    def test_snapshot(self):
        atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
        expected = [s["id"] for group in ("streams", "areas", "structures", "candidates")
                    for s in atlas[group] if s["owner"] == "mill"]
        original = copy.deepcopy(atlas)
        rows = mill.build(atlas)
        self.assertEqual(atlas, original)
        self.assertEqual(rows, mill.build(atlas))
        json.dumps(rows, allow_nan=False)
        self.assertEqual(len(rows), 106)
        self.assertEqual(Counter(r["id"] for r in rows), Counter(expected))
        items = {r["id"]: r for r in rows}
        self.assertEqual(len(items), len(rows))
        for row in rows:
            self.assertTrue(row["notes"] and row["evidence"])
            self.assertIn(row["status"], {"review", "protect", "ready"})
            if "road_index" in row:
                if mill._MAP.is_file():
                    self.assertIsInstance(row["road_index"], int)
                    self.assertTrue(0 <= row["bearing_deg"] < 360)
                self.assertIsNone(row["span_m"])
                self.assertNotEqual(row["status"], "ready")
            if "disposition" in row:
                self.assertEqual(row["disposition"], "inspect")
        for key in ("L15756.0", "L10684.0", "L17556.0", "L10237.0", "L13925.0"):
            self.assertEqual(items[key]["direction"], 1, key)
        self.assertEqual(items["L10592.0"]["direction"], -1)
        self.assertEqual(items["L14446.0"]["direction"], 0)
        self.assertEqual(items["P1117.0"]["status"], "protect")
        self.assertEqual(items["P6335.0"]["treatment"], "wetland")
        self.assertIn("mismatch", items["A08020"]["notes"])
        self.assertEqual(sum(r.get("form") == "culvert" for r in rows), 4)


if __name__ == "__main__":
    unittest.main()
