"""Run directly from the repository root."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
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

    def test_crossing_requires_one_continuous_route(self):
        line = shp.LineString([(0, 0), (10, 0)])
        area = line.buffer(1.5)
        for y, expected in ((.1, True), (-.5, False)):
            obstacles = shp.STRtree([shp.box(4, y, 5, 2)])
            self.assertEqual(audit.passage(area, obstacles, line, 1.5, .65), expected)

    def test_clear_width(self):
        review = audit.decisions()
        layers, axes = defaultdict(list), {}
        objects = list(audit.inventory(layers, axes))
        audit.access(layers, axes)
        after = shp.STRtree([obj[3] for obj in objects])
        before = shp.STRtree([audit.original(obj, review)[3] for obj in objects])
        for name, area in layers['crossing']:
            if len(after.query(area, predicate='intersects')):
                self.assertTrue(audit.passage(area, after, *axes[name], .65), name)
        entrances = dict(layers['entrance'])
        for name in ('apron2193.0', 'apron2264.0', 'apron2362.0'):
            for obstacles, expected in ((before, 2), (after, 1)):
                free = audit.free_space(entrances[name], obstacles, audit.HALF)
                self.assertEqual(len(shp.get_parts(free)), expected, name)

    def test_district_snapshot(self):
        # Preserve ordering, flags, seeds and the full inventory, including non-hits.
        inventory = sha256()
        for site, data in audit.districts():
            rows = data['placements']
            payload = json.dumps([site, rows, data.get('trees')], sort_keys=True, separators=(',', ':'))
            inventory.update(payload.encode())
        self.assertEqual(inventory.hexdigest(),
                         '69027ac22db7622b7e52174794661ab485e0c06756c8222e77dde5505c00c258')
        review = audit.decisions()
        self.assertEqual(Counter(e['layer'] for e in review.values()),
                         dict(track=13, entrance=142, crossing=69, support=1))
        self.assertEqual(sum(e['pr421'] != '-' for e in review.values()), 224)
        for stage, entrances, overlaps in [('before', 142, 13), ('after', 134, 3)]:
            output = StringIO()
            with redirect_stdout(output):
                audit.main(['--all', '--verify'] + (['--before'] if stage == 'before' else []))
            lines = output.getvalue().splitlines()
            self.assertIn(f'{stage} reviewed 225 move 18 stay 207', lines)
            self.assertIn(f'entrance 12206 features {entrances} footprints', lines)
            self.assertIn('crossing 578 features 69 footprints', lines)
            self.assertIn('crossing-node 1367 features 0 footprints', lines)
            results = [line for line in lines if ' gap=' in line]
            self.assertEqual(len(results), 3586)
            self.assertTrue(all(' stay=' in l or ' move=' in l for l in results))
            negative = {'/'.join(l.split()[:2]) for l in results if ' gap=-' in l}
            self.assertEqual(len(negative), overlaps)
            if stage == 'after':
                self.assertEqual(negative, {'streets/2_1/p195', 'streets/2_1/p201', 'streets/2_2/p830'})
            self.assertTrue(any(l.startswith('malls p3782 ') and
                                'track=44627 kind=2 refs=11341,11342' in l for l in results))

    def test_unknown_format(self):
        with self.assertRaises(ValueError):
            list(audit.tracks(bytes(16)))


if __name__ == '__main__':
    unittest.main()
