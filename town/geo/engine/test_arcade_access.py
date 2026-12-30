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
        sites = {r['id']: r for r in json.loads(path.read_text()) if r['id'] in ('toa-10185', 'toa-10118', 'ma-108133_899096', 'ma-110598_899371')}
        row = sites['toa-10185']
        cls.field = dict(sites['ma-110598_899371'], kind='landmark', style='maple_field_store')
        cls.office = dict(sites['toa-10118'], style='Triangle Street brick offices')
        cls.sheds = dict(sites['ma-108133_899096'], style='parallel_boat_sheds')
        cls.meta = dict(row, style='Triangle Street shops')
        cls.origin = np.asarray(row['origin'])
        cls.ring = np.asarray(row['ring'])
        axis = cls.ring[4] - cls.ring[3]
        x, y = axis / np.linalg.norm(axis)
        cls.axes = np.array([[x, y], [-y, x]])

    def test_unrelated_and_generated_models(self):
        self.assertEqual(pack.arcade_solids(dict(self.meta, id='other')), [])
        self.assertEqual(pack.arcade_solids(dict(self.meta, style='shell')), [])
        self.assertEqual(pack.arcade_solids(dict(self.office, style='shell')), [])
        self.assertEqual(pack.collision_directory([]), b'')
        with self.assertRaises(ValueError):
            pack.arcade_solids(dict(self.meta, ring=self.ring[::-1]))
        with self.assertRaises(ValueError):
            pack.arcade_solids(dict(self.office, ring=self.office['ring'][::-1]))

    def check_field(self, parts):
        self.assertEqual(len(parts), 1)
        wall = parts[0] - self.field['origin']
        c, s = np.cos(.013), np.sin(.013)
        local = wall @ [[c, -s], [-s, -c]]
        shape = Polygon(local)
        self.assertTrue(shape.is_valid)
        self.assertEqual(local.shape, (6, 2))
        np.testing.assert_allclose(local[[0, 3, 4, 5], 1], 4.63, atol=.001, rtol=0)
        frontage = np.asarray(self.field['ring'])[[3, 0]] @ [c, s]
        np.testing.assert_allclose(local[4:, 0], frontage, atol=.001, rtol=0)
        # Bound the side vents and rear windows without blocking the path around them.
        for side in (-1, 1):
            for y in (-2.6, 1.8, 2.95):
                self.assertTrue(shape.contains(Point(side * 9.83, y)))
            self.assertGreater(LineString([(side * 10.10, -5), (side * 10.10, 5)]).distance(shape), .24)
        for x in (-8, -5.5, -3, .2, 4.4, 6.5, 8.6):
            self.assertTrue(shape.contains(Point(x, -4.53)))
        self.assertGreater(LineString([(-10, -4.81), (10, -4.81)]).distance(shape), .24)
        for x in (-7.9, -4.5, 1.7, 4.9, 8):
            self.assertTrue(shape.contains(Point(x, 4.61)))
            approach = LineString([(x, 4.88), (x, 10.81)])
            self.assertGreater(approach.distance(shape), .24)

    def test_field_store(self):
        parts = pack.arcade_solids(self.field)
        self.assertEqual([low for low, _ in parts], [False])
        self.check_field([poly for _, poly in parts])
        self.assertEqual(pack.arcade_solids(dict(self.field, style='shell')), [])
        self.assertEqual(pack.arcade_solids(dict(self.field, id='other')), [])
        for change in (dict(ring=self.field['ring'][::-1]), dict(origin=[0, 0]), dict(kind='shell')):
            with self.assertRaises(ValueError):
                pack.arcade_solids(dict(self.field, **change))

    def check_sheds(self, parts):
        theta = np.radians(32)
        c, s = np.cos(theta), np.sin(theta)
        local = np.array([[c, -s], [-s, -c]])
        survey = Polygon((np.asarray(self.sheds['ring'])*[1, -1]) @ local)
        walls = [Polygon((p-self.sheds['origin']) @ local) for p in parts]
        self.assertTrue(all(p.is_valid for p in walls))
        # The mapped outline spans both ends of the lane. Exit around the east annex.
        path = LineString([(-17, 1.04), (5, 1.04), (16, 2.24), (19, 2.58)])
        self.assertTrue(survey.boundary.crosses(path))
        occupied = unary_union(walls)
        self.assertGreater(path.distance(occupied), 1.40)
        self.assertLess(LineString([(-17, 1.04), (19, 1.04)]).distance(occupied), 1)
        # Test a 4.7 x 2 m vehicle at 5 cm intervals. Ease into the bend over 4 m.
        corners = np.array([[-2.35, -1], [2.35, -1], [2.35, 1], [-2.35, 1]])
        for x in np.linspace(-16, 19, 701):
            t = min(4., max(0., x-3))
            y = 1.04 + .109 * (t*t/8 + max(0., x-7))
            angle = np.arctan(.109*t/4)
            c, s = np.cos(angle), np.sin(angle)
            car = Polygon(corners @ [[c, s], [-s, c]] + [x, y])
            self.assertGreater(car.distance(occupied), .4, x)
        for point in [(0, 4), (0, -2), (-13.5, 11), (14.5, -4), (11.9, -10.8),
                      (-13.30, 3.58), (-13.52, -6.14), (-13.52, -10.94)]:
            self.assertTrue(occupied.contains(Point(point)))

    def test_boat_sheds(self):
        self.assertEqual(pack.arcade_solids(dict(self.sheds, style='shell')), [])
        with self.assertRaises(ValueError):
            pack.arcade_solids(dict(self.sheds, ring=self.sheds['ring'][::-1]))
        parts = pack.arcade_solids(self.sheds)
        self.assertEqual([low for low, _ in parts], [False]*2 + [True]*3)
        self.check_sheds([poly for _, poly in parts])

    def check_gallery(self, parts):
        self.assertEqual(len(parts), 15)
        ring = np.asarray(self.office['ring'])
        axis = ring[11] - ring[10]
        x, y = axis / np.linalg.norm(axis)
        axes = np.array([[x, y], [-y, x]])
        survey = Polygon((ring-ring[10]) @ axes.T)
        polys = [Polygon(((p-self.office['origin'])*[1, -1]-ring[10]) @ axes.T) for p in parts]
        self.assertTrue(all(p.is_valid and p.within(survey.buffer(3)) for p in polys))
        occupied = unary_union(polys)
        # Sweep a pedestrian from the car park to all four rear doors and around the return.
        for u in (2, 8.3, 12.4, 18.52):
            path = LineString([(u, 10), (u, 7.68)])
            self.assertTrue(path.intersects(survey))
            self.assertGreater(path.distance(occupied), .35)
            self.assertTrue(occupied.contains(Point(u, 7.1)))
        path = LineString([(-.55, 4.5), (-.55, 7.82), (20.9, 7.82), (20.9, 9.5)])
        self.assertGreater(path.distance(occupied), .35)
        for v in (9.11, 11.68):
            self.assertTrue(occupied.contains(Point(20.37, v-.13)))
            self.assertTrue(occupied.contains(Point(20.10, v+.13)))
        # A straight approach hits the first plinth. Enter between the two,
        # then turn toward the return door.
        turn = LineString([(19, 10), (20.9, 10), (20.9, 9.5)])
        self.assertGreater(turn.distance(occupied), .35)
        for u, v in ((21.7, 9.5), (20.9, 14), (20.9, 16.1), (20.23, 9.11),
                     (-1.18, 4.19), (6.94, 8.57), (17.46, 8.57)):
            self.assertTrue(occupied.contains(Point(u, v)))

    def test_ground_gallery(self):
        parts = pack.arcade_solids(self.office)
        self.assertFalse(any(low for low, _ in parts))
        self.check_gallery([poly for _, poly in parts])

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
        self.assertGreater(nb, 2)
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
        tag, count = struct.unpack_from('<4sI', directory, pos)
        pos += 8
        self.assertEqual(tag, b'COL1')
        expected = {7: (self.meta, self.check_access), 15: (self.office, self.check_gallery)}
        if any(np.allclose(pos, self.sheds['origin'], atol=.001, rtol=0) for pos, _, _ in records):
            expected[5] = (self.sheds, self.check_sheds)
        if any(np.allclose(pos, self.field['origin'], atol=.001, rtol=0) for pos, _, _ in records):
            expected[1] = (self.field, self.check_field)
        self.assertEqual(count, len(expected))
        for _ in range(count):
            index, parts = struct.unpack_from('<IB', directory, pos)
            pos += 5
            meta, check = expected.pop(parts)
            origin, ring, anchors = records[index]
            np.testing.assert_allclose(origin, meta['origin'], atol=.001)
            np.testing.assert_allclose(ring, np.asarray(meta['ring']) * [1, -1], atol=.001)
            np.testing.assert_allclose(anchors, meta['game'], atol=.001)
            shapes = []
            for i in range(parts):
                low, n = struct.unpack_from('<BH', directory, pos)
                pos += 3
                self.assertEqual(low, int((parts == 7 and i >= 3) or (parts == 5 and i >= 2)))
                shapes.append(np.frombuffer(directory, '<f4', n*2, pos).reshape(-1, 2))
                pos += 8*n
            check(shapes)
        self.assertEqual(pos, len(directory))


if __name__ == '__main__':
    unittest.main()
