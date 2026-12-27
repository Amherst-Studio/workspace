"""Strong Avenue mixed commercial block.
MEASURED 2024 steep rear pitch, main deck and high plant room.
FOUND https://mulinosrestaurant.com/ and https://honeynorthampton.com/ plus OSM.
INFERRED storey count. MADE UP storefront designs and masonry details.
"""
brick, trim, accent = '#814d43', '#e0ceac', '#3b444c'
material, coping = 'brick', '#424341'
NAME = 'cloud_street_boxes_02_13'
IDS = ['ma-107053_897128']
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

    roof(-1.15,12,-12,10,lambda x,y:13.27+.08*x,'#484945')
    roof(-3.84,-1.15,-12,-3.95,lambda x,y:13.48+.36*x,'#5d5c57')
    roof(-10,-1.15,-3.95,-1.92,lambda x,y:8.61+1.04*(y+1.92),'#6b6a60')
    roof(-10,-3.84,-12,-3.95,lambda x,y:6.7+.91*(y+3.95),'#6b6a60')
    roof(-10,-1.15,-1.92,1.73,lambda x,y:9.81,'#74726d')
    roof(-14.18,-10,-4,1.73,lambda x,y:9.81+.69*(y-1.73),'#504d4a','roof_asphalt')
    roof(-14.18,-1.15,1.73,10,lambda x,y:9.81-.685*(y-1.73),'#504d4a','roof_asphalt')
    for a,c,k in [(-4,1.88,.61),(1.88,10,-.61)]:
        roof(-18,-14.18,a,c,lambda x,y,s=k:8.58+s*(y-1.88),'#514b48','roof_asphalt')
    m.box(-12,-10.84,3.1,4.31,7.79,10.32,'brick',brick,'d')
    m.box(.39,3.47,-4.72,-.94,13.12,15.04,'metal_panel','#afa99a','d')
    plant(m,4.78,2.65,13.46,2.39,1.96,1.13,lod)
    plant(m,5.5,-4.64,13.54,.86,1.94,1.77,lod)
    plant(m,6.15,-8.98,13.63,1.24,.87,1.22,lod)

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
                    for k in range(3):
                        windows(6,4.36+3.02*k,6.39+3.02*k,1.49,(1,1))
                    for j,label in enumerate(("MULINO'S",'HONEY')):
                        a = j*L/2
                        x = a+L*(.37 if j==0 else .13)
                        entry(x,1.86)
                        canopy(x,2.64,2.83)
                        l,r = (a+.41,x-1.25) if j==0 else (x+1.25,L-.41)
                        ops.append(W((l+r)/2,r-l,.61,2.99,bars=(3,1),frame=accent,head=None))
                        if not lod:
                            signband(f,label,a+.23,a+L/2-.23,0,3.11,3.91,band=['#633331','#403629'][j],color=['#f4e1b9','#e8ae37'][j])
                    bx(f,0,L,0,.15,12.98,13.29,trim)
                    if not lod:
                        for x in bays(L,22):
                            bx(f,x-.09,x+.09,0,.12,12.7,12.98,trim)
                elif L > 2.9:
                    n = max(1,round(L/3.28))
                    for z in (4.21,7.12,10.08):
                        if top > z+2:
                            windows(n,z,z+1.92,1.24,(0,1))
                    if edge in (3,7,11) and L > 5:
                        entry(1.72)
                        canopy(1.72,2.63)
                        ops.append(W(L*.71,1.72,1.14,2.72,bars=(2,1)))
                    else:
                        windows(n,1.1,2.83,1.24,(1,1))

                wall(f, L, -1.2, top, color, [o for o in ops if o['z1'] < top-.04], lod, slot)
                if max(za, zb)-min(za, zb) > .001:
                    f.poly([(0, 0, top), (L, 0, top), (L, 0, zb-.18), (0, 0, za-.18)], slot, color)
                else:
                    q(f, 0, L, top, za-.18, 0, color, slot)
                f.poly([(0, 0, za-.18), (L, 0, zb-.18), (L, 0, zb), (0, 0, za)], 'metal_panel', coping)

            face(m, start, end, facade)


draw.angle = 51
build = turned(draw)
