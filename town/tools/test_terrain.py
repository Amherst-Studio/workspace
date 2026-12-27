"""Check a baked rural.json against the matching restored game and source map."""
import argparse
import json
from pathlib import Path

import numpy as np
import shapely as sh

from terrain_review import candidates, sites
from terrain_crossings import targets
from check_terrain import WEST, NORTH, COLS, ROWS, lattice, bridges, steps, diagonal_max
from rural import ROOT, ROWS_CIR, dirt_ids, project, protected, pavement, tracks


def check_pavement():
    # A short road beside the shared diagonal touches the fan at (3,-3).
    # Mirroring it to (3,3) misses the clipped corner of the same fan.
    point = sh.points([[0,0]])
    narrow = [[0,0,0,[2,2]]]
    assert pavement(point,[('',0,[3,-3,4,-3])],narrow)[0]
    assert not pavement(point,[('',0,[3,3,4,3])],narrow)[0]
    assert pavement(point,[('',0,[3,3,4,3])],[[0,0,0,[2,6]]])[0]
    # Default 2.85 m half-width, including the extra 10 cm at a tile edge.
    points = sh.points([[144,0],[144,1]])
    assert pavement(points,[('',0,[140,-5.9,148,-5.9])],[[]]).tolist()==[True,False]


def check_review(base,prior,new):
    # The reviewed set must match the entire prior gentle-ground outlier list.
    rows,j,i = sites()
    z,x = j[:,0],i[:,0]
    rises = steps(prior)
    flagged = (rises>=2)&(steps(base)<.9)
    assert flagged.sum()==len(rows) and flagged[z,x].all()
    selected = abs(prior[z,x]-prior[j[:,1],i[:,1]])
    assert np.all(selected==rises[z,x])
    assert np.all(abs(selected*1000-[int(r['prior_rise_mm']) for r in rows])<.55)
    after = steps(new)
    assert not np.any((rises<2)&(after>=2))
    assert np.count_nonzero(after[z,x]>=2)<=1080


def check(root, dem, rural=None, previous=None):
    check_pavement()
    # Interior edges and both outside borders, including a strip join.
    rng = np.random.default_rng(42)
    grid = rng.random((243,17))
    dx,dy = abs(np.diff(grid,axis=1)),abs(np.diff(grid,axis=0))
    dx[-2] = np.maximum(dx[-2],dx[-1])
    dy[:,-2] = np.maximum(dy[:,-2],dy[:,-1])
    assert np.array_equal(steps(grid),np.maximum(dx[:-1],dy[:,:-1]))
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
    profiles = json.loads((root.parents[1]/'Resources/RoadRules.json').read_text())['profile']
    assert not protected(sh.points(x,y),roads,root,world,profiles).any()
    i,j = (x-WEST)//3,(y-NORTH)//3
    assert np.all((i>0)&(i<COLS)&(j>0)&(j<ROWS))
    base, grade = lattice(root)
    anchors = bridges(root,base,grade)
    fixed = set(zip(*anchors))
    assert fixed.isdisjoint(zip(j,i))
    assert dem.shape==(ROWS//2,COLS//2) and np.isfinite(dem).all()
    coarse = abs(base[j//2*2,i//2*2]-dem[j//2,i//2])<.8
    fine = set(zip(*candidates(base)))
    surveyed = targets()
    for k in np.flatnonzero(~coarse):
        pt = j[k],i[k]
        if pt not in fine:
            # A coarse mismatch is only permissible on the exposed side
            # of a cut where both independent heights support the shift.
            target = np.array(surveyed[pt])
            height = float(base[pt])*1000+int(grade[pt])+int(mm[k])
            assert np.all((target-height)*np.sign(mm[k])>=-.1)
    adjusted = grade[j,i]+mm
    assert np.all((adjusted>=-32768)&(adjusted<=32767))
    old = base + grade.astype(np.float32)*.001
    if previous:
        # Also check away from the new edit set if older corrections vanished.
        a,b,d = np.array(json.loads(previous.read_text())['adjustments']).T
        u,v = (a-WEST)//3,(b-NORTH)//3
        keep = np.array([pt not in fixed for pt in zip(v,u)])
        u,v,d = u[keep],v[keep],d[keep]
        prior = old.copy()
        prior[v,u] = base[v,u]+(grade[v,u]+d).astype(np.float32)*.001
    grade[j,i] = adjusted
    new = base + grade.astype(np.float32)*.001
    if previous:
        check_review(base,prior,new)
    # Check that the first tile includes its last diagonal.
    first = abs(new[1:49,:48]-new[:48,1:49])
    assert diagonal_max(new)[0,0]==first.max()
    # Every changed triangle edge, including edges running into a neighbour tile.
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(-1,1),(1,-1)):
        before = abs(old[j,i]-old[j+dy,i+dx])
        after = abs(new[j,i]-new[j+dy,i+dx])
        assert np.all(after<=np.maximum(1.5,before+.0002))
        if previous:
            col,row = np.r_[i,u],np.r_[j,v]
            prev = abs(prior[row,col]-prior[row+dy,col+dx])
            now = abs(new[row,col]-new[row+dy,col+dx])
            # Compare slope over equal distance. A diagonal is 3√2 m long.
            assert np.all(now<=np.maximum(1.5*np.hypot(dx,dy),prev+.0002))
    print('Terrain checks passed', {k:len(v) for k,v in data.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('dem',type=Path)
    parser.add_argument('--rural',type=Path)
    parser.add_argument('--previous',type=Path,help='compare with the 7988-edit bake surveyed in terrain_review.csv')
    opts = parser.parse_args()
    check(opts.root, np.load(opts.dem), opts.rural, opts.previous)
