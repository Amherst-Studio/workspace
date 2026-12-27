"""Run directly from the repository root."""
from contextlib import redirect_stdout
from io import StringIO
import unittest

import numpy as np
import shapely as shp

import check_road_clearance as audit


class Clearance(unittest.TestCase):
    def test_offset_support(self):
        model = {'solid': [[-2, -1, 0, 1]]}
        shape = audit.footprint(['bar', 10, 20, 90, 0, 2], model)
        self.assertEqual(shape.bounds, (8, 22, 10, 24))

    def test_gap_between_parts(self):
        model = {'solid': [[-3, -2, -1, 1], [2, 3, -1, 1]]}
        shape = audit.footprint(['gate', 0, 0, 0, 0, 1], model)
        self.assertEqual(shape.distance(shp.Point(0, 0)), 2)

    def test_tapered_pavement(self):
        points = np.array([[0, 0], [10, 0]])
        strip, = audit.ribbons(points, [4, 8])
        self.assertAlmostEqual(strip.area, 60)
        self.assertFalse(strip.contains(shp.Point(1, 3)))
        self.assertTrue(strip.contains(shp.Point(9, 3)))

    def test_access_and_island_boundaries(self):
        features = [('bed', shp.box(0, 0, 2, 2))]
        shapes = np.array([shp.box(0, 0, 1, 1), shp.box(1, 1, 3, 3), shp.box(2, 0, 3, 1)])
        hits = audit.contacts(features, shapes)
        self.assertEqual(set(hits), {0, 1})
        for i, expected in enumerate(('on-island', 'island-edge')):
            tags = {'island': hits[i]}
            self.assertEqual(audit.classify(1, tags, False, False), expected)
            self.assertEqual(audit.classify(-.01, tags, False, False), 'track-overlap')
            tags['entrance'] = hits[i]
            self.assertEqual(audit.classify(1, tags, False, False), 'access-review')

    def test_grade_uncertainty(self):
        self.assertEqual(audit.classify(-.5, {}, True, False), 'level-review')
        self.assertEqual(audit.classify(-.5, {'grade': 1}, False, False), 'level-review')
        self.assertEqual(audit.classify(-.5, {}, False, True), 'level-review')
        self.assertEqual(audit.classify(0, {'drive': 1}, False, False), 'pavement-only')

    def test_trunk_scale(self):
        self.assertAlmostEqual(audit.trunk_ratio('red_maple_1') * 14.95, .38770, places=4)

    def test_district_snapshot(self):
        # Pin the export for review. A changed bake requires fresh measurements.
        output = StringIO()
        with redirect_stdout(output):
            audit.main([])
        lines = output.getvalue().splitlines()
        measured = {}
        for line in lines:
            if ' gap=' not in line:
                continue
            site, key, model = line.split()[:3]
            gap = float(line.split(' gap=')[1].split()[0])
            if gap < 0 or (site, key) == ('malls', 'p3762'):
                measured[site + '/' + key] = gap
            if site == 'malls' and gap < 0:
                self.assertEqual(model, 'bollard_pipe')
                self.assertIn('cell=2 ', line)
                self.assertIn('width=unknown', line)
            if key == 'p3782' and site == 'malls':
                self.assertIn('track=44627 kind=2 refs=11341,11342', line)
        self.assertEqual(measured, {
            'malls/p2020': -.4957, 'malls/p3762': .7130, 'malls/p3776': -.8196,
            'malls/p3778': -.7480, 'malls/p3779': -.7009, 'malls/p3780': -.6532,
            'malls/p3782': -.7416, 'malls/p3819': -.3813, 'malls/p3824': -.6353,
            'streets/-1_-3/p205': -.0178, 'streets/2_1/p195': -.0806,
            'streets/2_1/p201': -.1588, 'streets/2_2/p830': -.1079,
            'streets/2_3/p101': -.3054,
        })
        self.assertIn('entrance 12206 features 141 footprints', lines)
        self.assertIn('crossing 578 features 69 footprints', lines)

    def test_unknown_format(self):
        with self.assertRaises(ValueError):
            list(audit.tracks(bytes(16)))


if __name__ == '__main__':
    unittest.main()
