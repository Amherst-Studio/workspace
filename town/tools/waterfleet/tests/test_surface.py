"""Exercise surface generation independently of the spatial and hydraulics jobs."""

import copy
import hashlib
import importlib.util
import json
import math
import os
import struct
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("surface", ROOT / "jobs/surface.py")
surface = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(surface)
ATLAS = Path(os.environ.get("WATERFLEET_ATLAS", ROOT / "atlas.json"))

RESERVOIR = {
    "id": "P10248.1", "owner": "mill", "name": "Atkins Reservoir", "code": 1,
    "minor": 421101, "area": 58.47,
    "rings": [[[2235.92, -3878.91], [2239.44, -3870.07], [2242.64, -3866.29],
               [2238.71, -3888.82], [2235.92, -3878.91]]],
}
DRY = {
    "id": "L16354.0", "name": "", "owner": "fort", "arc": 5, "length": 2.93,
    "points": [[3275.53, 2627.79], [3272.61, 2628.07]],
    "survey": [[3275.53, 2627.79, -6.26, -6.22, -6.52, -6.95, -7.01],
               [3272.61, 2628.07, -6.93, -6.91, -7.16, -7.36, -7.24]],
}


def channel(line, width=4.):
    return dict(active=True, flags=["synthetic test flow"],
                samples=[[x, s, h-1, h, -1., .5, width]
                         for x, s, _, _, h, _, _ in line["survey"]])


def decision(feature, **fields):
    return dict(id=feature["id"], status="ready", **fields)


def area2(ring):
    return abs(sum(x*t-s*u for (x, s), (u, t) in zip(ring, ring[1:]+ring[:1])))


class SurfaceTests(unittest.TestCase):
    def setUp(self):
        self.line = dict(id="L", arc=4, survey=[
            [0, 10, 6, 5.2, 5, 7, 8], [10, 10, 7, 6, 5, 7, 8],
            [10, 20, 7, 6, 5, 7, 8]])
        self.record = decision(self.line, regime="flowing", direction=-1)
        self.channel = channel(self.line)

    def ribbon(self):
        return surface.build({"streams": [self.line]}, [self.record], {"L": self.channel})

    def check_mesh(self, m):
        self.assertTrue(m["triangles"])
        self.assertTrue(m["material"])
        vertices = m["vertices"]
        self.assertEqual(len(vertices), len(m["flow"]))
        self.assertEqual(len(vertices), len(m["edge_distance_m"]))
        self.assertEqual(min(m["edge_distance_m"]), 0)
        self.assertGreater(max(m["edge_distance_m"]), 0)
        unity = [struct.unpack("fff", struct.pack("fff", *v)) for v in vertices]
        used = set()
        total = 0.
        for face in m["triangles"]:
            used.update(face)
            (x, _, z), (u, _, v), (a, _, b) = [vertices[i] for i in face]
            up = (v-z)*(a-x) - (u-x)*(b-z)
            self.assertGreater(up, 1e-10, m["id"])
            (x, _, z), (u, _, v), (a, _, b) = [unity[i] for i in face]
            self.assertGreater((v-z)*(a-x) - (u-x)*(b-z), 0, m["id"])
            total += up
        self.assertEqual(used, set(range(len(vertices))))
        json.dumps(m, allow_nan=False)
        return total

    def test_seams_flow_winding_and_shoulder_sides(self):
        before = copy.deepcopy((self.line, self.record, self.channel))
        water, bank = self.ribbon()
        self.assertEqual((self.line, self.record, self.channel), before)
        self.assertEqual([water, bank], self.ribbon())
        self.assertEqual((water["role"], bank["role"]), ("water", "bank"))
        self.assertEqual(water["vertices"][:3], [[0, 5, -8], [0, 5, -10], [0, 5, -12]])
        self.assertEqual(water["flow"], [[-1, -.5]]*9)
        self.assertEqual(water["edge_distance_m"][:3], [0, 2, 0])
        self.assertAlmostEqual(bank["vertices"][0][1], 5.2)
        self.assertGreater(bank["vertices"][3][1], 5.2)
        for i in range(3):
            self.assertEqual(bank["vertices"][4*i+1:4*i+3], water["vertices"][3*i:3*i+3:2])
        self.assertAlmostEqual(self.check_mesh(water)/2, 80.)
        self.assertAlmostEqual(self.check_mesh(bank)/2, 48.)

    def test_wide_variable_sections_at_tight_bend(self):
        self.channel["samples"][1][-1] = 32.
        for mesh in self.ribbon():
            self.check_mesh(mesh)
            self.assertIn("width narrowed at tight bend", mesh["flags"])

    def test_explicit_gates(self):
        for field, value in (("status", "review"), ("status", "protect"), ("direction", 0),
                             ("regime", "intermittent"), ("regime", "protected")):
            record = dict(self.record, **{field: value})
            self.assertEqual(surface.build({"streams": [self.line]}, [record],
                                           {"L": self.channel}), [])
        self.channel["active"] = False
        self.assertEqual(self.ribbon(), [])
        self.assertFalse(surface.build({"streams": [DRY]}, [dict(self.record, id=DRY["id"])],
                                       {DRY["id"]: channel(DRY)}))
        self.assertFalse(surface.build({"streams": [self.line]}, [], {"L": self.channel}))
        self.assertFalse(surface.build({"streams": [self.line]}, [self.record], {}))

    def test_corrupt_active_channels_fail_with_id(self):
        for index, value in [(0, 1), (2, 5), (4, math.nan), (5, math.inf), (6, -1)]:
            self.channel = channel(self.line)
            self.channel["samples"][0][index] = value
            with self.assertRaisesRegex(ValueError, "L:"):
                self.ribbon()
        self.channel = channel(self.line)
        self.channel["samples"].pop()
        with self.assertRaisesRegex(ValueError, "L:"):
            self.ribbon()

    def test_concavity_holes_and_mask(self):
        rings = [[[0, 0], [12, 0], [12, 12], [5, 12], [5, 6], [0, 6], [0, 0]],
                 [[1, 1], [3, 1], [3, 3], [1, 3], [1, 1]],
                 [[7, 7], [7, 9], [9, 9], [9, 7], [7, 7]]]
        for exterior in (rings[0], rings[0][::-1]):
            area = dict(id="M", code=2, rings=[exterior, *rings[1:]])
            atlas = dict(areas=[area], streams=[self.line])
            record = decision(area, treatment="wetland")
            mask, = surface.build(atlas, [record], {})
            self.assertTrue(mask["mask_only"])
            self.assertEqual(mask["role"], "wetland_mask")
            self.assertAlmostEqual(self.check_mesh(mask)/2, 106.)
            for tri in mask["triangles"]:
                x, _, z = [sum(coords)/3 for coords in zip(*(mask["vertices"][i] for i in tri))]
                self.assertFalse(1 < x < 3 and 1 < -z < 3)
                self.assertFalse(7 < x < 9 and 7 < -z < 9)
                self.assertFalse(x < 5 and -z > 6)
            self.assertFalse(surface.build(atlas, [dict(record, treatment="open")], {}))

    def test_real_reservoir_and_unplaced_footprint(self):
        atlas = dict(areas=[RESERVOIR])
        record = decision(RESERVOIR, treatment="open")
        for change in ({"status": "protect"}, {"status": "review"}, {"treatment": "protected"}):
            self.assertFalse(surface.build(atlas, [dict(record, **change)], {}))
        mesh, = surface.build(atlas, [record], {})
        self.assertTrue(mesh["projection_only"])
        self.assertAlmostEqual(self.check_mesh(mesh), area2(RESERVOIR["rings"][0]))
        atlas["streams"] = [DRY]
        mesh, = surface.build(atlas, [record], {})
        self.assertTrue(mesh["requires_review"])
        self.assertGreater(mesh["max_survey_gap_m"], 100)
        self.assertEqual(len({v[1] for v in mesh["vertices"]}), 1)

    def test_bad_holes_cannot_be_silently_filled(self):
        for hole in ([[1, 1], [4, 1], [1, 2]], [[0, 0], [1, 1], [2, 2]],
                     [[1, 1], [2, 2], [2, 1], [1, 2]]):
            area = dict(id="P", code=6, rings=[[[0, 0], [3, 0], [3, 3], [0, 3]], hole])
            with self.assertRaisesRegex(ValueError, "P:"):
                surface.build({"areas": [area]}, [decision(area, treatment="river")], {})

    @unittest.skipUnless(ATLAS.is_file(), "GIS packet unavailable")
    def test_snapshot_with_synthetic_decisions_and_flow(self):
        raw = ATLAS.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "f696732fd3c7fbe97329eb0ea9c00611da1786206404dbdd1aff3bbf78f153ff")
        atlas = json.loads(raw)
        areas = {p["id"]: p for p in atlas["areas"]}
        records = [decision(p, treatment="wetland" if p["code"] == 2 else
                            "river" if p["minor"] == 412 else "open") for p in areas.values()]
        channels = {}
        for line in atlas["streams"]:
            records.append(decision(line, direction=1, regime="flowing"))
            channels[line["id"]] = channel(line, 12.)
        meshes = surface.build(atlas, records, channels)
        expected = {(p["id"], "wetland_mask" if p["code"] == 2 else "area")
                    for p in areas.values()}
        expected.update((line["id"], role) for line in atlas["streams"]
                        if line["arc"] == 4 for role in ("water", "bank"))
        self.assertCountEqual([(m["id"], m["role"]) for m in meshes], expected)
        for mesh in meshes:
            total = self.check_mesh(mesh)
            if mesh["id"] in areas:
                exterior, *holes = areas[mesh["id"]]["rings"]
                self.assertAlmostEqual(total, area2(exterior)-sum(map(area2, holes)), places=5)


if __name__ == "__main__":
    unittest.main()
