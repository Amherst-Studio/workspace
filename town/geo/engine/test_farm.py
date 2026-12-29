"""Run with town/geo/run.sh py town/geo/engine/test_farm.py and restored map assets."""
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

import farm
import farmbuild
import compile as builder
import pavement


class FarmFoundation(unittest.TestCase):
    def test_foundation_reaches_downhill_ground(self):
        mass = dict(ring=[(0, 0), (6, 0), (6, 4), (0, 4)],
                    kind='flat', eave=3., pitch=0., roof=dict(kind='flat'))
        segment = builder.wall_segments([mass])[0]
        terrains = (
            (lambda x, y: 0., -1.5),
            (lambda x, y: -x / 2, -3.),
            (lambda x, y: -3. + abs(x - 3.), -3.),
        )
        for lod in (0, 1):
            for ground, lowest in terrains:
                with self.subTest(lod=lod, lowest=lowest):
                    job = SimpleNamespace(C=builder, g=ground)
                    mesh = farmbuild.Mesh()
                    farmbuild.shell(job, mesh, [mass], [dict(segment, no=0, m=mass)],
                                    ('wood', '#777777'), ('roof_seam', '#555555'),
                                    ('stone', farmbuild.STONE), .2, lod)
                    base = min(mesh.v[i][2] for face, slot, colour, _ in mesh.f
                               if (slot, colour) == ('stone', farmbuild.STONE) for i in face)
                    if lowest == -1.5:
                        self.assertEqual(base, lowest)
                    else:
                        self.assertLess(base, lowest)


class AmherstFarms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records = json.loads((Path(farm.G) / 'records/buildings.json').read_text())
        cls.rows = {r['id']: r for r in records}
        cls.chosen = farm.data()['amherst']['all']

    def test_exclusions(self):
        rec = self.rows['toa-4671']
        roofs = farm.data()['F']
        self.assertEqual(farm.amherst([rec], set(), roofs)['all'], {rec['id']: 'tobacco'})
        self.assertFalse(farm.amherst([rec], {rec['id']}, roofs)['all'])
        for change in (dict(protected=True), dict(style='Farmhouse'), dict(stories=2),
                       dict(kind='house'), dict(use='Single Family Residential'), dict(street=1)):
            self.assertFalse(farm.amherst([dict(rec, **change)], set(), roofs)['all'])
        for change in (dict(confidence=.4), dict(dormers=[1]), dict(kind='flat')):
            evidence = {rec['id']: dict(roofs[rec['id']], **change)}
            self.assertFalse(farm.amherst([rec], set(), evidence)['all'])

    def test_tunnel_needs_aligned_neighbour(self):
        a, b = self.rows['ma-114063_906896'], self.rows['ma-114061_906913']
        self.assertEqual(farm.amherst([a, b], set(), {})['all'], {a['id']: 'greenhouse', b['id']: 'greenhouse'})
        self.assertFalse(farm.amherst([a], set(), {})['all'])
        self.assertFalse(farm.amherst([a, b], {a['id']}, {})['all'])
        self.assertFalse(farm.amherst([a, dict(b, origin=a['origin'])], set(), {})['all'])

    def test_explicit_protected_record_is_not_compiled(self):
        rec = next(row for row in self.rows.values()
                   if row['town'] == 'amherst' and row['protected'])
        with patch.object(builder.period, 'index'), patch.object(builder, 'compile_to') as compile_to:
            self.assertEqual(builder.main([rec['id']]), ([], []))
        compile_to.assert_not_called()

    def check_tunnel(self, mesh, points):
        # A reversed panel or trim disappears in the player's one-sided material.
        faces = points[[face[:3] for face, *_ in mesh.f]]
        normal = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
        area = np.linalg.norm(normal, axis=1)
        self.assertTrue(np.all(area > 1e-6))
        normal /= area[:, None]
        self.assertTrue(np.all(normal[:, 2] >= -1e-6))
        wall = normal[:, 2] < 1e-6
        radial = faces[wall].mean(axis=1)[:, :2] - points[:, :2].mean(axis=0)
        self.assertTrue(np.all((radial * normal[wall, :2]).sum(axis=1) > 0))
        # Limit sunlit values in the shared palette while retaining contrast.
        colours = np.array([list(bytes.fromhex(col[1:])) for _, _, col, _ in mesh.f])
        self.assertLessEqual(colours.max(), 155)
        self.assertGreater(np.ptp(colours.mean(axis=1)), 50)
        self.assertLess(mesh.tris, 2600)

    def test_buildings(self):
        self.assertTrue(self.chosen)
        self.assertEqual(self.chosen, farm.amherst(list(reversed(self.rows.values())),
                                                  farm.data()['own'], farm.data()['F'])['all'])
        for name, kind in sorted(self.chosen.items()):
            with self.subTest(name=name):
                rec = self.rows[name]
                self.assertFalse(rec['protected'])
                self.assertNotIn(name, farm.data()['own'])
                near, far, meta = builder.compile_record(rec)
                self.assertEqual(meta['style'], 'farm_' + kind)
                self.assertEqual(meta['origin'], rec['origin'])
                self.assertEqual(meta['ring'], rec['ring'])
                self.assertFalse(meta['pieces'])
                self.assertGreater(near.tris, far.tris)
                self.assertGreater(far.tris, 0)
                self.assertGreater(pavement.over(rec['origin'], rec['ring']), 1.)
                repeat = builder.compile_record(rec)
                for mesh, again in zip((near, far), repeat[:2]):
                    self.assertEqual(mesh.f, again.f)
                    self.assertTrue(np.array_equal(mesh.v, again.v))
                    points = np.asarray(mesh.v)
                    self.assertTrue(np.isfinite(points).all())
                    if kind == 'greenhouse':
                        self.check_tunnel(mesh, points)
                    # The high hayloft beam projects one metre from the gable.
                    # At ground level even trim must stay within half a metre.
                    delta = sh.distance(sh.Polygon(rec['ring']), sh.points(points[:, :2]))
                    self.assertLess(delta.max(), 1.05)
                    self.assertLess(delta[points[:, 2] <= 2.1].max(), .5)


if __name__ == '__main__':
    unittest.main()
