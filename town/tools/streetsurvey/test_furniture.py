"""Run with python3 -B town/tools/streetsurvey/test_furniture.py."""
import unittest

from furniture import Roads, convert, heading, load_roads


STAMP = "2026-12-30T21:21:26Z"


def response(*nodes):
    return {"osm3s": {"timestamp_osm_base": STAMP}, "elements": nodes}


def node(i, **tags):
    return dict(type="node", id=i, lat=42.39, lon=-72.515, tags=tags)


class Furniture(unittest.TestCase):
    roads = Roads([["", -1, [0, 0, 1, 1]], ["", 0, [-10, -10, 10, 10]]], [123])

    def test_snapshot_and_projection(self):
        data = response(dict(node(1655648660, amenity="bench"), lat=42.3211154, lon=-72.6334751),
                        node(2**33, emergency="fire_hydrant", direction="N"),
                        node(3, highway="traffic_signals"), {"type": "way"})
        result, audit = convert(data, load_roads())
        bench, hydrant = result["items"]
        self.assertEqual(set(result), {"version", "sourceDate", "items"})
        self.assertEqual((result["version"], result["sourceDate"]), (1, STAMP))
        self.assertAlmostEqual(bench["x"], -9756.424485)
        self.assertAlmostEqual(bench["z"], 7652.390214)
        self.assertFalse(bench["hasYaw"])
        self.assertEqual(hydrant, dict(id=2**33, kind="hydrant", x=0, z=0, yaw=0, hasYaw=True))
        self.assertLess(audit["maxUnityRoundingErrorM"], .001)
        self.assertEqual(audit["worldXZ"], [-10250, -8400, 21000, 13100])

    def test_direction(self):
        for tag in ("", "forward", "90;270", "nan", "-1", "361"):
            self.assertIsNone(heading(tag))
        self.assertEqual([heading(s) for s in ("nne", "90°", "270.5", "360")],
                         [22.5, 90, 270.5, 0])

    def test_independent_flags(self):
        a = node(1, amenity="bench", access="private", disused="yes")
        b = node(2, amenity="bench")
        c = dict(node(3, emergency="fire_hydrant"), lon=-72.514)
        result, audit = convert(response(a, a, b, c, node(4, **{"removed:amenity": "bench"})),
                                self.roads)
        flags = audit["flags"]
        self.assertEqual([i["id"] for i in result["items"]], [1, 2, 3])
        self.assertAlmostEqual(result["items"][2]["x"], 82.35)
        self.assertEqual(len(flags["duplicate"]), 2)
        self.assertEqual(flags["private"], [1])
        self.assertEqual(flags["retired"], [1, 4])
        self.assertEqual(flags["outOfWorld"], [3])
        self.assertEqual([hit["id"] for hit in flags["road"]], [1, 2])
        self.assertEqual(flags["road"][0]["estimatedOverlaps"], [{"wayId": 123, "centerlineM": 0}])
        self.assertFalse(self.roads.overlaps(-8, 8))

    def test_exclude_uncertain_runtime_placements(self):
        from furniture import runtime
        rows = [dict(node(i, amenity="bench"), lat=42.39+0.00001*i) for i in range(1, 8)]
        for row, overrides in zip(rows[1:], [dict(access="private"), dict(fixme="approximate"),
                dict(indoor="yes"), dict(disused="yes"), dict(level="2"), dict(access="no")]):
            row["tags"].update(overrides)
        data, qa = runtime(response(*rows), Roads([["A", 1, [-100,-100,100,-100]]], [123]))
        self.assertFalse(data["items"])  # outside this road extent
        data, qa = runtime(response(*rows), Roads([["A", 1, [-100,-100,100,-100,100,100]]], [123]))
        self.assertEqual([item["id"] for item in data["items"]], [1])
        self.assertIn("OpenStreetMap", data["attribution"])

    def test_invalid_inputs(self):
        a = node(1, amenity="bench")
        for data in (response(a, dict(a, lat=42)), response(dict(a, lon=float("nan"))),
                     dict(response(a), remark="timeout")):
            with self.assertRaises(ValueError):
                convert(data, self.roads)
        with self.assertRaises(ValueError):
            Roads([["", 0, [1, 2, 3, 4]]], [])


if __name__ == "__main__":
    unittest.main()
