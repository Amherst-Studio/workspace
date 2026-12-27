"""Crosby Street T plan.
MEASURED 2024 intersecting ridges and north sheds.
FOUND Esri World Imagery at the site confirms both arms and dark roof.
INFERRED workshop use. MADE UP materials, doors, sash and yard bays.
"""
brick, trim, accent = '#a78062', '#d2c5aa', '#315852'
material, coping = 'block', '#434341'
NAME = 'cloud_street_boxes_02_22'
IDS = ['ma-107285_898668']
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

    for a,c,s in [(-30,-.12,.15),(-.12,5.5,-.15)]:
        roof(-30,3.12,a,c,lambda x,y,k=s:6.18+k*(y+.12),'#434442','roof_seam')
    roof(-30,-7.35,5.5,16,lambda x,y:5.14-.31*(y-5.5),'#55564f')
    roof(-7.35,7.45,5.5,16,lambda x,y:3.95-.14*(y-5.5),'#685957')
    for a,c,k in [(3.12,9.65,.15),(9.65,17.2,-.15)]:
        roof(a,c,-25,5.5,lambda x,y,s=k:8.61+s*(x-9.65),'#414442','roof_seam')
    roof(7.45,17.2,5.5,10.8,lambda x,y:8.02-.3*(y-5.5),'#524e48')
    roof(7.45,17.2,10.8,15,lambda x,y:4.51-.18*(y-10.8),'#705349')
    for a,c,k in [(-25,1,.15),(1,8,-.15)]:
        roof(17.2,28,a,c,lambda x,y,s=k:8.51+s*(y-1),'#494a45','roof_seam')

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
                            jamb = x+side*(width/2-.04)
                            bx(f, jamb-.038, jamb+.038, -.28, -.09, .09, 2.21, trim, "metal")
                        bx(f, x-width/2, x+width/2, -.28, -.09, 2.15, 2.22, trim, "metal")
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

                if edge == 16:
                    windows(2,4.47,6.5,2.14,(2,2))
                    if left < 1 and L > 4:
                        entry(L*.51,1.84)
                        canopy(L*.51,3.55)
                    else:
                        windows(2,1.03,2.89,2.13,(2,1))
                elif edge in (12,17.29) and L > 5:
                    n = max(1,round(L/4.4))
                    windows(n,1.27,3.42,2.78,(3,2))
                    if top > 7:
                        windows(n,4.7,6.41,2.38,(2,1))
                    if edge == 12:
                        for j in (0,1):
                            x = ops[j]['x0'] + 1.39
                            ops[j] = W(x,3.42,.09,4.22,frame=accent,bars=(0,9),glass='#878880',sill=False)
                        entry(L-2.1)
                        ops.pop(n-1)
                        canopy(L-2.1,3)
                elif L > 3:
                    if edge in (0,8,11) and L>4:
                        entry(L/2)
                    else:
                        windows(max(1,round(L/4)), .95, min(top-.31,2.87), 1.65, (1,1))

                wall(f, L, -1.2, top, color, [o for o in ops if o['z1'] < top-.04], lod, slot)
                if max(za, zb)-min(za, zb) > .001:
                    f.poly([(0, 0, top), (L, 0, top), (L, 0, zb-.18), (0, 0, za-.18)], slot, color)
                else:
                    q(f, 0, L, top, za-.18, 0, color, slot)
                f.poly([(0, 0, za-.18), (L, 0, zb-.18), (L, 0, zb), (0, 0, za)], 'metal_panel', coping)

            face(m, start, end, facade)


draw.angle = 29.35
build = turned(draw)
