"""MEASURED Hipped north end, narrow waist and lower southern drive roof.
FOUND Pale roof and paired eastern drives. INFERRED Single-storey house.
MADE UP Sash positions, lights and trim. See out/research/na312-109.md.
"""
NAME = 'twin_drive_hip'
IDS = ['na312-109']
ANGLE, BELT = -2.6, 2.63
TILE, ROOF = 'roof_asphalt', '#aeaead'
SIDING, BODY, TRIM, DOOR = 'clapboard', '#b8b09e', '#e2dfd2', '#415963'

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

    porch, core = cut([plan], lambda x,y: x+3.54)
    slope(porch, lambda x,y: 3.33+.063*x+.009*y, '#c0c0b9')
    garage, core = cut(core, lambda x,y: y+7.42)
    pitch(garage, lambda x,y: 4.28+.4*x, lambda x,y: 4.95-.4*x, '#a1a29f')
    link, main = cut(core, lambda x,y: y+3.42)
    pitch(link, lambda x,y: 4.15+.32*x, lambda x,y: 4.12-.34*x)
    west = lambda x,y: 4.50+.401*x+.003*y
    east = lambda x,y: 5.45-.419*x-.013*y
    hip = lambda x,y: 9.50+.011*x-.406*y
    w, e = cut(main, lambda x,y: west(x,y)-east(x,y))
    pitch(w, west, hip)
    pitch(e, east, hip)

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

    front(0, [(2,1.3),(6.6,1.5)], [4.2], .12)
    front(1, [(2,1.7)])
    front(2)
    front(3, [(2,1.4),(6,1.8),(9.1,.8),(15.3,1),(24.3,.8)], [12], -.04, True, 20)
    front(4, [(2.1,.84),(6.6,.84)], grade=-.08)
    front(5, grade=.2)
    front(6)
    front(7, [(1.05,.93)], [2.72], .28)
    front(8)
    front(9, [(2.3,2),(6.2,1.14),(10,2.15),(13.4,1),(16.7,1.85)], grade=.18, drain=True)
    # Recess between the drive and the main room, plus sectional drive door.
    p, d = ring[5], ring[6]-ring[5]
    f = Mesh()
    bx(f,1.5,6.7,0,.08,.21,2.57,DOOR,'metal')
    for j in range(5 if not lod else 1):
        z = .23+.46*j
        bx(f,1.58,6.62,.081,.13,z,z+(.438 if not lod else 2.27),TRIM,'wood')
    if not lod:
        for k in range(6):
            q(f,1.77+.81*k,2.4+.81*k,2.13,2.4,.14,'#394951','glass')
        lamp(f,7.14,2)
    house.add(f,(*p,0),math.atan2(d[1],d[0]))
    m.add(house,yaw=a)
