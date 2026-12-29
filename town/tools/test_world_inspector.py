import struct
import unittest

import numpy as np

from world_inspector import screen, mesh_min, pack


class WorldInspectorTests(unittest.TestCase):
    def test_steep_neighbour_cannot_hide_new_step(self):
        raw = np.zeros((5,5))
        before = raw.copy()
        before[0,1] = 3
        after = before.copy()
        after[1,0] = 2
        rows = []
        counts = screen(raw,before,after,rows.append,2)
        self.assertIn((0,0,'S',0,2,1),rows)
        self.assertIn((0,0,'E',3,3,0),rows)
        self.assertGreater(counts[0,0,2],0)

    def test_outside_borders_and_seams_counted_once(self):
        raw = np.zeros((5,5))
        after = raw.copy()
        after[2,2] = after[4,4] = 3
        rows = []
        counts = screen(raw,raw,after,rows.append,2)
        self.assertEqual(len(rows),8)
        self.assertEqual(len(set(rows)),8)
        self.assertIn((4,3,'S',0,3,1),rows)
        self.assertIn((3,4,'E',0,3,1),rows)
        self.assertEqual(tuple(counts.sum(axis=(0,1))),(8,8,8))

    def test_diagonal_rise_scaled_by_distance(self):
        raw = np.zeros((3,3))
        for rise, flagged in [(2.82,False),(2.83,True)]:
            after = raw.copy()
            after[1,2],after[2,1] = rise/2,-rise/2
            rows = []
            screen(raw,raw,after,rows.append,2)
            self.assertEqual(bool(rows),flagged)
            if flagged:
                self.assertEqual(rows[0][:3],(2,1,'SW'))

    def test_vertical_axis_and_ownership(self):
        head = struct.pack('<fB',.125,1)+pack.SUB.pack(0,1,3,3)
        xyz = struct.pack('<9h',-6,5,2,2,4,-6,2,11,1)
        blob = head+pack.RUN.pack(0,3,3)+xyz+bytes(33)
        self.assertEqual(mesh_min(blob,1)[0],.5)
        with self.assertRaises(ValueError):
            mesh_min(blob,0)
        with self.assertRaises(ValueError):
            mesh_min(blob[:-1],1)


if __name__ == '__main__':
    unittest.main()
