"""MEASURED Broken west pitch, narrow link, stepped paired east ridges.
FOUND Light west metal and darker house roofs, projecting south bay.
INFERRED Drive access. MADE UP Entry, sliding leaf, siding and fenestration.
See out/research/na312-122.md.
"""
NAME = 'orchard_broken_pitch'
IDS = ['na312-122']
ANGLE, BELT = -14.16, 2.38
TILE, ROOF = 'roof_asphalt', '#706c67'
SIDING, BODY, TRIM, DOOR = 'clapboard', '#a09c87', '#ddd8c7', '#793f32'

import math
import os
import sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import split, polygonize, unary_union
from shapely.geometry.polygon import orient
from mesh import Mesh
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import wall, W, bx, q, downpipe, lamp, louvre, shade


def build(b, lod, m, pieces):
    a = math.radians(ANGLE)
    rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    ring = np.array(b['ring']) @ rot
    plan = Polygon(ring)
    house = Mesh()
    planes = []

    def cut(parts, line):
        # Divide on a measured slope break or the intersection of pitches.
        c = line(0, 0)
        u = np.array([line(1, 0)-c, line(0, 1)-c])
        mid = -c*u/(u@u)
        tangent = np.array([u[1], -u[0]])*100/np.linalg.norm(u)
        blade = LineString([mid-tangent, mid+tangent])
        sides = [], []
        for part in parts:
            for p in split(part, blade).geoms:
                if p.area > 1e-6:
                    sides[int(line(*p.representative_point().coords[0]) > 0)].append(p)
        return sides

    def slope(parts, z, tone=ROOF):
        planes.extend((p, z, tone) for p in parts)

    def pitch(parts, left, right, tone=ROOF):
        low, high = cut(parts, lambda x,y: left(x,y)-right(x,y))
        slope(low, left, tone)
        slope(high, right, tone)

    west, rest = cut([plan], lambda x,y: x+3.28)
    aisle, tall = cut(west, lambda x,y: x+9.88+.037*y)
    slope(aisle, lambda x,y: 7.338+.33*x+.012*y, '#a4a8aa')
    pitch(tall, lambda x,y: 10.823+.681*x+.025*y,
          lambda x,y: 2.172-.699*x-.016*y, '#aeb2b4')
    link, rest = cut(rest, lambda x,y: x-3.64)
    pitch(link, lambda x,y: 3.204+.565*y+.031*x,
          lambda x,y: 6.652-.617*y-.005*x, '#828078')
    mid, end = cut(rest, lambda x,y: x-8.32)
    front_bay, end = cut(end, lambda x,y: y+2.72)
    slope(front_bay, lambda x,y: 3.61+.04*x+.181*y)
    pitch(end, lambda x,y: 6.618+.797*y+.011*x,
          lambda x,y: 9.11-.797*y-.003*x)
    porch, mid = cut(mid, lambda x,y: y+.85)
    slope(porch, lambda x,y: 3.66+.017*x+.302*y, '#87817a')
    pitch(mid, lambda x,y: 4.075+.013*x+.799*y,
          lambda x,y: 8.411-.021*x-.727*y, '#625f59')

    # Node adjoining planes before closing their exposed edges.
    for cell in polygonize(unary_union([p.boundary for p,_,_ in planes])):
        if cell.area < 1e-6 or not plan.covers(cell.representative_point()):
            continue
        z, tone = next((z,t) for p,z,t in planes if p.covers(cell.representative_point()))
        pts = list(orient(cell).exterior.coords)
        house.poly([(*v,z(*v)) for v in list(orient(cell.simplify(.00001)).exterior.coords)[:-1]],
                   TILE, tone)
        for u,v in zip(pts,pts[1:]):
            delta = np.subtract(v,u)
            length = np.linalg.norm(delta)
            if length < .0001:
                continue
            normal = np.array([delta[1],-delta[0]])/length
            probe = Point(np.add(u,v)/2+normal*.00003)
            other = next((h for p,h,_ in planes if p.covers(probe)), None)
            top = np.array([z(*u),z(*v)])
            base = np.array([other(*u),other(*v)]) if other else np.array([BELT,BELT])
            if max(top-base) < .00001:
                continue
            if min(top-base) < -.00001:
                k = (top-base)[0]/((top-base)[0]-(top-base)[1])
                j = int(top[1] < base[1])
                crossing = u+k*delta
                top[j] = base[j] = top[0]+k*(top[1]-top[0])
                if j:
                    v = crossing
                else:
                    u = crossing
            face = [(*u,base[0]),(*v,base[1])]
            if top[1]-base[1] > .00001:
                face.append((*v,top[1]))
            if top[0]-base[0] > .00001:
                face.append((*u,top[0]))
            house.poly(face, SIDING, BODY)
            if other is None and not lod:
                d = normal*.065
                house.poly([(*(u+d),top[0]-.15),(*(v+d),top[1]-.15),
                            (*(v+d),top[1]),(*(u+d),top[0])], 'wood', TRIM)
                house.poly([(*u,top[0]),(*(u+d),top[0]),(*(v+d),top[1]),(*v,top[1])], TILE,tone)

    def front(i, windows=(), doors=(), grade=0, drain=False, vent=None):
        p = ring[i]
        delta = ring[(i+1)%len(ring)]-p
        length = np.linalg.norm(delta)
        f = Mesh()
        openings = [W(x,w,.86+grade,2.19+grade,bars=(3 if w>1.6 else 1,1),
                      frame=TRIM,head=None,depth=.16) for x,w in windows]
        for x in doors:
            openings.append(W(x,1.1,.08+grade,2.18+grade,door=True,
                              depth=.21,leaf=DOOR,frame=TRIM))
        wall(f,length,-1.2,BELT,BODY,openings,lod,SIDING)
        if not lod:
            bx(f,.01,length-.01,0,.026,-1.19,grade+.035,'#827f76','concrete')
            for x in (.075,length-.075):
                bx(f,x-.06,x+.06,.002,.05,grade+.04,BELT,TRIM,'wood')
            for x,w in windows:
                for sign in (-1,1):
                    c = x+sign*(w/2+.045)
                    bx(f,c-.04,c+.04,0,.062,grade+.86,grade+2.2,TRIM,'wood')
                bx(f,x-w/2-.12,x+w/2+.12,0,.084,grade+2.2,grade+2.29,TRIM,'wood')
            for x in doors:
                bx(f,x-.79,x+.79,0,.86,grade-.19,grade+.075,'#999386','concrete')
                for sign in (-1,1):
                    c = x+sign*.625
                    bx(f,c-.071,c+.071,0,.085,grade+.08,grade+2.22,TRIM,'wood')
                bx(f,x-.78,x+.78,0,.14,grade+2.23,grade+2.36,TRIM,'wood')
                lamp(f,x+.91,grade+1.88)
            if drain:
                downpipe(f,.24,BELT-.28)
            if vent:
                louvre(f,vent,.67,1.55+grade,2.12+grade)
        house.add(f,(*p,0),math.atan2(delta[1],delta[0]))

    front(0, [(4,1),(8.2,.85),(12.6,1.1)], grade=-.19, drain=True)
    front(1, [(2,1.23)], grade=-.12)
    front(2, [(3.1,1.15)], [7], .1)
    front(3, [(1.7,1.17),(5.2,1.62)], grade=.18)
    front(4)
    front(5, [(2,1.89)], grade=.18)
    front(6)
    front(7, [(2.1,2.23)], grade=.18)
    front(8)
    front(9, [(1.86,1.38)], grade=.18)
    front(10, [(1.61,1.05),(5.23,1.07)], [3.41], .19)
    front(11, [(1.9,1.3),(6.1,.93),(9.7,1.54),(15.1,1),(22.4,.91),(26.2,.91)], [18.4], .07, True, 12)
    # West wing broad sliding door under the tall part of the broken gable.
    f = Mesh()
    bx(f,6.08,10.21,0,.085,.09,3.5,'#595854','wood')
    if not lod:
        for j in range(14):
            x = 6.13+j*.29
            bx(f,x,x+.27,.086,.132,.12,3.41,'#89867a','wood')
        bx(f,3.45,10.8,0,.17,3.5,3.62,'#5d5f60','metal')
        louvre(f,8.42,1.14,4.3,5.17)
    d = ring[2]-ring[1]
    house.add(f,(*ring[1],0),math.atan2(d[1],d[0]))
    # Accent window on east gable.
    f = Mesh()
    q(f,2.68,4.18,4.3,5.85,.031,TRIM,'wood')
    for x in (2.78,3.47):
        q(f,x,x+.6,4.39,5.75,.05,'#374a52','glass')
    d = ring[11]-ring[10]
    house.add(f,(*ring[10],0),math.atan2(d[1],d[0]))
    m.add(house,yaw=a)
