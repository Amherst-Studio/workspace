"""Run with ./run.sh py engine/test_garage_sites.py in town/geo."""
import json
from pathlib import Path
import struct
import unittest
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
import pack
from garage_sites import SITES

# Unity X and map south, yaw clockwise from Unity +Z, passable width.
LANES = {
    'toa-16729': [(-1704.9125, 2676.3437, 171.7038, 3.10)],
    'toa-16749': [(-1697.7696, 2621.3979, 171.7292, 3.62),
                  (-1693.2273, 2620.7376, 171.7292, 3.68)],
    'toa-16737': [(-1662.1326, 2646.5136, 147.4645, 2.90),
                  (-1658.4729, 2644.1806, 147.4641, 2.90)],
    'ma-109205_899483': [(-7152.1448, 5490.3786, 256.8215, 3.42)],
}


class ServiceSites(unittest.TestCase):
    def test_models_and_clearances(self):
        geo = Path(pack.G)
        records = {r['id']: r for r in json.loads((geo/'records/buildings.json').read_text())}
        for key in SITES:
            with self.subTest(key=key):
                meta, lods = pack.load(str(geo/'out/landmarks'/f'{key}.npz'))
                self.assertFalse(records[key]['protected'])
                self.assertEqual(records[key]['ring'], meta['ring'])
                self.assertEqual(meta['pieces'], [])
                self.assertEqual(len(lods), 2)
                self.assertLessEqual(len(lods[0]['pos']), 3*24000)
                self.assertLessEqual(len(lods[1]['pos']), 3*2500)
                parts = pack.arcade_solids(meta)
                if key not in LANES:
                    self.assertFalse(parts)
                    continue
                # Check float32 world positions after packing, including both portal lips.
                blob = pack.collision_directory([(0, parts)])
                tag, rows, index, n = struct.unpack_from('<4sIIB', blob)
                self.assertEqual((tag, rows, index, n), (b'COL1', 1, 0, len(LANES[key])+1))
                ring = Polygon(np.asarray(meta['ring'])*[1, -1]+meta['origin'])
                offset, walls = 13, []
                for _ in range(n):
                    low, count = struct.unpack_from('<BH', blob, offset)
                    self.assertFalse(low)
                    offset += 3
                    poly = Polygon(np.frombuffer(blob, '<f4', count*2, offset).reshape(-1, 2))
                    offset += 8*count
                    self.assertTrue(poly.is_valid and ring.buffer(.01).covers(poly))
                    walls.append(poly)
                self.assertEqual(offset, len(blob))
                solid = unary_union(walls)
                for x, south, yaw, width in LANES[key]:
                    axis = np.radians(yaw)
                    reach = np.array([np.sin(axis), -np.cos(axis)])*30
                    strip = LineString([[x, south]-reach, [x, south]+reach]).buffer(width/2, cap_style='flat')
                    self.assertTrue(ring.intersects(strip))
                    self.assertFalse(solid.intersects(strip))
                if key == 'toa-16749':
                    # Two unverified openings on the west side are shuttered.
                    from shapely.geometry import Point
                    for x, y in [(-1711.92, 2623.45), (-1707.45, 2622.81)]:
                        self.assertTrue(solid.contains(Point(x, y)))


if __name__ == '__main__':
    unittest.main()
