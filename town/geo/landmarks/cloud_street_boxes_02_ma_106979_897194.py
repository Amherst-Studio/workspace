"""Strong Avenue restaurant block.
MEASURED 2024 pale deck and pitched darker half with low service projection.
FOUND https://eathomestead.com/ and OpenStreetMap place Homestead here.
INFERRED two levels. MADE UP fenestration, signs, brickwork and service court.
"""
brick, trim, accent = '#854b3b', '#b9b399', '#263e38'
material, coping = 'brick', '#4e514e'
NAME = 'cloud_street_boxes_02_40'
IDS = ['ma-106979_897194']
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

    roof(-20,15,.15,16,lambda x,y:7.58-.02*y,'#a29c90')
    roof(-20,-10.85,-14,.15,lambda x,y:4.51,'#676864')
    roof(-10.85,15,-14,.15,lambda x,y:7.82+.082*x,'#454949')
    for x,y,w,h in [(2.7,7.1,2.2,3.1),(-8.25,7.3,1.15,2.1),(-3.2,11.5,1.28,1.85)]:
        plant(m,x,y,7.48-.02*y,w,h,.94,lod)
    plant(m,3.9,-4.35,8.03,1.15,1.24,1.12,lod)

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

                if edge == 0:
                    if left > 1:
                        shop('HOMESTEAD', accent, '#ede2be', .34)
                        windows(5,4.24,6.13,1.34,(0,1))
                        canopy(L*.34,2.77,2.83)
                    else:
                        color = '#9b6650'
                        windows(4,4.49,6.65,1.61,(1,2))
                        shop('', '#4e3833', trim, .66)
                        for j in (0,1):
                            canopy(L*(.18+.26*j),2.62,2.8)
                elif L > 3.4:
                    if top > 6:
                        windows(round(L/3.6),4.16,5.91,1.36,(0,1))
                    if edge in (2,6,9):
                        entry(2.45 if L > 9 else 1.34)
                        if L > 7:
                            ops.append(W(L*.69,3.12,.1,3.28,glass='#736d63',bars=(0,8),frame=DARK,sill=False))
                    else:
                        windows(max(1,round(L/4.3)),1.1,2.84,1.98,(1,0))

                wall(f, L, -1.2, top, color, [o for o in ops if o['z1'] < top-.04], lod, slot)
                if max(za, zb)-min(za, zb) > .001:
                    f.poly([(0, 0, top), (L, 0, top), (L, 0, zb-.18), (0, 0, za-.18)], slot, color)
                else:
                    q(f, 0, L, top, za-.18, 0, color, slot)
                f.poly([(0, 0, za-.18), (L, 0, zb-.18), (L, 0, zb), (0, 0, za)], 'metal_panel', coping)

            face(m, start, end, facade)


draw.angle = 48
build = turned(draw)
