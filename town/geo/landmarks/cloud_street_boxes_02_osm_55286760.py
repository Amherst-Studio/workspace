"""Clipped Main and Strong corner with apartments above Local Burger.
MEASURED 2024 roof falls towards service alley.
FOUND https://northampton.live/businesses/local-burger and OSM shop position.
INFERRED four floors. MADE UP masonry, sash, cornice and retail bays.
"""
brick, trim, accent = '#8a503c', '#d1bc91', '#234945'
material, coping = 'brick', '#554239'
NAME = 'cloud_street_boxes_02_35'
IDS = ['osm-55286760']
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import math
from shapely.geometry import Polygon, box, LineString
from shapely.geometry.polygon import orient
from old_campus_common import (uv, turned, face, wall, W, bays, bx, q, plant, shade, DARK, STONE)
from letters import signband


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], draw.angle)
    plan = Polygon(ring)
    sections = []

    def roof(x0, x1, y0, y1, z, finish, slot='roof_membrane'):
        # Clip each surveyed plane to the original wall line.
        shape = plan.intersection(box(x0, y0, x1, y1))
        for part in getattr(shape, 'geoms', [shape]):
            if part.area < .001:
                continue
            part = orient(part)
            sections.append((part, z))
            m.poly([(x, y, z(x, y)) for x, y in list(part.exterior.coords)[:-1]], slot, finish)

    roof(-12,12,-14,16,lambda x,y:13.88+.082*y,'#bcbcb6')
    plant(m,2.4,-3.4,13.48,1.45,1.22,.88,lod)
    plant(m,-5.8,-8.1,13.13,1.2,1.45,.93,lod)

    # Close changes in height from the high side, splitting at crossings.
    for region, height in sections:
        for other, low in sections:
            if region is other:
                continue
            joint = region.boundary.intersection(other.boundary)
            for line in getattr(joint, 'geoms', [joint]):
                if line.length < .005:
                    continue
                a, c = list(line.coords)[::len(line.coords)-1]
                if not region.exterior.project(line.interpolate(.51, normalized=True)) > region.exterior.project(line.interpolate(.49, normalized=True)):
                    a, c = c, a
                da, dc = height(*a)-low(*a), height(*c)-low(*c)
                if max(da, dc) < .003:
                    continue
                if da*dc < 0:
                    mid = tuple(u+(v-u)*da/(da-dc) for u, v in zip(a, c))
                    if da < 0:
                        a = mid
                    else:
                        c = mid
                path = [(*a, low(*a)-.04), (*c, low(*c)-.04), (*c, height(*c)), (*a, height(*a))]
                m.poly(path, material, brick)

    for edge, (a, c) in enumerate(zip(ring, ring[1:]+ring[:1])):
        line = LineString([a, c])
        cuts = {0., line.length}
        for region, height in sections:
            for x, y in region.exterior.coords:
                from shapely.geometry import Point
                p = Point(x, y)
                if line.distance(p) < .0001:
                    cuts.add(line.project(p))
        cuts = sorted(cuts)
        for left, right in zip(cuts, cuts[1:]):
            if right-left < .002:
                continue
            center = line.interpolate((left+right)/2)
            height = next(h for region, h in sections if region.distance(center) < .0001)
            start, end = (line.interpolate(d).coords[0] for d in (left, right))
            za, zb = height(*start), height(*end)

            def facade(f, L):
                top = min(za, zb)-.23
                ops = []
                color = shade(brick, 1-.018*(edge % 3))
                slot = material

                def windows(n, bottom, head, width, bars=(1, 1), frame=trim, margin=.28):
                    for j, x in enumerate(bays(L, n, margin)):
                        ops.append(W(x, min(width, (L-2*margin)/n-.32), bottom, head,
                                     bars=bars, frame=frame, depth=.17, head=None,
                                     glass=['#32434a', '#405056', '#394349'][j % 3]))

                def entry(x, width=1.2, leaf=accent):
                    ops.append(W(x, width, .08, 2.22, door=True, leaf=leaf, depth=.29))
                    if not lod:
                        bx(f, x-width/2-.1, x+width/2+.1, 0, .17, -.06, .075, STONE)
                        bx(f, x-.17, x+.17, -.25, -.16, 2.07, 2.14, DARK, 'metal')
                        for side in (-1, 1):
                            jamb = x+side*(width/2-.052)
                            bx(f, jamb-.038, jamb+.038, -.28, -.09, .09, 2.14, trim, "metal")
                        bx(f, x-width/2, x+width/2, -.28, -.09, 2.14, 2.21, trim, "metal")
                        if x+width/2+.5 < L:
                            lamp = x+width/2+.32
                            bx(f,lamp-.11,lamp+.11,0,.1,2.24,2.52,DARK,"metal")
                            bx(f,lamp-.085,lamp+.085,.1,.14,2.26,2.43,"#e7d5ab","lit_glass")

                def canopy(x, w, z=2.84):
                    bx(f, x-w/2, x+w/2, 0, 1.12, z-.19, z, accent, 'metal_panel')
                    if not lod:
                        bx(f, x-w/2, x+w/2, 1.12, 1.16, z-.22, z, trim, 'metal')

                def shop(label, panel, letters, door=.25):
                    x = L*door
                    entry(x, 1.36, panel)
                    for l, r in [(.27, x-.85), (x+.85, L-.27)]:
                        if r-l > .5:
                            ops.append(W((l+r)/2, r-l, .43, 2.77, frame=trim,
                                         bars=(int((r-l)/1.3), 0), depth=.21, head=None))
                    if not lod and label:
                        signband(f, label, .24, L-.24, 0, 2.9, 3.62, band=panel, color=letters)
                    else:
                        bx(f, .24, L-.24, 0, .07, 2.9, 3.62, panel, 'paint')

                if edge in (0,1):
                    color = '#9a6a4f'
                    for z in (4.32,7.18,10.04):
                        windows(1,z,z+1.96,.78,(0,1),margin=.19)
                    if edge == 1:
                        entry(L/2,1.01)
                elif L > 4:
                    n = {2:5,3:3,5:5,6:7}[edge]
                    if edge != 3:
                        for row in range(3):
                            z = 4.32+2.86*row
                            windows(n,z,z+1.96,1.53 if edge==2 else 1.21,(1 if edge==2 else 0,1))
                        bx(f,0,L,0,.12,3.81,4.03,trim)
                    if edge == 2:
                        shop('LOCAL BURGER', '#7d2822', '#fff0ce', .41)
                        for x in bays(L,5):
                            canopy(x,2.86,2.84)
                        if not lod:
                            bx(f,0,L,0,.22,13.81,14.12,trim)
                            for x in bays(L,18):
                                bx(f,x-.1,x+.1,0,.18,13.35,13.81,trim)
                    elif edge == 6:
                        for j,x in enumerate(bays(L,n,.28)):
                            if j in (1,5):
                                entry(x,1.92)
                                canopy(x,2.67)
                            else:
                                ops.append(W(x,2.44,.55,3.11,bars=(1,1),frame=accent,head=None))
                        if not lod:
                            for x in bays(L,8,.11):
                                bx(f,x-.12,x+.12,0,.08,.03,3.76,trim)
                    elif edge == 5:
                        entry(2)
                        windows(3,1.2,2.97,1.22,(0,1),margin=3.2)
                        canopy(2,2.81)

                wall(f, L, -1.2, top, color, [o for o in ops if o['z1'] < top-.04], lod, slot)
                if max(za, zb)-min(za, zb) > .001:
                    f.poly([(0, 0, top), (L, 0, top), (L, 0, zb-.18), (0, 0, za-.18)], slot, color)
                else:
                    q(f, 0, L, top, za-.18, 0, color, slot)
                f.poly([(0, 0, za-.18), (L, 0, zb-.18), (L, 0, zb), (0, 0, za)], 'metal_panel', coping)

            face(m, start, end, facade)


draw.angle = 46
build = turned(draw)
