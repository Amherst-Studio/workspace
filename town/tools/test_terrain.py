"""Check a baked rural.json against the matching restored game and source map."""
import argparse
import json
from pathlib import Path

import numpy as np
import shapely as sh

from check_terrain import WEST, NORTH, COLS, ROWS, lattice
from rural import ROOT, ROWS_CIR, dirt_ids, project, protected, tracks


def check(root, dem, rural=None):
    data = json.loads((rural or root/'rural.json').read_text())
    world = json.loads((ROOT/'src/map.json').read_text())
    roads = json.loads((root/'routes.bin').read_text())['roads']
    survey = json.loads((ROOT/'src/road-survey.json').read_text())
    assert data['dirt'] == dirt_ids(world['roads'], roads, survey)
    assert data['tracks'] == tracks()
    lines = [sh.LineString(np.reshape(line,(-1,2))) for line in data['tracks']]
    assert all(line.is_simple and line.length > 0 for line in lines)
    records = json.loads((ROOT/'town/geo/records/buildings.json').read_text())
    buildings = sh.STRtree([sh.Polygon(b['origin']+np.array(b['ring'])*[1,-1]) for b in records])
    assert not buildings.query(sh.buffer(lines, 1.6), predicate='intersects').size
    bearings = np.zeros((ROWS//2,COLS//2), np.uint8)
    last = (-1,0)
    for i,j,n,angle in data['fields']:
        assert n>0 and 0<=i<i+n<=COLS//2 and 0<=j<ROWS//2 and 1<=angle<=180
        assert (j,i)>=last
        last = (j,i+n)
        bearings[j,i:i+n] = angle
    for i,j,u,v,angle in ROWS_CIR:
        x,y = project(i,j,u,v)
        assert bearings[int((y-NORTH)//6),int((x-WEST)//6)] == angle+1

    xy = np.array(data['adjustments'])
    assert np.issubdtype(xy.dtype,np.integer)
    x,y,mm = xy.T
    assert len(set(zip(x,y))) == len(x)
    assert np.all((x%3==0)&(y%3==0)&(abs(mm)<=750)&(abs(mm)>=25))
    assert not protected(sh.points(x,y),roads,root,world).any()
    i,j = (x-WEST)//3,(y-NORTH)//3
    assert np.all((i>0)&(i<COLS)&(j>0)&(j<ROWS))
    base, grade = lattice(root)
    assert dem.shape==(ROWS//2,COLS//2) and np.isfinite(dem).all()
    assert np.all(abs(base[j//2*2,i//2*2]-dem[j//2,i//2])<.8)
    adjusted = grade[j,i]+mm
    assert np.all((adjusted>=-32768)&(adjusted<=32767))
    old = base + grade.astype(np.float32)*.001
    grade[j,i] = adjusted
    new = base + grade.astype(np.float32)*.001
    # Every changed triangle edge, including edges running into a neighbour tile.
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(-1,1),(1,-1)):
        before = abs(old[j,i]-old[j+dy,i+dx])
        after = abs(new[j,i]-new[j+dy,i+dx])
        assert np.all(after<=np.maximum(1.5,before+.0002))
    print('Terrain checks passed', {k:len(v) for k,v in data.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('dem',type=Path)
    parser.add_argument('--rural',type=Path)
    opts = parser.parse_args()
    check(opts.root, np.load(opts.dem), opts.rural)
