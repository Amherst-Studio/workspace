"""Run directly from the repository root."""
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

    def test_district_snapshot(self):
        # Select by placement identity and coordinates, never by the observed gaps.
        # Pin all ordered rows too, including flags, trees and non-contacting props.
        # Some moved solids have no remaining contacts, even in --all output.
        tracks = list(audit.tracks((audit.ROOT / 'town/people/out/roads.bin').read_bytes()))
        index = shp.STRtree([t[3] for t in tracks])

        def check_clear(data, i, track, gap):
            row = data['placements'][i]
            shape = audit.footprint(row, data['models'][row[0]])
            self.assertEqual(index.nearest(shape), track)
            self.assertEqual(round(shape.distance(tracks[track][3]) - audit.HALF, 4), gap)

        other = sha256()
        for site, data in audit.districts():
            rows = data['placements']
            payload = json.dumps([site, rows, data.get('trees')], sort_keys=True, separators=(',', ':')).encode()
            if site == 'malls':
                moved = len(rows) == 7269  # 02a10a0b removes four and moves four
                bar = 3761 if moved else 3762
                self.assertEqual(rows[bar][:7], ['clear_bar', -2717.877, 3481.435, 235.2, 0., 1., 827962])
                for old, new, seed, before, after, track, gap in (
                    (3776, 3775, 198516, (-2873.684, 3446.948), (-2870.43, 3446.883), 11343, 2.4139),
                    (3782, 3778, 144516, (-2851.528, 3442.67), (-2855.375, 3446.729), 44627, 4.1034),
                    (3819, 3815, 61790, (-3438.167, 3821.025), (-3436.237, 3821.882), 15978, 1.7189),
                    (3824, 3820, 175587, (-3418.239, 3814.829), (-3421.155, 3817.262), 15978, 1.9494),
                ):
                    row = rows[new if moved else old]
                    xy = after if moved else before
                    self.assertEqual((row[0], row[6], *row[1:3]), ('bollard_pipe', seed, *xy))
                    if moved:
                        check_clear(data, new, track, gap)
                self.assertEqual(sha256(payload).hexdigest(), (
                    '7097583d6a2ad3b5a7f0ed767e462793b85ed4df3e18ff19a24a68d18647da7d',
                    '932728e15fbf5830f38a663e955aa4509553f66f4eecd558bd468d035ee49bcc')[moved])
            elif site == 'streets/2_3':
                setback = rows[101][1:3] == [2069.33, 3753.38]  # 27e53332
                if setback:
                    check_clear(data, 101, 4313, 2.8203)
                xy = [2069.33, 3753.38] if setback else [2066.18, 3753.26]
                self.assertEqual(rows[101][:7], ['mailbox_post', *xy, 268.6, 0., 1., 315676])
                self.assertEqual(sha256(payload).hexdigest(), (
                    'da88ecb558ba5d911da8b3d789cdb3cd8ac57aa7c274c3f0e40a7c5a5395ffda',
                    'bd2cfdcb8e49ee4fad6ad6ae3fe7664405097839729855d523d0176cd6295987')[setback])
            else:
                other.update(payload)
        self.assertEqual(other.hexdigest(), '4cd39e2bd664c05145ab0b3bf04d2be330f4456be5f23927988687ba5c575337')
        output = StringIO()
        with redirect_stdout(output):
            audit.main(['--all'])
        lines = output.getvalue().splitlines()
        measured = {}
        contacts = sha256()
        for line in lines:
            if ' gap=' not in line:
                continue
            fields = line.split()
            site, key, model = fields[:3]
            if any(x.startswith(('entrance=', 'crossing=')) for x in fields):
                tags = [x for x in fields if x.startswith(('track=', 'offset=', 'entrance=', 'crossing='))]
                contacts.update((' '.join([site, key, *tags]) + '\n').encode())
            gap = float(line.split(' gap=')[1].split()[0])
            if gap < 0 or model == 'clear_bar' or (moved and site == 'malls' and key in ('p3775', 'p3778')):
                name = site + '/' + key
                self.assertNotIn(name, measured)
                self.assertIn('offset=+0.000', fields)
                measured[name] = (int(line.split(' track=')[1].split()[0]), gap)
            if site == 'malls' and gap < 0:
                self.assertEqual(model, 'bollard_pipe')
                self.assertIn('cell=2 ', line)
                self.assertIn('width=unknown', line)
            if site == 'malls' and key == ('p3778' if moved else 'p3782'):
                self.assertIn('track=44627 kind=2 refs=11341,11342', line)
        expected = {
            f'malls/p{bar}': (11724, .7130),
            'streets/-1_-3/p205': (11285, -.0178), 'streets/2_1/p195': (2540, -.0806),
            'streets/2_1/p201': (2540, -.1588), 'streets/2_2/p830': (3384, -.1079),
        }
        if moved:
            expected.update({'malls/p3775': (11343, 2.4139), 'malls/p3778': (44627, 4.1034)})
        else:
            expected.update({
                'malls/p2020': (11358, -.4957), 'malls/p3776': (11343, -.8196),
                'malls/p3778': (11343, -.7480), 'malls/p3779': (11343, -.7009),
                'malls/p3780': (11343, -.6532), 'malls/p3782': (44627, -.7416),
                'malls/p3819': (15978, -.3813), 'malls/p3824': (15978, -.6353),
            })
        if not setback:
            expected['streets/2_3/p101'] = (4313, -.3054)
        self.assertEqual(measured, expected)
        self.assertEqual(contacts.hexdigest(), '8c4e1f5a4d16ffb1f4f08bcfc38b5fdd8af116557a5f8f3682db97bec8d39108')
        self.assertIn('entrance 12206 features 141 footprints', lines)
        self.assertIn('crossing 578 features 69 footprints', lines)

    def test_unknown_format(self):
        with self.assertRaises(ValueError):
            list(audit.tracks(bytes(16)))


if __name__ == '__main__':
    unittest.main()
