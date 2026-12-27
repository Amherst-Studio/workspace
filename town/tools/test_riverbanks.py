"""Check RIV1 meshes, the merged water index, roads, bridge anchors and all affected grid edges."""
import argparse
import gzip
import json
import struct
from pathlib import Path

import numpy as np
import shapely as sh

from check_terrain import WEST, NORTH, lattice, bridges, steps
from rural import ROOT, pavement
from terrain_review import NEIGHBOURS
from riverbanks import outline


def existing(root):
    pages = {}
    with gzip.open(root/'reservoirs.bin') as f:
        magic,count,size,_ = struct.unpack('<4siii',f.read(16))
        assert magic==b'LAK1' and count<255
        f.read(count*4)
        for _ in range(size):
            x,z,body = struct.unpack('<hhB',f.read(5))
            pages[x,z] = None if body else np.frombuffer(f.read(6912),'i1').reshape(48,48,3)[:,:,1]
    return pages


def verify_surface(coasts,triangles):
    # Compare independently decoded mesh coverage against the runtime
    # barycentric query, including both halves of every shore square.
    mesh = sh.union_all(triangles)
    sh.prepare(mesh)
    empty = np.full((48,48),-127,dtype='i1')
    samples = 0
    for x,z in coasts:
        a = np.block([[coasts.get((x+i,z+j),empty) for i in (0,1)] for j in (0,1)])[:49,:49].astype(float)
        j,i = np.nonzero((np.minimum.reduce([a[:-1,:-1],a[:-1,1:],a[1:,:-1],a[1:,1:]])<0)&
                         (np.maximum.reduce([a[:-1,:-1],a[:-1,1:],a[1:,:-1],a[1:,1:]])>0))
        if not len(i):
            continue
        for u,v in [(.25,.25),(.75,.75),(.25,.75),(.75,.25),(.5,.5)]:
            e,b = a[j,i+1],a[j+1,i]
            d = (a[j,i]*(1-u-v)+e*u+b*v if u+v<=1 else
                 a[j+1,i+1]*(u+v-1)+e*(1-v)+b*(1-u))
            wet = sh.contains_xy(mesh,144*x+3*(i+u),144*z+3*(j+v))
            # Omit samples exactly on the contour, where rasterization and
            # float32 vertex rounding can choose either adjacent triangle.
            assert not ((d!=0)&(wet!=(d>0))).any(),(x,z,u,v)
            samples += np.count_nonzero(d)
    assert samples>50000
    assert coasts[-65,38][0,47]==-120  # park island at (-9219,5472)
    print('Off-grid shoreline samples',samples)
    return mesh


def check(root,bank,dem=None):
    heights = np.load(dem,mmap_mode="r") if dem else None
    base,grade = lattice(root)
    fixed = bridges(root,base,grade)
    for x,z,mm in json.loads((root/'rural.json').read_text())['adjustments']:
        grade[(z-NORTH)//3,(x-WEST)//3] += mm
    old = base+grade.astype(np.float32)*.001
    del grade
    new = old.copy()
    legacy = existing(root)
    pages = {}
    patches = []
    area = 0
    world = json.loads((ROOT/'src/map.json').read_text())
    channel = outline(world)
    sh.prepare(channel)
    with gzip.open(bank) as f:
        magic,level,slope,n,m = struct.unpack('<4sffii',f.read(20))
        assert magic==b'RIV1' and -65<level<-62 and -.00012<slope<0
        assert n>0 and m>0
        for _ in range(n):
            x,z = struct.unpack('<hh',f.read(4))
            assert -72<=x<146 and -59<=z<91 and (x,z) not in pages
            shore = np.frombuffer(f.read(2304),'i1').reshape(48,48)
            delta = np.frombuffer(f.read(4608),'<i2').reshape(48,48)
            pages[x,z] = shore
            assert delta.min()>=-4400 and delta.max()<=750
            v,u = np.nonzero(delta< -2200)
            if len(u):
                px,pz = x*144+3*u,z*144+3*v
                assert sh.contains_xy(channel,px,pz).all()
                if heights is not None:
                    measured = heights[(pz-NORTH)//6,(px-WEST)//6]
                    assert (abs(measured-(level+95+slope*pz))<.5).all()
            if (x,z) in legacy:
                assert legacy[x,z] is not None
                protected = legacy[x,z]>-127
                assert not delta[protected].any() and not (shore[protected]>0).any()
            j,i = (z+59)*48,(x+72)*48
            view = new[j:j+48,i:i+48]
            view += delta*.001
            water = level+95+slope*(z*144+np.arange(0,144,3)[:,None])
            assert not ((shore>0)&(view>=water)).any()
        for _ in range(m):
            v,count = struct.unpack('<ii',f.read(8))
            assert 3<=v<=65535 and 3<=count<=9*v and count%3==0
            pts = np.frombuffer(f.read(v*8),'<f4').reshape(-1,2).astype(float)
            ix = np.frombuffer(f.read(count*2),'<u2').reshape(-1,3)
            assert ix.max()<v and np.isfinite(pts).all()
            tris = pts[ix]
            a,b = tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]
            winding = a[:,0]*b[:,1]-a[:,1]*b[:,0]
            assert (winding>0).all()
            area += winding.sum()/2
            patches.append(sh.coverage_union_all(sh.polygons(tris)))
        assert f.read(1)==b''
    mesh = verify_surface(pages,patches)
    assert abs(area-mesh.area)<1
    assert channel.area*.94<area<channel.area
    assert mesh.difference(channel.buffer(3)).area<1
    assert np.array_equal(old[fixed],new[fixed])
    j,i = np.nonzero(old!=new)
    assert len(j)>0 and j.min()>0 and i.min()>0 and j.max()<len(old)-1 and i.max()<old.shape[1]-1
    for u,v in NEIGHBOURS:
        before = abs(old[j,i]-old[j+u,i+v])
        after = abs(new[j,i]-new[j+u,i+v])
        assert np.all(after<=np.maximum(1.5,before+.0002))
    roads = json.loads((root/'routes.bin').read_text())['roads']
    profiles = json.loads((root.parents[1]/'Resources/RoadRules.json').read_text())['profile']
    points = sh.points(WEST+3*i,NORTH+3*j)
    # Avoid allocating the triangle fans for deep-water nodes far from a road.
    lines = sh.linestrings(np.concatenate([np.stack((p[:-1],p[1:]),axis=1)
                           for _,_,line in roads for p in [np.reshape(line,(-1,2))]]))
    width = max([7]+[max(p[3])/2 for p in profiles if len(p)>3 and p[3]])
    hits = sh.STRtree(points).query(lines,predicate='dwithin',distance=width+4.5)[1]
    assert not pavement(points[np.unique(hits)],roads,profiles).any()
    a,b = steps(old),steps(new)
    assert not np.any((a<2)&(b>=2))
    print('River checks passed. Pages',n,'patches',m,'changed vertices',len(j),
          'cells rising at least 2 m',int((a>=2).sum()),int((b>=2).sum()),
          'on gentle ground',int(((steps(base)<.9)&(b>=2)).sum()))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('bank',type=Path)
    parser.add_argument('--dem',type=Path)
    check(**vars(parser.parse_args()))
