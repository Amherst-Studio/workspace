import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from dirt_probes import export
from world_inspector import grid


def road(*xs):
    return ['road',2,[v for x in xs for v in (grid.WEST+x,grid.NORTH)]]


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


class DirtTests(unittest.TestCase):
    def test_steepest_interior_grade_keeps_pair_and_diversifies_roads(self):
        # Road 1 climbs and descends to its original height within one span.
        field = np.array([[0,.3,.6,1.5,.6,.6]]*2)
        with TemporaryDirectory() as folder:
            out = Path(folder)/'plan'
            count = export([road(0,3),road(6,12,15),road(3,6)], [2,0,1], field, out, 1)
            self.assertEqual(count,3)
            a,b = rows(out/'coast.csv')
            self.assertEqual([a['name'],b['name']],['dirt1_0_1A','dirt1_0_1B'])
            self.assertEqual((a['eyeX'],b['eyeX']),(b['aimX'],a['aimX']))
            self.assertEqual([float(r['peak_grade_pct']) for r in rows(out/'grades.csv')], [10,30,0,10])
            self.assertEqual(len(rows(out/'short.csv')),0)

    def test_outside_and_short_links_do_not_get_clear_grades(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)/'plan'
            self.assertEqual(export([road(0,.4,8)], [0], np.zeros((2,2)), out),0)
            self.assertEqual(rows(out/'grades.csv')[0]['survey'],'outside')
            self.assertEqual(len(rows(out/'short.csv')),1)
            self.assertEqual(rows(out/'coast.csv'),[])

    def test_invalid_indices_and_nonfinite_samples(self):
        with TemporaryDirectory() as folder:
            for ids in ([],[0,0],[-1],[1],[False],[0]):
                with self.subTest(ids=ids), self.assertRaises(ValueError):
                    export([road(0,3)], ids, np.full((2,2),np.nan), Path(folder)/'plan')


if __name__ == '__main__':
    unittest.main()
