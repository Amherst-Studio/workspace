"""Bake the Fort River reach in Amherst. Coordinates in east/south metres.

Water and collision share the game's 3 m grid. At road crossings we preserve
the original road heights and store the submerged bed separately. Depth and
unmeasured deck geometry are design estimates, not hydrographic measurements.
"""
import argparse
import json
from math import ceil, floor, hypot, sin, cos, isfinite
from pathlib import Path
import struct

import bake
from roads import crossings
from stage import profile


def smooth(t):
    t = max(0., min(1., t))
    return t*t*(3-2*t)


def project(path, levels):
    """Project grid nodes onto the nearest segment within the riparian strip."""
    nearest = {}
    distance = 0.
    plants = []
    for k, ((x,s,w), (u,v,r)) in enumerate(zip(path, path[1:])):
        length = hypot(u-x,v-s)
        if not 0 < length < 8:
            raise ValueError(('station spacing', k, length))
        dx, ds = (u-x)/length, (v-s)/length
        if k%2 == 0:
            plants.append((x,s,dx,ds,w,levels[k]))
        margin = max(w,r)+13
        for i in range(floor((x-margin)/3), ceil((x+margin)/3)+1):
            for j in range(floor((s-margin)/3), ceil((s+margin)/3)+1):
                a,b = 3*i-x,3*j-s
                t = max(0.,min(length,a*dx+b*ds))
                d = hypot(a-t*dx,b-t*ds)
                if d >= nearest.get((i,j),(margin,))[0]:
                    continue
                y = levels[k]+(levels[k+1]-levels[k])*t/length
                nearest[i,j] = d,distance+t,dx*b-ds*a,w+(r-w)*t/length,y
        distance += length
    return distance, nearest, plants


def bake_fort(folder):
    from course import course
    atlas = json.loads((bake.HERE/'atlas.json').read_bytes())
    ground = bake.Ground(folder)
    lines,widths = bake.structures._sources(atlas)
    route = course(atlas)
    hits = crossings(route,lines)
    roads = bake.Roads(lines,widths)
    levels = profile(route, ground.height, [(h['x'],h['south'],18) for h in hits])
    if any(a+1e-5 < b for a,b in zip(levels,levels[1:])):
        raise ValueError('Uphill centreline')
    length, nearest, plants = project(route,levels)
    print('Fort metres, stations, datum',round(length),len(route),levels[0],levels[-1])
    decks = []
    for h in hits:
        x,s,dx,ds = (h[k] for k in ('x','south','dx','ds'))
        d,t,cross,width,y = nearest[round(x/3),round(s/3)]
        print(h['road'],h['name'],h['kind'],*(round(v,2) for v in (x,s,dx,ds,t,width,y,ground.height(x,s)-y)))
        if hypot(x-828,s-3564)<14:
            continue  # Norwottuck has its own trail, deck and collision
        span = width*2+10
        # Match the three inventoried road widths in the atlas. South
        # East Street uses the local pavement width beside the twin arch.
        breadth = max(5., -2*roads.clearance(x,s))
        for site in atlas['structures']:
            key = site['id']
            if key in ('A08003','A08005','A08006') and hypot(x-site['xy'][0],s-site['xy'][1])<12:
                measured, breadth, _ = bake.BRIDGES[key]
                span = max(span,measured)
        decks.append((x,s,dx,ds,span,breadth))

    nodes, wet = {}, set()
    for (i,j),(d,t,cross,w,y) in nearest.items():
        x,s = i*3,j*3
        original = ground.node(i,j)
        gap = roads.clearance(x,s)
        # Offset the two shores independently. Alternate shallow riffles,
        # gravel shelves and longer pools, retaining a deep central lane.
        sign = 1 if cross>0 else -1
        w += .49*sin(t*.22+sign)+.57*cos(t*.087-sign)+.3*sin(t*.61+sign*2)
        w = max(4.4,w)
        depth = 1.81+.17*sin(t*.067)+.13*sin(t*.027)
        shelf = .68+.085*sin(t*.051)*sign
        bed = y-depth+(depth-.32)*smooth((d/w-.38)/(shelf-.38))
        bed += .62*smooth((d/w-shelf)/(1.22-shelf))
        bed += .055*sin(x*1.12+s*.61)*smooth(d/w)
        bank = max(0.,d-w)
        bed += min(1.6,bank*.22)
        weight = 1-smooth((bank-1.7)/7.5)
        near = any(abs((x-a)*dx+(s-b)*ds)<span/2 and
                   abs((x-a)*ds-(s-b)*dx)<breadth/2+4
                   for a,b,dx,ds,span,breadth in decks)
        protected = near and gap<3.5
        if not protected and hypot(x-828,s-3564)>17:
            weight *= smooth(gap/4)
        bed = original+(bed-original)*weight
        if abs(original-bed)>22 or not isfinite(bed+y):
            raise ValueError(('grade',i,j,bed,original))
        nodes[i,j] = [bed,y,cross/6,t/6,2 if protected else 0]
        if bed<y and d<w+2:
            wet.add((i,j))
    for i,j in wet:
        for a,b in ((i,j),(i-1,j),(i,j-1),(i-1,j-1)):
            if all(p in nodes for p in ((a,b),(a+1,b),(a,b+1),(a+1,b+1))):
                nodes[a,b][-1] |= 1
    return nodes, plants, decks, route


def encode(nodes,plants,decks):
    out = bytearray(struct.pack('<4siii',b'FRT1',len(nodes),len(plants),len(decks)))
    for (i,j),values in sorted(nodes.items()):
        out.extend(struct.pack('<hhffffB',i,j,*values))
    for row in plants+decks:
        out.extend(struct.pack('<6f',*row))
    return bytes(out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('terrain',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    nodes, plants, decks, _ = bake_fort(args.terrain)
    payload = encode(nodes,plants,decks)
    with args.output.open('xb') as f:
        f.write(payload)
    print('Wrote',len(payload),'bytes')
