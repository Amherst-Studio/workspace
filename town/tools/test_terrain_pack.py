"""Run with python3 -m unittest discover -s town/tools -p test_terrain_pack.py."""
import io
import struct
import unittest
import zlib

import check_terrain_pack as terrain


def barn():
    east,south,_ = next(iter(terrain.BARNS.values()))
    return struct.pack('<ffH8fB',east,south,4,-6,-6,6,-6,6,6,-6,6,0)


def packed(suffix=b'', indices=6, copies=1):
    # One barn, one cell, identical near and far data. Offsets stay fixed
    # as the compressed directory grows, including in malformed fixtures.
    header = struct.pack('<4sIIB',b'FAB1',1,0,0)+bytes(96)
    mesh = struct.pack('<fB',.005,1)+terrain.SUB.pack(0,1,4,indices)
    mesh += terrain.RUN.pack(0,4,indices)+bytes(60+2*indices+4)
    blob = zlib.compress(mesh,wbits=-15)
    cell = terrain.CELL.pack(0,0,0,1,*([512,len(blob),len(mesh)]*2))
    directory = barn()+cell*copies+suffix
    data = zlib.compress(directory,wbits=-15)
    header += struct.pack('<IIII',1,copies,len(data),len(directory))+data
    return io.BytesIO(header.ljust(512,b'\0')+blob)


def solid(index=0,parts=1,low=0,n=3,dx=0):
    x,y,_ = next(iter(terrain.BARNS.values()))
    return struct.pack('<4sIIBBH6f',b'COL1',1,index,parts,low,n,x+dx,y,x+1,y,x,y+1)


class TerrainPackTest(unittest.TestCase):
    def test_barn_counts_do_not_include_collision_polygons(self):
        name = next(iter(terrain.BARNS))
        for suffix in (b'',solid(),solid(low=1,dx=-8)):
            with self.subTest(suffix=suffix):
                self.assertEqual(terrain.inspect(packed(suffix)),{name:(2,2)})
                self.assertEqual(terrain.inspect(packed(suffix,3)),{name:(1,1)})
                with self.assertRaisesRegex(ValueError,'Incomplete FAB1 triangle'):
                    terrain.inspect(packed(suffix,4))

    def test_reject_invalid_suffix(self):
        for suffix in (b'garbage!',solid()[:-1],solid()+b'?',solid(index=1),
                       solid(parts=0),solid(low=2),solid(n=2),solid(n=1025),
                       solid(dx=float('nan')),solid(dx=float('inf')),solid(dx=10),
                       struct.pack('<4sI',b'COL1',0)):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                terrain.inspect(packed(suffix))

    def test_every_building_has_one_owner(self):
        for copies in (0, 2):
            with self.subTest(copies=copies), self.assertRaises(ValueError):
                terrain.inspect(packed(copies=copies))

    def test_duplicate_owner(self):
        record = barn()
        directory = record*2+struct.pack('<4sI',b'COL1',2)+solid()[8:]*2
        with self.assertRaisesRegex(ValueError,'Invalid COL1 owner'):
            terrain.check_solids(directory,len(record)*2,[0,len(record)])
