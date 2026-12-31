"""Run with ./run.sh py engine/test_mechanic_bays.py in town/geo."""
import json
import sys
import unittest
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon, LineString
from shapely import STRtree

GEO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GEO / 'lib'))
from mechanic_bays import directory, load, DEALER
import places


def outline(r):
    return Polygon(np.array(r['ring'])*[1, -1]+r['origin'])


class Mechanics(unittest.TestCase):
    def test_doors(self):
        folder = GEO / 'out/landmarks'
        records = {r['id']: r for r in json.loads((GEO/'records/buildings.json').read_text())}
        shapes = [outline(r) for r in records.values()]
        buildings = STRtree(shapes)
        roads = json.loads((Path(places.STREAM)/'routes.bin').read_text())['roads']
        streets = STRtree([LineString(np.array(r[2]).reshape(-1, 2)) for r in roads if len(r[2]) >= 4])
        bays = json.loads(directory(folder))['bays']
        self.assertEqual(len({b['id'] for b in bays}), 22)
        self.assertEqual(len({b['shop'] for b in bays}), len(bays))
        for b in bays:
            with self.subTest(shop=b['shop']):
                right = np.array([b['dx'], b['dy']])
                self.assertAlmostEqual(np.linalg.norm(right), 1, places=5)
                inward = np.array([right[1], -right[0]])
                point = np.array([b['x'], b['y']])

                def rect(w, y0, y1):
                    return Polygon([point+right*x+inward*y
                                    for x,y in [(-w,y0),(w,y0),(w,y1),(-w,y1)]])

                self.assertGreaterEqual(b['width'], 3.3)
                self.assertGreaterEqual(b['height'], 3)
                self.assertGreaterEqual(b['depth'], 8.5)
                if b['id'] == DEALER:
                    # The existing dealership has its own showroom and wall geometry in Unity.
                    self.assertTrue(np.allclose(point, [-1635.2, 2731]))
                    continue
                lane = rect(1.42, -b['approach']-2.15, -.025)
                self.assertEqual(len(buildings.query(lane, predicate='intersects')), 0, b['shop'])
                if b['edge'] == -2:
                    annex = rect(4.54, -.38, b['depth']+1.5)
                    self.assertEqual(len(buildings.query(annex, predicate='intersects')), 0)
                    self.assertEqual(len(streets.query(annex, predicate='dwithin', distance=4.4)), 0)
                    continue
                m, _ = load(str(folder / (b['id']+'.npz')))
                if b['id'] in records:
                    self.assertFalse(records[b['id']]['protected'])
                    self.assertEqual(records[b['id']]['ring'], m['ring'])
                wall = outline(m)
                self.assertTrue(wall.covers(rect(b['width']/2, .02, b['depth'])))
                self.assertTrue(wall.difference(rect(b['width']/2, -.2, b['depth'])).is_valid)


if __name__ == '__main__':
    unittest.main()
