"""Elizabeth Street house with offset narrow end and low rear wing.
MEASURED 2024 shallow ridges and rear drop around local y=5.
FOUND Esri World Imagery confirms the jog and attached wing.
INFERRED residential scale. MADE UP siding, trim and entry details.
"""
brick, trim, accent = '#567977', '#eadcc0', '#83462d'
material, coping = 'clapboard', '#dccfb5'
NAME = 'cloud_street_boxes_02_64'
IDS = ['ma-107242_898030']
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

    # Separate shallow gables. Extend the roof skin only beyond the ring.
    def gable(x0,x1,y0,y1,ridge,peak,pitch):
        for a,c,k in [(x0,ridge,pitch),(ridge,x1,-pitch)]:
            z = lambda x,y,s=k:peak+s*(x-ridge)
            roof(a,c,y0,y1,z,'#414441','roof_asphalt')
            border = plan.buffer(.38, join_style=2)
            apron = border.difference(plan).intersection(box(a,y0,c,y1))
            for part in getattr(apron,'geoms',[apron]):
                if part.area < .001:
                    continue
                path = list(orient(part).exterior.coords)
                above = [(x,y,z(x,y)) for x,y in path[:-1]]
                m.poly(above,'roof_asphalt','#414441')
                m.poly([(x,y,h-.14) for x,y,h in reversed(above)],'wood',trim)
                for p,r in zip(path,path[1:]):
                    segment = LineString([p,r])
                    if segment.length < .003 or border.boundary.distance(segment.interpolate(.5,normalized=True))>.001:
                        continue
                    u,v = z(*p),z(*r)
                    m.poly([(*p,u-.14),(*r,v-.14),(*r,v),(*p,u)],'wood',trim)

    gable(-12,9,-16,-6.62,1.8,8.31,.094)
    gable(-12,9,-6.62,4.36,.35,8.46,.099)
    gable(-12,-1.32,4.36,14,-4.56,3.64,.082)
    gable(-1.32,9,4.36,14,1.97,4.16,.073)

    # Rake over the lower roof, with soffit and fascia.
    for a,c in [(-4.58,.35),(.35,5.28)]:
        u,v = [8.46-.099*abs(t-.35) for t in (a,c)]
        path = [(a,4.36,u),(c,4.36,v),(c,4.74,v),(a,4.74,u)]
        m.poly(path,'roof_asphalt','#414441')
        m.poly([(x,y,h-.14) for x,y,h in reversed(path)],'wood',trim)
        for p,r in zip(path,path[1:]+path[:1]):
            if p[0]==r[0]==.35:
                continue
            m.poly([(*p[:2],p[2]-.14),(*r[:2],r[2]-.14),r,p],'wood',trim)
    # Upper sash above the addition, recessed into a trim surround.
    def rear(f,L):
        for x in bays(L,3,.55):
            bx(f,x-.66,x+.66,0,.065,4.99,6.63,trim,'wood')
            q(f,x-.58,x+.58,5.08,6.54,.07,'#39494f','glass')
            bx(f,x-.6,x+.6,.07,.11,5.78,5.85,trim,'wood')
            bx(f,x-.75,x+.75,0,.19,4.86,4.99,trim)
    face(m,(5.21,4.36),(-4.5,4.36),rear)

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

                if edge == 12:
                    if left < 1 and L>3:
                        entry(1.34,1.17)
                        canopy(1.34,2.18,2.83)
                        if not lod:
                            bx(f,.23,2.41,0,1.13,-.11,.07,'#90887a','concrete')
                            for column in (.34,2.29):
                                bx(f,column-.063,column+.063,.91,1.05,.07,2.64,trim,'wood')
                                bx(f,column-.095,column+.095,.88,1.08,.08,.31,accent,'wood')
                        ops.append(W(L-.74,1.02,.88,2.41,bars=(1,1),frame=trim))
                        windows(2,4.19,5.76,1.28,(1,1))
                    elif L > 3:
                        for z in (1.04,4.19):
                            windows(2,z,z+1.57,1.15,(1,1))
                elif edge == 13:
                    if top > 6:
                        for z in (1.04,4.17):
                            windows(max(1,round(L/3)),z,z+1.61,1.34,(1,1))
                    else:
                        windows(2,.94,2.43,1.28,(0,1))
                elif L > 2.1:
                    if edge in (7,10):
                        entry(L/2,1.1)
                    else:
                        n = max(1,round(L/3.24))
                        windows(n,.92,2.51,1.23,(0,1))
                    if top > 6:
                        windows(max(1,round(L/3.24)),4.27,5.85,1.15,(1,1))

                wall(f, L, -1.2, top, color, [o for o in ops if o['z1'] < top-.04], lod, slot)
                if max(za, zb)-min(za, zb) > .001:
                    f.poly([(0, 0, top), (L, 0, top), (L, 0, zb-.18), (0, 0, za-.18)], slot, color)
                else:
                    q(f, 0, L, top, za-.18, 0, color, slot)
                f.poly([(0, 0, za-.18), (L, 0, zb-.18), (L, 0, zb), (0, 0, za)], 'metal_panel', coping)

            face(m, start, end, facade)


draw.angle = 45.35
build = turned(draw)
