"""Compare BRK1 geometry with the runtime water query, road fans and graded beds."""
import argparse
import gzip
import json
import struct
from pathlib import Path

import numpy as np
import shapely as sh

from check_terrain import WEST, NORTH, lattice, bridges
from rural import pavement
from test_riverbanks import existing
from streams import channels


def check(root, path):
    reserved = set(existing(root))
    with gzip.open(root/'riverbanks.bin') as f:
        magic,_,_,count,_ = struct.unpack('<4sffii',f.read(20))
        assert magic==b'RIV1'
        for _ in range(count):
            reserved.add(struct.unpack('<hh',f.read(4)))
            f.read(6912)
    pages,patches = {},[]
    with gzip.open(path) as f:
        magic,count,sectors = struct.unpack('<4sii',f.read(12))
        assert magic==b'BRK1' and 0<sectors<=count<=218*150
        for _ in range(count):
            x,z = struct.unpack('<hh',f.read(4))
            assert -72<=x<146 and -59<=z<91
            assert (x,z) not in pages and (x,z) not in reserved
            d = np.frombuffer(f.read(2304),'i1').reshape(48,48)
            y = np.frombuffer(f.read(4608),'<i2').reshape(48,48)
            assert not (d==0).any()
            pages[x,z] = d,y
        for _ in range(sectors):
            v,n = struct.unpack('<ii',f.read(8))
            assert 3<=v<=65535 and 3<=n<=9*v and n%3==0
            pts = np.frombuffer(f.read(8*v),'<f4').reshape(v,2)
            ix = np.frombuffer(f.read(2*n),'<u2').reshape(-1,3)
            assert np.isfinite(pts).all() and ix.max()<v
            patches.append(pts[ix])
        assert not f.read(1)
    tri = np.concatenate(patches)
    # Reproduce Unity's float32 conversion, including vertices on page seams.
    nodes = (tri.reshape(-1,2)+np.array([10800,9300],'f4'))/3
    cell = np.unique(nodes.astype(int),axis=0)-[144,268]
    for delta in [(0,0),(1,0),(0,1),(1,1)]:
        needed = np.unique((cell+delta)//48,axis=0)-[72,59]
        assert set(map(tuple,needed))<=pages.keys(),delta
    a,b,c = tri.astype(float).transpose(1,0,2)
    u,v = b-a,c-a
    area = (u[:,0]*v[:,1]-v[:,0]*u[:,1])*.5
    assert (area>0).all()
    mesh = sh.union_all(sh.polygons(tri))
    assert abs(mesh.area-area.sum())<.01
    # Check each catchment separately so a missing reach cannot be
    # hidden by extra wet area in one of the other four.
    for poly in channels():
        assert mesh.intersection(poly).area>poly.area*.30,poly.bounds
    sh.prepare(mesh)
    base,grade = lattice(root)
    bridges(root,base,grade)
    for x,z,mm in json.loads((root/'rural.json').read_text())['adjustments']:
        grade[(z-NORTH)//3,(x-WEST)//3] += mm
    points,heights = [],{}
    samples = 0
    empty = np.full((48,48),-127)
    for (x,z),(coast,levels) in pages.items():
        j,i = np.nonzero(coast>0)
        px,pz = 144*x+3*i,144*z+3*j
        points.append(np.column_stack((px,pz)))
        row,col = (z+59)*48,(x+72)*48
        tile = np.s_[row:row+48,col:col+48]
        heights[x,z] = np.stack((levels*.01,base[tile]+grade[tile]*.001-95),axis=-1)
        row,col = (pz-NORTH)//3,(px-WEST)//3
        depth = 95+levels[j,i]*.01-base[row,col]-grade[row,col]*.001
        assert (depth>0).all() and (depth<2.1).all()
        # Every wet node, including diagonally adjacent cells, must have
        # all interpolated heights available even at the world boundary.
        for dx in (-1,1):
            for dz in (-1,1):
                for key in set(zip((px+dx)//144,(pz+dz)//144)):
                    assert key in pages,key
        g = np.block([[pages.get((x+dx,z+dz),(empty,))[0] for dx in (0,1)]
                      for dz in (0,1)])[:49,:49].astype(float)
        j,i = np.nonzero(np.maximum.reduce([g[:-1,:-1],g[:-1,1:],g[1:,:-1],g[1:,1:]])>0)
        for u,v in [(.25,.25),(.75,.75),(.25,.75),(.75,.25),(.5,.5)]:
            east,south = g[j,i+1],g[j+1,i]
            d = (g[j,i]*(1-u-v)+east*u+south*v if u+v<=1 else
                 g[j+1,i+1]*(u+v-1)+east*(1-v)+south*(1-u))
            wet = sh.contains_xy(mesh,x*144+3*(i+u),z*144+3*(j+v))
            assert not ((d!=0)&(wet!=(d>0))).any(),(x,z,u,v)
            samples += np.count_nonzero(d)
    # Compare every actual mesh edge to the graded bed at both ends.
    # Tolerate two millimetres of barycentric rounding near tile seams.
    ij = nodes.astype(int)
    u,v = (nodes-ij).T
    def vertex(dx,dz):
        return np.array([heights[i//48-72,j//48-59][j%48,i%48]
                         for i,j in ij-[144-dx,268-dz]])
    a,b,c,d = (vertex(*offset) for offset in ((0,0),(1,0),(0,1),(1,1)))
    u,v = u[:,None],v[:,None]
    y = np.where(u+v<=1,a*(1-u-v)+b*u+c*v,d*(u+v-1)+b*(1-v)+c*(1-u))
    assert (y[:,0]>=y[:,1]-.002).all()
    distance = np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=2)
    level = y[:,0].reshape(-1,3)
    assert (np.abs(level-np.roll(level,1,axis=1))<=.22*distance+.002).all()
    wet = np.concatenate(points)
    roads = json.loads((root/'routes.bin').read_text())['roads']
    rules = json.loads((root.parents[1]/'Resources/RoadRules.json').read_text())['profile']
    assert not pavement(sh.points(wet),roads,rules).any()
    assert len(wet)>15000 and samples>100000
    print('Wet nodes',len(wet),'shore samples',samples,'area m²',round(mesh.area))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('path',type=Path)
    check(**vars(parser.parse_args()))
