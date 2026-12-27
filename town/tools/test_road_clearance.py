"""Run directly from the repository root."""
import unittest

import check_road_clearance as audit


class Clearance(unittest.TestCase):
    def test_offset_support(self):
        model = {'solid': [[-2, -1, 0, 1]]}
        shape = audit.footprint(['bar', 10, 20, 90, 0, 2], model)
        self.assertEqual(shape.bounds, (8, 22, 10, 24))

    def test_gap_between_parts(self):
        model = {'solid': [[-3, -2, -1, 1], [2, 3, -1, 1]]}
        shape = audit.footprint(['gate', 0, 0, 0, 0, 1], model)
        self.assertEqual(shape.distance(audit.shp.Point(0, 0)), 2)

    def test_unknown_format(self):
        with self.assertRaises(ValueError):
            list(audit.tracks(bytes(16)))


if __name__ == '__main__':
    unittest.main()
