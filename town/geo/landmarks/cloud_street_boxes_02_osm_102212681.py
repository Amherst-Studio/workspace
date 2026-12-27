"""Market Street commercial row and rear shops.
MEASURED 2024 three west sheds, low join and two offset east gables.
FOUND https://www.clickworkspace.org/ paired white sash, lime storefront.
INFERRED storefront extents. MADE UP rear fenestration, signage layouts and plant.
"""
brick, trim, accent = '#814e3c', '#e3dfd5', '#365653'
material, coping = 'brick', '#ada491'
NAME = 'cloud_street_boxes_02_11'
IDS = ['osm-102212681']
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

    roof(-30, 2.7, 10.15, 22, lambda x,y: 9.17-.077*x, '#c5c4bb')
    roof(-30, 2.7, -1.5, 10.15, lambda x,y: 7.43-.045*x, '#818078')
    roof(-30, -9.7, -20, -1.5, lambda x,y: 5.12-.03*x, '#bbbcb7')
    roof(-9.7, 2.7, -20, -1.5, lambda x,y: 3.09-.04*x, '#70726b')
    for a,c,s in [(2.7,15,.08),(15,28,-.08)]:
        for u,v,z in [(-20,-4.2,5.14),(-4.2,7,6.16)]:
            roof(a,c,u,v,lambda x,y,k=s,h=z:h+k*(x-15), '#c9c9c5')
    plant(m, -.5, 5, 7.38, 2.1, 2.4, 1.15, lod)
    plant(m, 16, -2, 5.98, 1.7, 1.7, .91, lod)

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

                if edge in (0,1) and L > 4:
                    if top > 9:
                        shop('', '#397373', STONE, .65)
                        for z in (4.1, 7.12):
                            windows(5, z, z+2.13, 1.14, (0,1), '#dbcda8')
                        if not lod:
                            for x in bays(L,14):
                                bx(f,x-.085,x+.085,0,.18,top-.51,top-.15,STONE)
                    elif top > 7:
                        shop('CLICK', '#bab139', DARK, .18)
                        bx(f,L-.24,L-.08,0,.068,.04,3.62,'#bab139','paint')
                        ops[0]['leaf'] = '#383d3c'
                        for z in (3.91, 6.04):
                            windows(4, z, z+1.67, 1.36, (1,1))
                    else:
                        shop('', '#897965', STONE, .2)
                        windows(3, 3.8, 5.25, 1, (0,1))
                elif edge == 9 and L > 5:
                    shop("POP'S PACKAGE" if left > 0 else 'HOSPICE SHOP', '#623830' if left > 0 else accent, '#eee6cc')
                elif edge == 8 and L > 6:
                    windows(2, .7, 3.14, 3.8, (2,0))
                elif L > 3.1:
                    if top > 6.6:
                        windows(max(1,round(L/3)), 4, 5.92, 1.29)
                    if edge in (2,10,11,15) and L > 5:
                        entry(1.6)
                        canopy(1.6,2.8)
                        if L > 8:
                            ops.append(W(L*.68, 2.4, 1.14, 2.84, bars=(2,1)))
                    elif L > 5:
                        windows(round(L/4), .96, 2.59, 1.61)

                wall(f, L, -1.2, top, color, [o for o in ops if o['z1'] < top-.04], lod, slot)
                if max(za, zb)-min(za, zb) > .001:
                    f.poly([(0, 0, top), (L, 0, top), (L, 0, zb-.18), (0, 0, za-.18)], slot, color)
                else:
                    q(f, 0, L, top, za-.18, 0, color, slot)
                f.poly([(0, 0, za-.18), (L, 0, zb-.18), (L, 0, zb), (0, 0, za)], 'metal_panel', coping)

            face(m, start, end, facade)


draw.angle = 40
build = turned(draw)
