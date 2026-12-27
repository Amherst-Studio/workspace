"""MEASURED Offset cross gable with reduced north section of the spine.
FOUND Three dark panel fields and east drive in both MassGIS aerials.
INFERRED Garage on the approach. MADE UP Wall colours, doors, sash layout.
See out/research/na312-119.md.
"""
NAME = 'solar_cross'
IDS = ['na312-119']
ANGLE, BELT = -1.39, 2.39
TILE, ROOF = 'roof_asphalt', '#877973'
SIDING, BODY, TRIM, DOOR = 'clapboard', '#b8ab96', '#e7dfce', '#44564a'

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

    lower, upper = cut([plan], lambda x,y: y-.85)
    pitch(lower, lambda x,y: 5.785+.33*x-.007*y, lambda x,y: 3.931-.336*x+.001*y)
    west = lambda x,y: 5.79+.29*x-.004*y
    east = lambda x,y: 3.463-.321*x+.008*y
    w, e = cut(upper, lambda x,y: west(x,y)-east(x,y))
    slope(w,west)
    south, north = cut(e, lambda x,y: .647*y+.014*x-5.17)
    for patch, z in [(south,lambda x,y: 1.743+.328*y+.008*x),
                     (north,lambda x,y: 6.913-.319*y-.006*x)]:
        spine, wing = cut(patch, lambda x,y: z(x,y)-east(x,y))
        slope(spine,east)
        slope(wing,z)

    def array(x,y,dx,dy,cols,rows,plane,color):
        for i in range(cols):
            for j in range(rows):
                u,v = x+i*dx,y+j*dy
                for inset,h,tone in [(0,.115,'#84898b'),(.057,.132,color)]:
                    house.poly([(a,b,plane(a,b)+h) for a,b in
                                [(u+inset,v+inset),(u+dx-inset,v+inset),
                                 (u+dx-inset,v+dy-inset),(u+inset,v+dy-inset)]],
                               'metal_panel',tone)
    # Three different orientations, including a shortened bottom course.
    for j in range(7):
        y = -2.36+j*1.57
        plane = west if y>.7 else lambda x,y: 5.785+.33*x-.007*y
        array(-6.91 if j==0 else -7.98,y,1.07,1.57,2 if j==0 else 3,1,plane,'#435264')
    array(-2.3,-11.94,1.32,1.57,2,3,lambda x,y: 3.931-.336*x+.001*y,'#29333c')
    array(2.87,3.69,1.56,2.86,4,1,lambda x,y: 1.16+.485*y+.008*x,'#485969')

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

    front(0, [(1.9,.93),(5.8,1.21),(11.2,.9),(15,1.84),(19.8,1)], [8.3], .01, True)
    front(1, [(2,1.24)], grade=-.1)
    front(2)
    front(3, [(1.91,1.23),(6.3,1.84),(10,.81),(16.6,1.24),(19,1.03)], [13.4], .05, True, 4.4)
    front(4, [(2,1.2),(5.4,1.81),(9,1.21)], grade=.11)
    front(5, [(1.6,1),(4.3,1.91),(8,1.22),(11.7,1.82),(14,1.23)], grade=.18, drain=True)
    front(6, [(4.32,1.83),(6.74,1.1)], [1.68], .185)
    front(7, grade=.16)
    f = Mesh()
    bx(f,1.93,6.84,0,.102,.17,2.63,DOOR,'wood')
    if not lod:
        for j in range(5):
            z = .21+.47*j
            bx(f,2,6.77,.11,.155,z,z+.442,TRIM,'metal')
        for j in range(5):
            q(f,2.18+j*.917,2.91+j*.917,2.16,2.42,.167,'#394750','glass')
        lamp(f,1.48,2)
        lamp(f,7.31,2)
    d = ring[0]-ring[7]
    house.add(f,(*ring[7],0),math.atan2(d[1],d[0]))
    m.add(house,yaw=a)
