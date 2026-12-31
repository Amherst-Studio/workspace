"""Run directly with python -B test_junctions.py."""
import json
import math
from collections import defaultdict
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import junctions


class JunctionTests(unittest.TestCase):
    def test_crossings_and_gaps(self):
        rows = [["", 1, [-5, 0, 0, 0, 5, 0]], ["", 1, [0, -5, 0, 0, 0, 5]],
                ["", 1, [-3, -5, -3, 5]], ["", 0, [2, 10, 2, 1]]]
        survey = dict(origin="test", wayIds=[1, 2, 3, 0], tags={"2": {"bridge": "yes"}})
        data = junctions.inventory(rows, survey)
        self.assertFalse(data["junctions"])
        self.assertIn((3, 0, 1), [(m["road_id"], m["target_id"], m["gap_m"])
                                  for m in data["near_misses"]])
        survey["tags"].clear()
        node, = junctions.inventory(rows, survey)["junctions"]
        self.assertEqual([a["bearing"] for a in node["approaches"]], [0, 90, 180, 270])
        with self.assertRaises(ValueError):
            junctions.inventory(rows[:-1], survey)

    def test_directions(self):
        rows = [["", 1, [-2, 0, 0, 0, 0, 0, 2, 0]], ["", -1, [0, 0, 0, 1]],
                ["", 0, [0, 0, 0, -2]], ["", 0, [0, 0, 0, 2]]]
        survey = dict(origin="test", wayIds=[1, 2, 0],
                      tags={"1": {"junction": "roundabout"}, "2": {"oneway": "-1"}})
        node, = junctions.inventory(rows, survey)["junctions"]
        self.assertEqual([(a["inbound"], a["outbound"]) for a in node["approaches"]],
                         [(True, False), (False, True), (None, None), (True, False)])
        self.assertEqual(junctions.flow({"oneway": "no"}, True), (True, True))

    def test_workspace(self):
        root = Path(__file__).resolve().parents[3]
        with tempfile.TemporaryDirectory() as out:
            subprocess.run([sys.executable, "-B", junctions.__file__, "--root", root,
                            "--out", out], check=True)
            data = json.loads((Path(out) / "junctions.json").read_bytes())
        rows = json.loads((root / "src/map.json").read_bytes())["roads"]
        neighbors = defaultdict(set)
        for i, (name, kind, xy) in enumerate(rows):
            if kind < 0:
                continue
            for j in range(2, len(xy), 2):
                a, b = tuple(xy[j-2:j]), tuple(xy[j:j+2])
                if a != b:
                    neighbors[a].add((b, i))
                    neighbors[b].add((a, i))
        nodes = {(n["x"], n["z"]): n for n in data["junctions"]}
        self.assertEqual(len(nodes), len(data["junctions"]))
        self.assertEqual(len({n["key"] for n in nodes.values()}), len(nodes))
        self.assertEqual(set(nodes), {p for p, e in neighbors.items() if len(e) >= 3})
        for (x, z), node in nodes.items():
            legs = node["approaches"]
            self.assertEqual(node["leg_count"], len(legs))
            expected = sorted((round((math.degrees(math.atan2(v-z, u-x))+90) % 360, 4) % 360, i)
                              for (u, v), i in neighbors[x, z])
            self.assertEqual([(a["bearing"], a["road_id"]) for a in legs], expected)
        for point, names in [
            ((-398.6, 1593.7), ["Main Street", "North Pleasant Street", "South Pleasant Street"]),
            ((-399.4, 1574), ["Amity Street", "North Pleasant Street", "North Pleasant Street"]),
            ((-744.4, 1599.5), ["Amity Street", "Lincoln Avenue"] * 2)]:
            self.assertCountEqual([a["name"] for a in nodes[point]["approaches"]], names)


if __name__ == "__main__":
    unittest.main()
