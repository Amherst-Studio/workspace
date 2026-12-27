"""Compare the two terrain streams and emit every original steep edge for ShotTour."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from check_terrain import WEST, NORTH, lattice, bridges, steps
from terrain_review import sites, NEIGHBOURS


def compare(root, previous, current, output):
    before,after = [json.loads(path.read_text()) for path in (previous,current)]
    old,new = [data.pop('adjustments') for data in (before,after)]
    assert before==after
    base,grade = lattice(root)
    fixed = set(zip(*bridges(root,base,grade)))
    prior = base+grade.astype(np.float32)*.001
    older = {(x,z):v for x,z,v in old}
    newer = {(x,z):v for x,z,v in new}
    assert len(old)==len(older) and len(new)==len(newer)
    assert older.items()<=newer.items()
    for (x,z),mm in older.items():
        j,i = (z-NORTH)//3,(x-WEST)//3
        prior[j,i] = base[j,i]+np.float32(int(grade[j,i])+mm)*np.float32(.001)
    result = prior.copy()
    rows,ys,xs = sites()
    observations = {}
    for row,j,i in zip(rows,ys,xs):
        for side,a,b in zip(('start_','end_'),j,i):
            if row[side+'guard'] in ('D','R'):
                observations[a,b] = [int(row[side+key]) for key in ('dem_mm','median_mm')]
    changed = []
    for (x,z),mm in newer.items():
        if (x,z) in older:
            continue
        j,i = (z-NORTH)//3,(x-WEST)//3
        assert (j,i) not in fixed and (j,i) in observations
        assert not (-2200<x<800 and -3400<z<2000 or x>12800 and z>9000)
        result[j,i] = base[j,i]+np.float32(int(grade[j,i])+mm)*np.float32(.001)
        assert 25<=abs(mm)<=750
        for target in observations[j,i]:
            # In metres the allowed float error is 0.1 mm.
            assert (target-float(result[j,i])*1000)*np.sign(mm)>=-.1
        changed.append((j,i))
    for j,i in changed:
        for a,b in NEIGHBOURS:
            prev = abs(prior[j,i]-prior[j+a,i+b])
            now = abs(result[j,i]-result[j+a,i+b])
            assert now<=max(1.5,prev+.0002)
    first,last = steps(prior),steps(result)
    assert not np.any((first<2)&(last>=2))
    gentle = steps(base)<.9
    flagged = gentle&(first>=2)
    assert flagged.sum()==1080
    segments = []
    for row,j,i in zip(rows,ys[:,0],xs[:,0]):
        if not flagged[j,i]:
            continue
        x,z = WEST+3*i,NORTH+3*j
        for u,v,suffix in [(0,1,'E'),(1,0,'S')]:
            if abs(prior[j,i]-prior[j+u,i+v])>=2:
                segments.append(['c'+row['id']+suffix,x,z,x+3*v,z+3*u,2,60,14,0,'crossing',0])
    assert len(segments)==1303 and len({s[0][:-1] for s in segments})==1080
    assert last[flagged].max()<=first[flagged].max()+.0002
    assert np.count_nonzero(last[flagged]>=2)<=963
    print('New vertices',len(changed),'reduced cells',np.count_nonzero(flagged&(last<first)),
          'still flagged',np.count_nonzero(flagged&(last>=2)),'segments',len(segments))
    with output.open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('name eyeX eyeZ aimX aimZ eyeHeightAboveGround fovDegrees hour weather mode settleSeconds'.split())
        writer.writerows(sorted(segments,key=lambda r:(r[2]//144,r[1]//144,r[2],r[1])))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','previous','current','output'):
        parser.add_argument(key,type=Path)
    compare(**vars(parser.parse_args()))
