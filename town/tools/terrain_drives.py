"""Validate the road approaches for the 1,080-cell review and emit paired Unity coast tests."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
import shapely as sh

from terrain_review import sites


def approaches(root, crossings):
    roads = json.loads((root/'routes.bin').read_text())['roads']
    with crossings.open() as f:
        expected = {row['name'][1:-1] for row in csv.DictReader(f)}
    assert len(expected)==1080
    locations = {r['id']:sh.Point(float(r['x']),float(r['z'])) for r in sites()[0]}
    seen = set()
    names = set()
    with Path(__file__).with_suffix('.csv').open() as f:
        for row in csv.DictReader(f):
            name = row['approach']
            assert name not in names and name
            names.add(name)
            points = [(float(row[p+'x']),float(row[p+'z'])) for p in ('','end_')]
            # The edge of the mapped valley triggers automatic return at 6 m.
            for x,z in points:
                assert min(x+10245,20995-x,z+8390,13095-z)>6,name
            line = sh.LineString(points)
            assert 1<=line.length<=24,name
            # The 4.95 m loading stub shares a node with its approach. Never
            # extend a short road through its terminal wall or into a yard.
            paths = [sh.LineString(np.reshape(roads[int(i)][2],(-1,2))) for i in row['roads'].split()]
            route = sh.line_merge(sh.MultiLineString(paths))
            assert route.geom_type=='LineString',name
            assert all(route.distance(sh.Point(p))<.002 for p in points),name
            samples = sh.line_interpolate_point(line,np.arange(0,line.length,.25))
            assert sh.distance(samples,route).max()<1.8,name
            ids = row['spots'].split()
            assert ids
            for key in ids:
                assert key in expected and key not in seen,(name,key)
                assert line.distance(locations[key])<27,(name,key)
                seen.add(key)
            yield name,points
    assert len(names)==313 and seen==expected


def export(root,crossings,out,pairs):
    entries = list(approaches(root,crossings))
    if pairs<1:
        raise ValueError('Choose at least one approach per batch')
    out.mkdir(parents=True,exist_ok=True)
    header = 'name eyeX eyeZ aimX aimZ eyeHeightAboveGround fovDegrees hour weather mode settleSeconds'
    for start in range(0,len(entries),pairs):
        with (out/f'coast-{start//pairs:03d}.csv').open('x',newline='') as f:
            writer = csv.writer(f,lineterminator='\n')
            writer.writerow(header.split())
            for name,(a,b) in entries[start:start+pairs]:
                for side,u,v in [('A',a,b),('B',b,a)]:
                    writer.writerow([name+side,*u,*v,2,60,14,0,'coast',0])
    print(len(entries),'mapped approaches,',2*len(entries),'directions')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','crossings','out'):
        parser.add_argument(key,type=Path)
    parser.add_argument('--pairs',type=int,default=15)
    export(**vars(parser.parse_args()))
