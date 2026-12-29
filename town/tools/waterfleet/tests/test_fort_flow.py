"""Exercise the runtime grid, including the second (road) surface."""
import os
from pathlib import Path
import struct
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import fort


def sample(nodes,x,s):
    i,j = int(x//3),int(s//3)
    u,v = x/3-i,s/3-j
    a,b,c = nodes[i,j],nodes[i+1,j],nodes[i,j+1]
    if not a[4]&1:
        raise AssertionError(('missing water quad',x,s))
    if u+v>1:
        a = nodes[i+1,j+1]
        u,v = 1-v,1-u
    bed,level = (a[k]*(1-u-v)+b[k]*u+c[k]*v for k in (0,1))
    return level,level-bed


class FortTests(unittest.TestCase):
    def test_road_contact(self):
        road = ['A',3,[-1,3,0,3,1,3]]
        contact, = fort.crossings([(0,0,1),(0,3,1),(0,6,1)],[road])
        self.assertEqual((contact['distance'],contact['dx'],contact['ds']),(3,1,0))
        self.assertEqual(fort.crossings([(0,0,1),(0,2,1)],[road]),[])

    def test_photo_and_road(self):
        path = [(x,3564,8) for x in range(900,599,-3)]
        levels = fort.profile(path,lambda x,s: 100 if x>=864 else -49,[(878,3564,18)])
        self.assertAlmostEqual(levels[24],-48.27)
        self.assertTrue(all(a>=b for a,b in zip(levels,levels[1:])))
        self.assertLess(max(levels),-47)

    def test_projection(self):
        length,nodes,_ = fort.project([(0,0,5),(3,0,5),(6,0,5)],[3,2,1])
        self.assertEqual(length,6)
        self.assertEqual(nodes[1,1],(3,3,3,5,2))
        self.assertEqual(nodes[1,-1],(3,3,-3,5,2))

    @unittest.skipUnless(os.getenv('AMHERST_FORT_ASSET'),'provide the game export and restored terrain')
    def test_whole_course(self):
        folder = Path(os.environ['AMHERST_TERRAIN'])
        nodes,plants,decks,path = fort.bake_fort(folder)
        blob = Path(os.environ['AMHERST_FORT_ASSET']).read_bytes()
        self.assertEqual(fort.encode(nodes,plants,decks),blob)
        magic,count,cover,spans = struct.unpack_from('<4siii',blob)
        self.assertEqual((magic,spans),(b'FRT1',4))
        self.assertEqual(len(blob),16+count*21+24*(cover+spans))
        self.assertGreater(len(path),3400)
        self.assertGreater(path[0][0],1900)
        self.assertLess(path[-1][0],-1900)
        self.assertAlmostEqual(sample(nodes,828,3564)[0],-48.27,places=2)
        ground = fort.bake.Ground(folder)
        for x,s,dx,ds,length,width in decks:
            self.assertGreater(ground.height(x,s)-sample(nodes,x,s)[0],1)
            for m in range(-4,5):
                row = nodes[round((x+dx*m)/3),round((s+ds*m)/3)]
                self.assertTrue(row[4]&2)
        prev = float('inf')
        for a,b in zip(path,path[1:]):
            for k in range(13):
                x,s = (u+(v-u)*k/12 for u,v in zip(a[:2],b[:2]))
                level,depth = sample(nodes,x,s)
                self.assertGreater(depth,1.2,(x,s))
                self.assertLessEqual(level,prev+1e-5,(x,s))
                prev = level
