"""Bridge Street School.
MEASURED 2024 gym, shallow classroom ridge and high return wing.
FOUND https://bss.northamptonschools.org/ brick, cream infill and dark school glazing.
INFERRED classroom bands and entrance position. MADE UP rear elevations and plant detail.
"""
brick, trim, accent = '#b4744e', '#ded8c9', '#413f3c'
material, coping = 'brick', '#666461'
NAME = 'cloud_street_boxes_02_10'
IDS = ['ma-107149_897593']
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

    roof(-70, -33, -20, -1.55, lambda x,y: 8.98, '#524f49')
    for a, c, slope in [(-20, -8.25, .147), (-8.25, -1.55, -.147)]:
        roof(-33, 55, a, c, lambda x,y,s=slope: 6.16+s*(y+8.25), '#a7a79e', 'roof_seam')
    roof(0, 35, -1.55, 26.8, lambda x,y: 10.5, '#cbc9bf')
    roof(0, 35, 26.8, 50, lambda x,y: 10.61+.056*(x-16), '#d4d2c9')
    for x,y,z in [(-37, -6, 8.92), (-48, -10, 8.91), (24, 5, 10.45), (22, 39, 10.85)]:
        plant(m, x, y, z, 2, 1.6, 1.12, lod)
    if not lod:
        for j in range(4):
            z = 10.61+.056*(10+j*2-16)
            m.box(10+j*2,11.45+j*2,34,42,z+.09,z+.19,'glass','#303636')
        for j in range(7):
            m.box(12, 21, 4+j*2, 5.4+j*2, 10.54, 10.72, 'glass', '#293539')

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

                if edge == 9:
                    slot, color = 'concrete', '#d6cabc'
                    q(f, .55, L-.55, 1.14, 2.31, .012, DARK)
                    windows(1, 2.52, 4.65, L-1.1, (5,0), '#201f19')
                    if not lod:
                        signband(f, 'BRIDGE STREET' if left == 0 else 'SCHOOL', .6, L-.6, 0, 1.19, 2.28, band='#252524', band_slot='metal')
                    bx(f, 0, L, 0, .14, 4.78, 4.92, '#681910', 'metal')
                elif top > 9 and L > 4:
                    n = max(1, round(L/5))
                    for bottom in (2.02, 5.97):
                        windows(n, bottom, bottom+2.6, 3.94, (4,2), '#635c50')
                    if edge in (0, 3, 13):
                        ops.pop(0)
                        entry(bays(L,n,.28)[0], 2.32)
                        canopy(bays(L,n,.28)[0], 3.4, 3.05)
                elif top > 7 and L > 4:
                    windows(max(1,round(L/4)), 5.4, 7.6, 2.9, (3,1))
                    if edge == 7:
                        entry(L/2,2.3)
                        canopy(L/2,4)
                elif L > 6:
                    n = round(L/4.6)
                    windows(n, 1, 3.65, 3.83, (3,1), DARK)
                    if edge == 6:
                        ops.pop(0)
                        entry(bays(L,n,.28)[0], 2.4)
                        canopy(bays(L,n,.28)[0], 3.6)

                wall(f, L, -1.2, top, color, [o for o in ops if o['z1'] < top-.04], lod, slot)
                if max(za, zb)-min(za, zb) > .001:
                    f.poly([(0, 0, top), (L, 0, top), (L, 0, zb-.18), (0, 0, za-.18)], slot, color)
                else:
                    q(f, 0, L, top, za-.18, 0, color, slot)
                f.poly([(0, 0, za-.18), (L, 0, zb-.18), (L, 0, zb), (0, 0, za)], 'metal_panel', coping)

            face(m, start, end, facade)


draw.angle = 40.5
build = turned(draw)
