"""Run beside pack.py with the geo Python. Use ARCADE_PACK for the mixed sample pack test."""
import json
import os
from pathlib import Path
import struct
import unittest
import zlib

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import pack


class ArcadeAccess(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(pack.G) / 'records/buildings.json'
        row = next(r for r in json.loads(path.read_text()) if r['id'] == 'toa-10185')
        cls.meta = dict(row, style='Triangle Street shops')
        cls.origin = np.asarray(row['origin'])
        cls.ring = np.asarray(row['ring'])
        axis = cls.ring[4] - cls.ring[3]
        x, y = axis / np.linalg.norm(axis)
        cls.axes = np.array([[x, y], [-y, x]])

    def test_unrelated_and_generated_models(self):
        self.assertEqual(pack.arcade_solids(dict(self.meta, id='other')), [])
        self.assertEqual(pack.arcade_solids(dict(self.meta, style='shell')), [])
        self.assertEqual(pack.collision_directory([]), b'')
        with self.assertRaises(ValueError):
            pack.arcade_solids(dict(self.meta, ring=self.ring[::-1]))

    def check_access(self, parts):
        self.assertEqual(len(parts), 7)
        polygons = [Polygon(((p-self.origin) * [1, -1] - self.ring[3]) @ self.axes.T) for p in parts]
        self.assertTrue(all(p.is_valid for p in polygons))
        occupied = unary_union(polygons)
        survey = Polygon((self.ring-self.ring[3]) @ self.axes.T)
        for x in (1.76, 10.09, 24.21):
            path = LineString([(x, -2.75), (x, 2.76)])
            self.assertTrue(path.intersects(survey))
            self.assertGreater(path.distance(occupied), .35)
            self.assertTrue(polygons[0].contains(Point(x, 3.44)))
        self.assertGreater(LineString([(1.7, 1.4), (24.2, 1.4)]).distance(occupied), .35)
        self.assertGreater(LineString([(34.4, 6), (34.4, 18)]).distance(occupied), 1.0)
        for y in (9.99, 13.46):
            self.assertTrue(occupied.contains(Point(36.3, y)))
        for x in (-.4, 5.7, 13.8, 20.6):
            self.assertTrue(occupied.contains(Point(x, -1)))

    def test_pedestrian_and_drive_paths(self):
        parts = pack.arcade_solids(self.meta)
        self.assertEqual([low for low, _ in parts], [False]*3 + [True]*4)
        self.check_access([poly for _, poly in parts])

    @unittest.skipUnless(os.environ.get('ARCADE_PACK'), 'pass a mixed sample fabric.bin via ARCADE_PACK')
    def test_packed_directory(self):
        data = Path(os.environ['ARCADE_PACK']).read_bytes()
        magic, version, colours = struct.unpack_from('<4sII', data)
        self.assertEqual((magic, version), (b'FAB1', 1))
        cursor = 12 + 3*colours
        slots = data[cursor]
        cursor += 1
        for _ in range(slots):
            cursor += 5 + data[cursor]
        cursor += 96
        nb, nc, size, raw = struct.unpack_from('<IIII', data, cursor)
        self.assertGreater(nb, 1)
        cursor += 16
        directory = zlib.decompress(data[cursor:cursor+size], -15)
        self.assertEqual(len(directory), raw)
        pos = 0
        records = []
        for _ in range(nb):
            east, south, n = struct.unpack_from('<ffH', directory, pos)
            pos += 10
            ring = np.frombuffer(directory, '<f4', n*2, pos).reshape(-1, 2)
            pos += 8*n
            count = directory[pos]
            pos += 1
            anchors = np.frombuffer(directory, '<f4', count*2, pos).reshape(-1, 2)
            pos += 8*count
            records.append(([east, south], ring, anchors))
        cell = struct.Struct('<hhIHIIIIII')
        for _ in range(nc):
            fields = cell.unpack_from(directory, pos)
            pos += cell.size
            for i in (4, 7):
                offset, size, length = fields[i:i+3]
                self.assertEqual(len(zlib.decompress(data[offset:offset+size], -15)), length)
        tag, count, index, parts = struct.unpack_from('<4sIIB', directory, pos)
        pos += 13
        self.assertEqual((tag, count, parts), (b'COL1', 1, 7))
        origin, ring, anchors = records[index]
        np.testing.assert_allclose(origin, self.origin, atol=.001)
        np.testing.assert_allclose(ring, self.ring * [1, -1], atol=.001)
        np.testing.assert_allclose(anchors, self.meta['game'], atol=.001)
        shapes = []
        for i in range(parts):
            low, n = struct.unpack_from('<BH', directory, pos)
            pos += 3
            self.assertEqual(low, int(i >= 3))
            shapes.append(np.frombuffer(directory, '<f4', n*2, pos).reshape(-1, 2))
            pos += 8*n
        self.assertEqual(pos, len(directory))
        self.check_access(shapes)


if __name__ == '__main__':
    unittest.main()
