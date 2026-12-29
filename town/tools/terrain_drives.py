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
        directions = [row['name'] for row in csv.DictReader(f)]
    if len(directions)!=1303 or len(set(directions))!=1303:
        raise ValueError('Expected 1303 distinct crossing rows')
    if any(not name or not name.startswith('c') or not name.endswith(('E','S'))
           or not name[1:-1].isdecimal() for name in directions):
        raise ValueError('Expected crossing names of the form c<ID>E or c<ID>S')
    expected = {name[1:-1] for name in directions}
    if len(expected)!=1080:
        raise ValueError('Expected crossings for 1080 review cells')
    locations = {r['id']:sh.Point(float(r['x']),float(r['z'])) for r in sites()[0]}
    seen = set()
    names = set()
    with Path(__file__).with_suffix('.csv').open() as f:
        for row in csv.DictReader(f):
            name = row['approach']
            if not name or name in names:
                raise ValueError('Missing or duplicate approach name')
            names.add(name)
            points = [(float(row[p+'x']),float(row[p+'z'])) for p in ('','end_')]
            # The edge of the mapped valley triggers automatic return at 6 m.
            for x,z in points:
                if not (min(x+10245,20995-x,z+8390,13095-z)>6):
                    raise ValueError(name)
            line = sh.LineString(points)
            if not (1<=line.length<=24):
                raise ValueError(name)
            # The 4.95 m loading stub shares a node with its approach. Never
            # extend a short road through its terminal wall or into a yard.
            paths = [sh.LineString(np.reshape(roads[int(i)][2],(-1,2))) for i in row['roads'].split()]
            route = sh.line_merge(sh.MultiLineString(paths))
            if route.geom_type!='LineString':
                raise ValueError(name)
            if not (all(route.distance(sh.Point(p))<.002 for p in points)):
                raise ValueError(name)
            # The complete chord must fit the travel corridor, including
            # excursions between the old quarter-metre sample points.
            if not route.buffer(1.8, quad_segs=64).contains_properly(line):
                raise ValueError(f'{name} leaves the approach corridor')
            ids = row['spots'].split()
            if not ids:
                raise ValueError('Missing survey locations')
            for key in ids:
                if not (key in expected and key not in seen):
                    raise ValueError((name,key))
                if not (line.distance(locations[key])<27):
                    raise ValueError((name,key))
                seen.add(key)
            yield name,points
    if not (len(names)==313 and seen==expected):
        raise ValueError('Incomplete approach coverage')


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
