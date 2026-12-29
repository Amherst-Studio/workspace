"""Validate the shipped field tracks against mapped roads, buildings and surface pages."""
import argparse
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

import numpy as np
import shapely as sh

from rural import HALF, ROOT, tracks


class Surface:
    def __init__(self,root):
        self.root = root
        world = json.loads((ROOT/'src/map.json').read_text())
        self.farms = sh.STRtree([sh.Polygon(np.reshape(r,(-1,2))).buffer(0)
                                 for k,r in world['areas'] if k=='farm'])
        self.water = sh.STRtree([sh.Polygon(np.reshape(r,(-1,2))).buffer(0)
                                 for k,r in world['areas'] if k=='lake'])
        roads = json.loads((root/'routes.bin').read_text())['roads']
        profiles = json.loads((root.parents[1]/'Resources/RoadRules.json').read_text())['profile']
        widths = [max(p[3])*.5 if len(p)>3 and p[3] else HALF[k]
                  for (_,k,_),p in zip(roads,profiles,strict=True)]
        self.widths = np.asarray(widths)
        self.roads = sh.STRtree([sh.LineString(np.reshape(q,(-1,2))) for _,_,q in roads])
        records = json.loads((ROOT/'town/geo/records/buildings.json').read_text())
        self.buildings = sh.STRtree([sh.Polygon(b['origin']+np.array(b['ring'])*[1,-1])
                                     for b in records])
        self.index = json.loads((root/'index.bin').read_text())
        self.paving = {}
        with (root/'groundedge.bin').open('rb') as f:
            magic,count = struct.unpack('<4si',f.read(8))
            if magic!=b'GWK1':
                raise ValueError("Unexpected ground-edge format")
            for _ in range(count):
                x,z,off,n = struct.unpack('<hhii',f.read(12))
                self.paving[x,z] = off,n
            f.seek(-16,2)
            _,size = struct.unpack('<qq',f.read(16))
            if size!=(root/'ground.bin').stat().st_size:
                raise ValueError("Ground-edge size stamp differs from ground.bin")

    def inspect(self,line):
        # Test every half-metre sample inside the 1.6 m tyre surface
        # and its one-metre feather, including both round end caps.
        vertices = sh.get_coordinates(line)
        swept = []
        for a,b in zip(vertices,vertices[1:]):
            lo = np.floor((np.minimum(a,b)-2.6)*2).astype(int)
            hi = np.ceil((np.maximum(a,b)+2.6)*2).astype(int)
            z,x = np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
            pts = np.column_stack((x.ravel(),z.ravel()))
            delta = .5*pts-a
            ab = b-a
            if not (ab@ab>0):
                raise ValueError('Zero-length track segment')
            along = np.clip((delta@ab)/(ab@ab),0,1)
            swept.append(pts[np.sum((delta-along[:,None]*ab)**2,axis=1)<=2.6**2])
        xy = np.unique(np.concatenate(swept),axis=0)
        if not (np.all(xy>=[-20736,-16992]) and np.all(xy<[42048,26208])):
            raise ValueError('Track sample outside playable grid')
        paved = np.zeros(len(xy),bool)
        blue = np.zeros(len(xy),bool)
        for x,z in np.unique(xy//288,axis=0):
            at = np.all(xy//288==[x,z],axis=1)
            u,v = (xy[at]%288).T
            if (x,z) in self.paving:
                off,n = self.paving[x,z]
                with (self.root/'groundedge.bin').open('rb') as f:
                    f.seek(off)
                    page = np.frombuffer(zlib.decompress(f.read(n),-15),'u1').reshape(290,290,4)
                p = page[v+1,u+1]
                paved[at] = (p[:,3]>=128)&(p[:,:3].max(axis=1)>=122)
            off,n,*_ = self.index[f'{x},{z}']
            with (self.root/'world.bin').open('rb') as f:
                f.seek(off)
                raw = zlib.decompress(f.read(n))
            meta, = struct.unpack_from('<i',raw)
            page = np.frombuffer(raw,'u1',288*288*4,4+meta).reshape(288,288,4)
            red,_,b,_ = page[v,u].T
            blue[at] = b>red*1.7
        ids = self.roads.query(line,predicate='dwithin',distance=self.widths.max()+5)
        clear = np.min(sh.distance(line,self.roads.geometries[ids])-self.widths[ids],initial=np.inf)
        building = self.buildings.geometries[self.buildings.nearest(line)].distance(line)
        water = self.water.geometries[self.water.nearest(line)].distance(line)
        farm = self.farms.geometries[self.farms.nearest(line)].distance(line)
        return len(xy),int(paved.sum()),int(blue.sum()),clear,building,water,farm


def verify_index(lines):
    # Compare RuralGround's padded bins to the original Stamp rectangle
    # predicate across the whole 218 by 150 world, including shared borders.
    x,z = np.meshgrid(np.arange(-72,146),np.arange(-59,91))
    origin = np.column_stack((x.ravel(),z.ravel()))*144
    load = np.zeros(len(origin),int)
    segments = 0
    for line in lines:
        xy = sh.get_coordinates(line).astype('f4')
        for a,b in zip(xy,xy[1:]):
            minimum,maximum = np.minimum(a,b),np.maximum(a,b)
            lo = np.floor((minimum-3.1)/144)*144
            hi = np.floor((maximum+3.1)/144)*144
            indexed = ((origin>=lo)&(origin<=hi)).all(axis=1)
            touched = ((origin+144>=minimum-2.6)&(origin<=maximum+2.6)).all(axis=1)
            if (touched&~indexed).any():
                raise ValueError((a,b))
            load += indexed
            segments += 1
    print('Segments',segments,'active cells',np.count_nonzero(load),'peak per cell',load.max())


def check(root,path=None):
    expected = tracks()
    shipped = json.loads((root/'rural.json').read_text())['tracks']
    if shipped!=expected:
        raise ValueError('shipped track list is stale')
    if path is not None:
        override = json.loads(path.read_text())['tracks']
        if override!=expected:
            raise ValueError('override track list is stale')
    lines = [sh.LineString(np.reshape(row,(-1,2))) for row in shipped]
    surface = Surface(root)
    samples = 0
    for i,line in enumerate(lines):
        if not (line.is_simple and line.length>0):
            raise ValueError(i)
        count,paved,blue,road,building,water,farm = surface.inspect(line)
        # Keep a one-metre feather outside the 1.6 m half-width. A lane
        # may end short of a farm boundary, but cannot claim remote strips.
        if not (min(road,building,water)>2.6 and farm<5):
            raise ValueError((i,road,building,water,farm))
        if not (paved==blue==0):
            raise ValueError((i,paved,blue))
        samples += count
    verify_index(lines)
    print('Tracks',len(lines),'metres',round(sum(l.length for l in lines)),'samples',samples)


class FieldTrackTests(unittest.TestCase):
    def test_override_cannot_hide_stale_shipped_tracks(self):
        expected = [[0, 0, 1, 0]]
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'rural.json').write_text(json.dumps({'tracks': []}))
            override = root/'expected.json'
            override.write_text(json.dumps({'tracks': expected}))
            with (
                patch(f'{__name__}.tracks', return_value=expected),
                patch(f'{__name__}.Surface', side_effect=AssertionError('surface validation started')),
            ):
                with self.assertRaisesRegex(ValueError, 'shipped track list is stale'):
                    check(root, override)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--rural',type=Path)
    args = parser.parse_args()
    check(args.root,args.rural)
