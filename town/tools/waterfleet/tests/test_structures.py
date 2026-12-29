"""Run with WATERFLEET_ATLAS set to exercise a scratch copy of the packet."""

import copy
import importlib.util
import json
import math
import os
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("structures", ROOT / "jobs/structures.py")
structures = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(structures)
ATLAS = Path(os.environ.get("WATERFLEET_ATLAS", ROOT / "atlas.json"))


class Structures(unittest.TestCase):
    def setUp(self):
        self.site = dict(id="A08006", xy=[1652.52, 1471.72], kind="Slab",
                         roads=[[4.07, 898, "Pelham Road", 3]],
                         crosses="WATER FORT RIVER", length_raw=11)
        self.row = dict(id="A08006", status="ready", span_m=11, road_index=898,
                        bearing_deg=90, form="slab", deck_y=-41, deck_width_m=8)
        self.atlas = {"structures": [self.site]}

    def parts(self):
        result = structures.build(self.atlas, [self.row])
        self.assertEqual(len(result), len({m["role"] for m in result}))
        return {m["role"]: m["vertices"] for m in result}

    def check_mesh(self, mesh):
        self.assertTrue(mesh["material"])
        self.assertTrue(mesh["review_required"])
        vertices = mesh["vertices"]
        edges = Counter()
        for face in mesh["triangles"]:
            self.assertEqual(len(set(face)), 3)
            for i, j in zip(face, face[1:]+face[:1]):
                self.assertTrue(0 <= i < len(vertices))
                edges[i, j] += 1
            a, b, c = [vertices[i] for i in face]
            u = [p-q for p, q in zip(b, a)]
            v = [p-q for p, q in zip(c, a)]
            normal = [u[i-2]*v[i-1] - u[i-1]*v[i-2] for i in range(3)]
            self.assertGreater(math.hypot(*normal), 1e-6)
            # The centre of each convex member must lie behind every face.
            base = face[0]//8*8
            centre = [sum(axis)/8 for axis in zip(*vertices[base:base+8])]
            self.assertGreater(sum(n*(p-q) for n, p, q in zip(normal, a, centre)), 0)
        for (i, j), count in edges.items():
            self.assertEqual(count, 1)
            self.assertEqual(edges[j, i], count)

    def test_all_forms_closed_finite_deterministic(self):
        self.site.pop("kind")
        for form in ("girder", "slab", "culvert", "truss"):
            with self.subTest(form=form):
                self.row.update(form=form, bearing_deg=312.6, skew_deg=-27)
                before = copy.deepcopy((self.atlas, [self.row]))
                meshes = structures.build(self.atlas, [self.row])
                self.assertTrue(meshes)
                self.assertEqual(before, (self.atlas, [self.row]))
                self.assertEqual(meshes, structures.build(*before))
                json.dumps(meshes, allow_nan=False)
                for mesh in meshes:
                    self.check_mesh(mesh)

    def test_unity_axes_and_surfaces(self):
        parts = self.parts()
        x, y, z = zip(*parts["deck"])
        self.assertAlmostEqual(max(x)-min(x), 11)
        self.assertAlmostEqual(max(z)-min(z), 8)
        self.assertAlmostEqual(sum(z)/8, -1471.72)
        self.assertEqual(max(y), -41)
        self.assertEqual(min(y), max(p[1] for p in parts["slab"]))
        self.assertNotIn("pier", parts)
        self.row.update(bearing_deg=0, pier_stations_m=[-2, 2])
        parts = self.parts()
        self.assertEqual(len(parts["pier"]), 32)
        self.assertAlmostEqual(parts["deck"][4][2]-parts["deck"][0][2], 11)

    def test_culvert_has_through_opening_even_at_portals(self):
        self.site.update(kind="Culvert (includes frame culverts)", category="Bridge (NBI)")
        self.assertFalse(self.parts())
        self.row.update(form="culvert", span_m=1.5, clear_height_m=1.2)
        parts = self.parts()
        self.assertNotIn("deck", parts)
        roof = min(p[1] for p in parts["culvert_roof"])
        floor = max(p[1] for p in parts["culvert_invert"])
        self.assertAlmostEqual(roof-floor, 1.2)
        for points in parts.values():
            for i in range(0, len(points), 8):
                xs, ys, _ = zip(*points[i:i+8])
                if max(ys) > floor and min(ys) < roof:
                    self.assertTrue(min(xs) > 1652.52+.5 or max(xs) < 1652.52-.5)

    def test_deck_truss_below_deck(self):
        self.site.update(kind="Truss - Deck")
        self.row.update(form="truss", span_m=33.8)
        parts = self.parts()
        self.assertGreater(len(parts["truss_web"]), 32)
        for role in ("truss_web", "truss_chord", "floorbeam"):
            self.assertLessEqual(max(p[1] for p in parts[role]), -41.2)

    def test_ambiguous_and_non_inventory(self):
        for other in ("ready", "protect", "review"):
            self.assertFalse(structures.build(self.atlas, [self.row, dict(self.row, status=other)]))
        self.assertFalse(structures.build({"candidates": [self.site]}, [self.row]))
        self.atlas["structures"].append(self.site)
        self.assertFalse(self.parts())

    def test_invalid_or_unverified(self):
        for key, value in (("status", "protect"), ("status", "review"), ("protected", True),
                           ("form", "unknown"), ("road_index", None), ("road_index", 899),
                           ("span_m", None), ("span_m", 0), ("bearing_deg", math.nan),
                           ("deck_y", math.inf), ("deck_width_m", -2),
                           ("pier_stations_m", [1, 1]), ("skew_deg", 90)):
            with self.subTest(key=key, value=value):
                self.assertFalse(structures.build(self.atlas, [dict(self.row, **{key: value})]))
        self.site["protected"] = True
        self.assertFalse(self.parts())

    def test_width_interpolation_and_distance_limit(self):
        line = [0, 0, 0, 0, 0, 20]
        project = structures._project
        self.assertEqual(project(2, 5, 0, -1, line, [6, 6, 10]), (0, 5, 7))
        self.assertIsNone(project(11, 5, 0, 1, line, []))
        self.assertIsNone(project(2, 5, 1, 0, line, []))

    def test_alignment_and_grade(self):
        self.site["roads"][0][1] = self.row["road_index"] = 0
        self.atlas["roads"] = [["Pelham Road", 3, [1640, 1476, 1680, 1476]]]
        self.row.pop("deck_y")
        self.assertFalse(self.parts())
        self.atlas["streams"] = [dict(survey=[
            [1652, 1476, -42, -41, -43, -42, -42],
            [1652, 1491, -30, -30, -30, -30, -30]])]
        deck = self.parts()["deck"]
        self.assertEqual(sum(p[2] for p in deck)/8, -1476)
        self.assertEqual(max(p[1] for p in deck), -41)
        self.row["bearing_deg"] = 0
        self.assertFalse(self.parts())
        self.row["bearing_deg"] = 90
        self.site["category"] = "Bikeway"
        self.assertFalse(self.parts())

    @unittest.skipUnless(ATLAS.is_file(), "atlas packet unavailable")
    def test_packet(self):
        atlas = json.loads(ATLAS.read_text(encoding="utf8"))
        # Synthetic spatial decisions for geometry testing only.
        records = [dict(self.row, deck_y=None, deck_width_m=None, bearing_deg=93.38),
                   dict(self.row, id="A08009", road_index=3886, form="culvert",
                        span_m=3.7, bearing_deg=170.98, deck_y=None),
                   dict(self.row, id="A08005", road_index=1837, form="girder",
                        span_m=20.7, bearing_deg=321.08, deck_y=None),
                   dict(self.row, id="A08008", road_index=2205, status="protect"),
                   dict(self.row, id="A08031", form="truss", status="protect")]
        meshes = structures.build(atlas, records)
        self.assertEqual({m["id"] for m in meshes}, {"A08006", "A08009", "A08005"})
        for mesh in meshes:
            self.check_mesh(mesh)


if __name__ == "__main__":
    unittest.main()
