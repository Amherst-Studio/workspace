"""MEASURED Parallel tall gables with low connector, east cross ridge.
FOUND Hedge enclosure and contrasting grey west wing in both orthos.
INFERRED South-facing access. MADE UP Openings, siding, service fittings.
See out/research/na312-118.md.
"""
NAME = 'hedge_court'
IDS = ['na312-118']
ANGLE, BELT = -12.97, 2.62
TILE, ROOF = 'roof_asphalt', '#b4b3a9'
SIDING, BODY, TRIM, DOOR = 'clapboard', '#b9b4a6', '#e0ddcd', '#4e6158'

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

    barn, rest = cut([plan], lambda x,y: x+5.97)
    pitch(barn, lambda x,y: 13.958+.629*x+.002*y,
          lambda x,y: 1.056-.604*x-.01*y, '#797e84')
    link, east = cut(rest, lambda x,y: x-1.33)
    pitch(link, lambda x,y: 3.52+.24*y, lambda x,y: 5.09-.239*y)
    west = lambda x,y: 2.682+.648*x+.017*y
    right = lambda x,y: 12.464-.676*x-.021*y
    shed = lambda x,y: 8.997-.37*x-.015*y
    w, e = cut(east, lambda x,y: west(x,y)-right(x,y))
    slope(w, west)
    inner, outer = cut(e, lambda x,y: shed(x,y)-right(x,y))
    # The shallower east extension carries a transverse gable.
    for parts, base in [(inner,right),(outer,shed)]:
        cross, tip = cut(parts, lambda x,y: x-13.75)
        slope(tip, base)
        south = lambda x,y: 5.233-.031*x+.671*y
        north = lambda x,y: 9.066+.001*x-.649*y
        s, n = cut(cross, lambda x,y: south(x,y)-north(x,y))
        for side, z in [(s,south),(n,north)]:
            valley, wing = cut(side, lambda x,y: z(x,y)-base(x,y))
            slope(valley, base)
            slope(wing, z, '#a7a99f')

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

    front(0, [(2.1,1.24)])
    front(1, [(2,.89),(6.7,.89)], drain=True)
    front(2, [(3,1.05),(8,.91)], [12.55], -.02, True, 5)
    front(3, grade=.04)
    front(4, [(3,.92)], [6.1], .15)
    front(5, [(1.75,1.48),(6.48,1.21),(10.3,1.81),(15.5,1.84),(19.9,1.28)], [4.3,13.1], .17, True)
    front(6, [(1.8,1.08),(4.7,1.9),(7.7,1.08)], grade=.1)
    front(7, [(2,1.31),(6.1,1.05),(10,1.72),(15,.91),(20,1.07)], [17.5], .07, True, 12.7)
    # Two vehicle leaves below the darker gable.
    p, d = ring[3], ring[4]-ring[3]
    f = Mesh()
    for x in (2.65,7.05):
        bx(f,x-1.86,x+1.86,0,.062,.07,3.39,DOOR,'wood')
        if not lod:
            for j in range(7):
                z = .1+.46*j
                bx(f,x-1.75,x+1.75,.063,.11,z,z+.432,TRIM,'wood')
            for k in range(4):
                q(f,x-1.55+.81*k,x-.88+.81*k,2.49,2.73,.124,'#36464d','glass')
    if not lod:
        lamp(f,4.85,2.53)
        louvre(f,4.85,1.18,4.5,5.57)
    house.add(f,(*p,0),math.atan2(d[1],d[0]))
    m.add(house,yaw=a)
