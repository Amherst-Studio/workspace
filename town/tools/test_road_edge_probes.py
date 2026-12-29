import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from road_edge_probes import close_edges, export


class RoadEdgeProbes(unittest.TestCase):
    def test_diagonal_hits_junction_even_when_start_is_outside(self):
        edge = dict(x=6, z=0, direction='SW')
        result = list(close_edges([edge], [None, [0,0,0,6], [2,3,4,3], [-1,0,-1,6]]))
        self.assertEqual(result, [((6,0,'SW'), [(0.,2),(3.,1),(4.,3)])])
        with self.assertRaises(ValueError):
            list(close_edges([edge, edge], [[0,0,0,6]]))

    def test_only_surface_roads_contribute_to_matches(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            roads=[['',0,[0,0,48,0]],['',0,[0,10,48,10]]]
            (root/'routes.bin').write_text(json.dumps({'roads':roads}))
            (root/'overpasses.bin').write_text(json.dumps({'buried':[0]}))
            (root/'edges.csv').write_text('x,z,direction\n0,0,E\n0,9,E\n')
            self.assertEqual(export(root,root,root/'out'),1)
            with (root/'out/roads.csv').open() as f:
                row,=csv.DictReader(f)
            self.assertEqual((row['z'],row['roads']),('9','1'))

    def test_lake_id_and_player_endpoints(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'lake').mkdir()
            (root/'routes.bin').write_text(json.dumps({'roads':[['',-1,[0,0,3,0]]]}))
            (root/'lake/places.json').write_text(json.dumps({'roads':[['',5,0,[0,1,3,1]]]}))
            (root/'edges.csv').write_text('x,z,direction\n3,0,SW\n15,3,S\n')
            self.assertEqual(export(root,root,root/'out'),1)
            with (root/'out/roads.csv').open() as f:
                record, = csv.DictReader(f)
            self.assertEqual(record['roads'],'1')
            with (root/'out/walk.csv').open() as f:
                row, = csv.DictReader(f)
            self.assertEqual(row['name'],record['name'])
            self.assertEqual(row['mode'],'crossing')
            self.assertEqual([row[k] for k in ('eyeX','eyeZ','aimX','aimZ')],['3','0','0','3'])


if __name__ == '__main__':
    unittest.main()
