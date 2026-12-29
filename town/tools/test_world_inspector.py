import io
import struct
import unittest
from unittest.mock import Mock
import zlib

import numpy as np

from world_inspector import buildings, screen, mesh_min, pack, grid, sample_grade, support


class WorldInspectorTests(unittest.TestCase):
    def test_support_uses_the_mesh_diagonal_and_includes_borders(self):
        origin = np.array([grid.WEST,grid.NORTH])
        points = origin+np.array([[1,1],[2,2],[3,3],[3,0]])
        # The SW diagonal separates the flat triangle from the sloping half.
        field = np.array([[0,0],[0,9]])
        np.testing.assert_allclose(sample_grade(field,points), [0,3,9,0])
        self.assertIsNone(sample_grade(field,points-4))

    def test_slope_support_uses_cell_center_north_axis_and_datum_cap(self):
        field = 3*np.indices((49,49)).sum(axis=0)
        center = np.array([grid.WEST+72,grid.NORTH+72])
        ring = center + [[-3,-3],[-3,3],[3,3],[3,-3]]
        vertices = np.array([[0,.5,3],[-3,1,3],[0,6,0]])
        self.assertEqual(support(field,center+1,ring,vertices),(3,-1.15,1))
        self.assertEqual(support(field*0,center,ring,vertices),(3,.5,0))
        self.assertEqual(support(field,center,ring,vertices+200),('outside_survey','',''))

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

    def test_small_duplicate_footprints(self):
        ring = (0,0,.5,0,.5,.5,0,.5)
        records = b''.join(struct.pack('<ffH8fB', x,0,4,*ring,0) for x in (0,0,.25))
        mesh = struct.pack('<fBI',.125,0,0)
        blob = zlib.compress(mesh,wbits=-15)
        cell = pack.CELL.pack(0,0,0,3,*([512,len(blob),len(mesh)]*2))
        directory = records+cell
        data = zlib.compress(directory,wbits=-15)
        header = struct.pack('<4sIIB',b'FAB1',1,0,0)+bytes(96)
        header += struct.pack('<IIII',3,1,len(data),len(directory))+data
        stream = Mock()
        stream.open.return_value = io.BytesIO(header.ljust(512,b'\0')+blob)

        rows = []
        self.assertEqual(buildings(stream,rows.append),3)
        overlaps = [row for row in rows if row[2] == 'footprint_overlap_m2']
        self.assertEqual(overlaps,[(0,1,'footprint_overlap_m2',.25)])

    def test_diagonal_seam_owned_by_emitted_start_node(self):
        raw = np.zeros((3, 5))
        after = raw.copy()
        after[0, 2], after[1, 1] = 1.5, -1.5
        rows = []
        counts = screen(raw, raw, after, rows.append, 2)
        self.assertEqual(rows, [(2, 0, 'SW', 0, 3, 1)])
        np.testing.assert_array_equal(counts, [[[0, 0, 0], [1, 1, 1]]])

    def test_rejects_nonfinite_height_before_emitting(self):
        raw = np.zeros((5, 5))
        for index in range(3):
            for invalid in (np.nan, np.inf, -np.inf):
                with self.subTest(field=index, height=invalid):
                    fields = [raw.copy() for _ in range(3)]
                    fields[2][0, 0] = 3
                    fields[index][-1, -1] = invalid
                    rows = []
                    with self.assertRaisesRegex(ValueError, 'Nonfinite terrain height'):
                        screen(*fields, rows.append, 2)
                    self.assertEqual(rows, [])

    def test_unused_vertices_do_not_hide_a_floating_shell(self):
        head = struct.pack('<fB',.125,1)+pack.SUB.pack(0,1,4,3)
        xyz = struct.pack('<12h',0,-12,0, 0,4,0, 1,5,0, 0,6,1)
        blob = head+pack.RUN.pack(0,4,3)+xyz+bytes(36)+struct.pack('<3HI',1,2,3,0)
        self.assertEqual(mesh_min(blob,1)[0],.5)
        runs = {0: []}
        mesh_min(blob,1,runs)
        np.testing.assert_array_equal(runs[0][0][:,1],[.5,.625,.75])
        with self.assertRaisesRegex(ValueError, 'Unexpected bytes'):
            mesh_min(blob+b'x',1)

    def test_vertical_axis_and_ownership(self):
        head = struct.pack('<fB',.125,1)+pack.SUB.pack(0,1,3,3)
        xyz = struct.pack('<9h',-6,5,2,2,4,-6,2,11,1)
        blob = head+pack.RUN.pack(0,3,3)+xyz+bytes(27)+struct.pack('<3HI',0,1,2,0)
        self.assertEqual(mesh_min(blob,1)[0],.5)
        with self.assertRaises(ValueError):
            mesh_min(blob,0)
        with self.assertRaises(ValueError):
            mesh_min(blob[:-1],1)


    def test_indices_must_stay_within_their_run(self):
        head = struct.pack('<fB',.125,1)+pack.SUB.pack(0,2,6,6)
        runs = pack.RUN.pack(0,3,3)+pack.RUN.pack(1,3,3)
        attributes = bytes(15*6)
        indices = struct.pack('<6H',0,1,2,0,1,2)
        tail = struct.pack('<I',0)
        np.testing.assert_array_equal(mesh_min(head+runs+attributes+indices+tail,2),[0,0])
        bad_indices = struct.pack('<6H',0,1,2,0,1,3)
        with self.assertRaisesRegex(ValueError,'Invalid shell index'):
            mesh_min(head+runs+attributes+bad_indices+tail,2)

if __name__ == '__main__':
    unittest.main()
