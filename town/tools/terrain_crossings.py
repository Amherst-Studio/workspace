"""Fit the exposed side of a road cut to independent point and median heights."""
import numpy as np
import shapely as sh

from check_terrain import WEST, NORTH
from terrain_review import sites, NEIGHBOURS


def targets():
    rows,j,i = sites()
    samples = {}
    for row,ys,xs in zip(rows,j,i):
        for side,y,x in zip(('start_', 'end_'),ys,xs):
            if row[side+'guard'] not in ('D','R'):
                continue
            values = (int(row[side+'dem_mm']),int(row[side+'median_mm']))
            if samples.setdefault((int(y),int(x)),values)!=values:
                raise ValueError(f'Inconsistent survey at {x},{y}')
    return samples


def fit(base,grade,anchors,edits,blocked):
    # A coarse survey mismatch can represent real relief. Only move towards
    # BOTH local observations and never past the nearer of the two.
    samples = targets()
    fixed = set(zip(*anchors))
    y,x = np.array(sorted(samples)).T
    east,south = WEST+x*3,NORTH+y*3
    valid = ~blocked(sh.points(east,south))
    valid &= ~(((east>-2200)&(east<800)&(south>-3400)&(south<2000)) |
               ((east>12800)&(south>9000)))
    points = [(a,b) for a,b in zip(y[valid],x[valid]) if (a,b) not in fixed]
    offsets = {((z-NORTH)//3,(x-WEST)//3):mm for x,z,mm in edits}

    # Half millimetres exactly represent the interpolated 5 cm source
    # and the integer mm adjustments. Maintain the player's 75 cm limit.
    def height(a,b):
        return round(float(base[a,b])*80)*25+2*(int(grade[a,b])+offsets.get((a,b),0))

    for _ in range(6):
        moved = False
        for a,b in points:
            here = height(a,b)
            near = np.array([height(a+u,b+v) for u,v in NEIGHBOURS])
            if max(abs(near[:4]-here))<4000:
                continue
            # Preserve any already steep triangle edge, including diagonals.
            bounds = np.maximum(2980,abs(near-here))
            low,high = max(near-bounds),min(near+bounds)
            # The midpoint minimises the worst of the four cardinal rises.
            target = (min(near[:4])+max(near[:4]))//2
            d,m = samples[a,b]
            low = max(low,min(here,2*max(d,m)))
            high = min(high,max(here,2*min(d,m)))
            move = int((min(high,max(low,target))-here)/2)
            old = offsets.get((a,b),0)
            new = max(-750,min(750,old+move))
            if abs(new)>=25 and abs(new-old)>=2:
                offsets[a,b] = new
                moved = True
        if not moved:
            break
    return [[int(WEST+3*x),int(NORTH+3*y),int(mm)] for (y,x),mm in sorted(offsets.items())]
