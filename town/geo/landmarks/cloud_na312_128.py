"""MEASURED Deep asymmetrical west roof, low link and two high east pitches.
FOUND Pale roofs, south path, low strip and stack in state aerials.
INFERRED Recessed porch along the path. MADE UP Posts, upper and lower
windows, siding and service doors. See out/research/na312-128.md.
"""
NAME = 'farm_court_saltbox'
IDS = ['na312-128']
ANGLE, BELT = -5.93, 2.88
TILE, ROOF = 'roof_seam', '#bfc4c3'
SIDING, BODY, TRIM, DOOR = 'clapboard', '#ccc8b6', '#eee7d4', '#425d53'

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

    west, rest = cut([plan], lambda x,y: x+4.5)
    body, back = cut(west, lambda x,y: y-6.29)
    pitch(body, lambda x,y: 9.268+.01*x+.703*y,
          lambda x,y: 9.217+.003*x-.725*y, '#b3babb')
    link, home = cut(rest, lambda x,y: x-.72)
    pitch(link+back, lambda x,y: 2.324-.003*x+.482*y,
          lambda x,y: 7.689-.014*x-.503*y, '#afb4b3')
    mid, end = cut(home, lambda x,y: x-12.27)
    canopy, mid = cut(mid, lambda x,y: y-1.35)
    slope(canopy, lambda x,y: 3.459-.001*x+.452*y, '#d1d2c8')
    north = lambda x,y: 12.126+.002*x-.68*y
    pitch(mid, lambda x,y: 4.754+.002*x+.68*y, north)
    pitch(end, lambda x,y: 5.381+.003*x+.684*y, north, '#cbd0cb')

    def belt(i):
        return 1.95 if i in (2,3,4) else BELT

    # Roofprint extends over the porch. Recess the occupied wall to the path.
    edges = [LineString([p,ring[(i+1)%len(ring)]]) for i,p in enumerate(ring)]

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
            edge = min(range(len(edges)), key=lambda i: edges[i].distance(probe))
            base = np.array([other(*u),other(*v)]) if other else np.array([belt(edge),belt(edge)])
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
        BELT = belt(i)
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
        house.add(f,(*(p+([0,1.44] if i==7 else [0,0])),0),math.atan2(delta[1],delta[0]))

    front(0)
    front(1, [(3,1.2),(10.6,1.01)], grade=-.12, drain=True, vent=7)
    front(2, [(4.7,1.14),(8.3,1.14)], grade=-.27)
    front(3, grade=-.24)
    front(4, grade=-.18)
    front(5, [(1.14,.92)], [3.2], .115)
    front(6)
    front(7, [(1.8,1.24),(4.6,1.24),(9.94,1.25)], [7.4], .32)
    front(8)
    front(9, [(1.46,1.17),(3.95,1.17),(6.42,1.17)], grade=.46, drain=True)
    front(10, [(1.61,1.08),(5.94,1.08)], [3.76], .5)
    front(11, [(1.7,1.1),(5.2,1.1),(9,1.2),(13.6,1.23),(17.6,1.08),(23,.85)], [20.5], .24, True)

    # Porch soffit and raised deck. The narrow sides are the returns.
    # Low upper sash above the porch roof, below the eave of the middle wing.
    f = Mesh()
    for x in (2.48,5.32,8.14,10.91):
        bx(f,x-.59,x+.59,0,.046,4.28,5.38,TRIM,'wood')
        q(f,x-.49,x+.49,4.38,5.28,.065,'#3a4a50','glass')
        if not lod:
            bx(f,x-.64,x+.64,.01,.17,4.22,4.28,TRIM,'wood')
            q(f,x-.49,x+.49,4.8,4.86,.078,TRIM,'wood')
            q(f,x-.024,x+.024,4.38,5.28,.088,TRIM,'wood')
    house.add(f,(0,1.35,0))
    house.box(.725,12.26,-.18,1.26,2.872,2.892,'wood',TRIM)
    house.box(.75,12.24,-.18,1.26,-1.17,.36,'wood','#918477')
    for x in (.86,3.56,6.31,9.16,12.11):
        house.box(x-.075,x+.075,-.14,.01,.36,2.88,'wood',TRIM,skip='du')
        if not lod:
            house.box(x-.12,x+.12,-.17,.05,.36,.64,'wood','#aca897',skip='d')
    house.box(7.33,8.91,-.56,-.18,.05,.24,'stone','#978f84')
    # Paired upper sash along the tall inhabited wing.
    for i, xs in [(9,[1.46,3.95,6.42]),(10,[1.61,5.94]),(11,[1.7,5.2,9,13.6,17.6])]:
        d = ring[(i+1)%12]-ring[i]
        f = Mesh()
        for x in xs:
            q(f,x-.6,x+.6,3.7,5.18,.025,TRIM,'wood')
            q(f,x-.5,x+.5,3.8,5.08,.043,'#394e54','glass')
            if not lod:
                bx(f,x-.66,x+.66,0,.17,3.62,3.7,TRIM,'wood')
                q(f,x-.5,x+.5,4.4,4.46,.069,TRIM,'wood')
                q(f,x-.022,x+.022,3.8,5.08,.078,TRIM,'wood')
        house.add(f,(*ring[i],0),math.atan2(d[1],d[0]))
    # East side of the deep attached wing faces the working yard.
    f = Mesh()
    bx(f,5.97,10.15,0,.095,.1,3.91,'#6a7168','wood')
    if not lod:
        for j in range(10):
            x = 6.05+j*.407
            bx(f,x,x+.385,.1,.139,.15,3.81,'#989887','wood')
        bx(f,2.17,10.57,0,.17,3.94,4.09,'#42443e','metal')
        louvre(f,9.8,1.22,5.5,6.65)
    d = ring[5]-ring[4]
    house.add(f,(*ring[4],0),math.atan2(d[1],d[0]))
    house.box(13.65,14.16,3.73,4.33,7.82,9.36,'brick','#826559')
    house.box(13.6,14.21,3.68,4.38,9.36,9.47,'stone','#959184')
    m.add(house,yaw=a)
