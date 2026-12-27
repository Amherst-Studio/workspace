"""Regression for the western South Amherst roundabout. Run beside pack.py."""
import json
from pathlib import Path
import tempfile
import unittest

import pack


class Roundabout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        records = json.loads((Path(pack.G) / 'records/buildings.json').read_text())
        cls.island = next(r for r in records if r['id'] == 'toa-309')

    def blocked(self, *records):
        # Nearest segment in the Sprint 33 routes. 5.56 m from the old ring,
        # beyond the normal 4 m road exclusion for a street of this type.
        road = [0, 2, [-1021.8, 7888.8, -1025.4, 7885.4]]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'routes.bin'
            path.write_text(json.dumps({'roads': [road]}))
            return pack.on_road(records, path)

    def test_island_and_normal_road_gate(self):
        lane = dict(self.island, id='on-lane', origin=[-1021.8, 7888.8])
        beside = dict(self.island, id='beside')
        self.assertEqual(self.blocked(self.island, lane, beside), {'toa-309', 'on-lane'})

    def test_changed_record_is_not_an_island_exception(self):
        for changes in (dict(origin=[-1045, 7900]), dict(ring=self.island['ring'][:3]),
                        dict(game=[self.island['origin']]), dict(protected='protected')):
            with self.subTest(changes=changes):
                self.assertEqual(self.blocked(dict(self.island, **changes)), set())


if __name__ == '__main__':
    unittest.main()
