"""Run with python3 town/tools/test_world_routes.py."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from world_routes import HEADER, check, classify, plan, reconcile


LEG = 'travel=2.990 side=0.001 step=0.02 reset=0 blocked=0'
DRIVE = 'travel=3.02 length=3 side=.2 impacts=0 loss=.4 contact=none rules=0 air=0 start=.01'


class WorldRoutes(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root/'plan'
        (self.root/'routes.bin').write_text(json.dumps({'roads': [['', 1, [0, 0, 37, 0, 37, .2]]]}))
        (self.root/'lake').mkdir()
        (self.root/'lake'/'places.json').write_text(json.dumps({'roads': [['', 3, 0, [0, 0, 0, 4]]]}))
        (self.root/'rural.json').write_text(json.dumps({'tracks': [[0, 0, 3, 0]]}))

    def test_buried_service_road_is_not_a_surface_drive(self):
        roads = [['',0,[0,0,48,0]],['',1,[0,0,0,5]]]
        (self.root/'routes.bin').write_text(json.dumps({'roads':roads}))
        (self.root/'overpasses.bin').write_text(json.dumps({'buried':[0]}))
        summary = plan(self.root,self.out)
        self.assertEqual(summary['buried'],[0])
        with (self.out/'road-drive-00000.csv').open() as f:
            names = [r['name'] for r in csv.DictReader(f)]
        self.assertEqual(names,['road1_0_1A','road1_0_1B','road2_0_1A','road2_0_1B'])
        self.assertEqual(summary['directions']['farm-drive'],2)

    def test_invalid_buried_id_cannot_mask_a_drive(self):
        for bad in ([1],[-1],[True],[0],None):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                (self.root/'overpasses.bin').write_text(json.dumps({'buried':bad}))
                plan(self.root,self.out)

    def test_geometry_and_coverage(self):
        crossings = self.root/'terrain.csv'
        crossings.write_text(','.join(HEADER)+'\nc7E,0,0,3,0,2,60,14,0,crossing,0\n')
        summary = plan(self.root, self.out, pairs=1, crossings=crossings)
        self.assertEqual(summary['directions'], {'road-drive': 6, 'farm-walk': 2,
                                                  'farm-drive': 2, 'terrain-walk': 2})
        self.assertEqual(summary['shortLinks'], 1)
        for batch in self.out.glob('road-drive*.csv'):
            with batch.open() as f:
                a, b = csv.DictReader(f)
            self.assertEqual(a['mode'], 'coast')
            self.assertEqual((a['eyeX'], a['eyeZ']), (b['aimX'], b['aimZ']))
            self.assertEqual((b['eyeX'], b['eyeZ']), (a['aimX'], a['aimZ']))
        self.assertIn('road1_', (self.out/'road-drive-00002.csv').read_text())
        self.assertEqual(check(self.out, self.root, self.root/'report.csv'), {'missing': 12})

    def test_plan_preserves_road_vertex_between_edges(self):
        vertex = 37.0004
        roads = [['', 1, [0, 0, vertex, 0, 40, 0]]]
        (self.root/'routes.bin').write_text(json.dumps({'roads': roads}))

        plan(self.root, self.out)
        with (self.out/'road-drive-00000.csv').open() as f:
            rows = {row['name']: row for row in csv.DictReader(f)}
        self.assertEqual(float(rows['road0_0_2A']['aimX']), vertex)
        self.assertEqual(rows['road0_0_2A']['aimX'], rows['road0_1_1A']['eyeX'])

    def test_partial_logs(self):
        plan(self.root, self.out)
        log = self.root/'farm-walk-00000.log'
        log.write_text(f'AMHERST terrain leg farm0_0_1 1 {LEG}\n')
        self.assertEqual(check(self.out, self.root, self.root/'partial.csv'),
                         {'incomplete': 1, 'missing': 9})
        with log.open('a') as f:
            f.write(f'AMHERST terrain leg farm0_0_1 -1 {LEG}\nAMHERST terrain survey recorded 1 segments\n')
        self.assertEqual(check(self.out, self.root, self.root/'results.csv'), {'clear': 2, 'missing': 8})

    def test_detect_changed_batch(self):
        plan(self.root, self.out)
        (self.out/'road-drive-00000.csv').write_text('')
        with self.assertRaisesRegex(ValueError, 'changed batch'):
            check(self.out, self.root, self.root/'results.csv')

    def test_duplicate_results(self):
        row = dict(name='x', mode='coast', eyeX=0, eyeZ=0, aimX=3, aimZ=0)
        lines = [f'AMHERST terrain coast x {DRIVE}', 'AMHERST terrain survey recorded 1 segments']
        self.assertEqual(list(reconcile([row], lines)), [('x', '', 'clear')])
        with self.assertRaisesRegex(ValueError, 'duplicate probe'):
            list(reconcile([row], lines*2))

    def test_invalid_metadata_and_truncated_records(self):
        row = dict(name='x', mode='coast', eyeX=0, eyeZ=0, aimX=3, aimZ=0)
        for rows in ([row, row], [dict(row, mode='unknown')], [dict(row, aimX='nan')]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                list(reconcile(rows, []))

        with self.assertRaisesRegex(ValueError, 'duplicate probe field'):
            list(reconcile([row], [f'AMHERST terrain coast x {DRIVE} travel=0']))

        rows = [row, dict(row, name='y'), dict(row, name='z')]
        lines = [f'AMHERST terrain coast x {DRIVE}', 'AMHERST terrain coast y trav']
        for tail in ('AMHERST terrain coast', 'AMHERST terrain survey recorded 3 segments'):
            with self.subTest(tail=tail):
                self.assertEqual(list(reconcile(rows, [*lines, tail])),
                                 [('x', '', 'incomplete'), ('y', '', 'invalid'), ('z', '', 'missing')])

    def test_outcomes(self):
        for raw, mode, changes, expected in (
            (LEG, 'crossing', {'reset': 1}, 'reset'),
            (LEG, 'crossing', {'blocked': 1}, 'clear'),
            (LEG, 'crossing', {'travel': 1, 'blocked': 1}, 'blocked'),
            (LEG, 'crossing', {'travel': 1}, 'short'),
            (DRIVE, 'coast', {'travel': 1}, 'short'),
            (DRIVE, 'coast', {'side': 2}, 'deviation'),
            (DRIVE, 'coast', {'travel': 'nan'}, 'invalid'),
            (DRIVE, 'coast', {'length': 9}, 'misplaced'),
            (DRIVE, 'coast', {'impacts': 1}, 'impact'),
        ):
            data = dict(field.split('=') for field in raw.split())
            self.assertEqual(classify(mode, 3, {**data, **changes}), expected)
        self.assertEqual(classify('coast', 3, {}), 'invalid')


if __name__ == '__main__':
    unittest.main()
