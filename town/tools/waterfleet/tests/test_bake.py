"""Regression checks for the game exporter and the RIV1 reader contract."""
import json
import os
from pathlib import Path
import struct
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bake


class BakeTests(unittest.TestCase):
    def test_inventory(self):
        atlas = json.loads((ROOT/'atlas.json').read_bytes())
        source = {r['id']:r for r in atlas['structures']}
        self.assertEqual(len(bake.BRIDGES), 7)
        for key,(length,width,n) in bake.BRIDGES.items():
            self.assertEqual(source[key]['length_raw'], length)
            self.assertGreater(n,0)
            self.assertTrue(width is None or width>0)
        self.assertTrue({'A08004','A08031','A08015'}.isdisjoint(bake.BRIDGES))

    def test_terrain_interpolation(self):
        tri = [(0,3,0),(3,6,0),(0,9,3)]
        self.assertEqual(bake.sample(tri,1,1),6)
        self.assertIsNone(bake.sample(tri,2,2))
        self.assertIsNone(bake.sample([tri[0]]*3,0,0))

    def test_no_deep_cuts_or_authored_overrides(self):
        for i,j,mm in [(276,1188,50),(0,0,551),(0,0,-1),(-105,-945,200)]:
            with self.assertRaises(ValueError):
                bake.encode({(i,j):mm},[],{})

    def test_pavement_between_samples(self):
        roads = bake.Roads([['Test',3,[-80,-15,90,-15]]],{0:[16,16]})
        self.assertEqual(roads.clearance(10,-15),-8)
        self.assertEqual(roads.clearance(10,-5),2)
        self.assertGreater(roads.clearance(10,5),4.5)

    def test_unity_axis_and_material(self):
        tri=[(1,2,3),(4,5,6),(6,7,9)]
        data=bake.encode({(2,3):150},[],{(0,-1,0):[(tri,.5,-.25)]})
        self.assertEqual(struct.unpack_from('<4siiihhh',data),(b'RIV1',1,0,1,3602,3103,150))
        self.assertEqual(struct.unpack_from('<hhBHfffff',data,22),(0,-1,0,1,.5,-.25,1,2,-3))
        self.assertEqual(len(data),73)

    @unittest.skipUnless(os.getenv('AMHERST_TERRAIN'),'provide the restored Unity map for full bake checks')
    def test_real_map(self):
        cuts,rails,cells=bake.compile_scene(Path(os.environ['AMHERST_TERRAIN']))
        self.assertEqual(len(rails),6)
        self.assertGreater(len(cuts),10000)
        self.assertEqual({k for _,_,k in cells},set(range(5)))
        roads=bake.Roads(*bake.structures._sources(json.loads((ROOT/'atlas.json').read_bytes())))
        for i,j in cuts:
            self.assertGreaterEqual(roads.clearance(i*3,j*3),4.5)
        for (i,j,k),faces in cells.items():
            for tri,_,_ in faces:
                for x,_,s in tri:
                    self.assertLessEqual(abs(x//144-i),1)
                    self.assertLessEqual(abs(s//144-j),1)
        if os.getenv('AMHERST_RIVER_ASSET'):
            self.assertEqual(bake.encode(cuts,rails,cells),Path(os.environ['AMHERST_RIVER_ASSET']).read_bytes())
