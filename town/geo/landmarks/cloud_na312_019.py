"""Leverett solar hall.

MEASURED Spring 2024 B24 long unequal gable, four dropped roofs and vents.
FOUND MassGIS 2025 green sheet metal, dark solar fields split by
maintenance lanes, west court and east service apron.
INFERRED Access sides and equipment use. MADE UP Wall finish, door pattern,
clerestories, mechanical grilles and entrance light. LOOKS UNPROVEN.
"""
import math

import numpy as np
import shapely as sh
from mesh import Mesh


def skin(m, outline, surfaces, plate):
    """Clip surveyed planes at their intersections. Close upstands and rake ends."""
    cells = []
    for region, planes in surfaces:
        for i, (a, b, c) in enumerate(planes):
            face = region
            for j, (u, v, w) in enumerate(planes):
                if i == j:
                    continue
                normal = np.array([a-u, b-v])
                length = np.linalg.norm(normal)
                normal /= length
                mid = normal * ((w-c)/length)
                along = np.array([-normal[1], normal[0]]) * 500
                back = mid - normal * 500
                half = sh.Polygon([mid-along, mid+along, back+along, back-along])
                face = face.intersection(half)
            for poly in sh.get_parts(face):
                if poly.area < .0001:
                    continue
                cells.append((poly, (a, b, c)))
                for t in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
                    tri = sh.get_coordinates(sh.orient_polygons(t))[:-1]
                    m.poly([(x, y, a*x+b*y+c) for x, y in tri], ROOF, TILE)

    # Polygonise the shared edges once. A step has a wall only above its lower plane.
    lines = sh.union_all([f.boundary for f, _ in cells], grid_size=.0001)
    for line in sh.get_parts(lines):
        coords = sh.get_coordinates(line)
        for p, q in zip(coords, coords[1:]):
            d = q-p
            if np.linalg.norm(d) < .001:
                continue
            left = np.array([-d[1], d[0]]) / np.linalg.norm(d)
            def side(sign):
                x, y = (p+q)/2 + sign*left*.001
                for f, (a, b, c) in cells:
                    if sh.contains_xy(f, x, y):
                        return np.array([a,b]) @ np.stack([p,q]).T + c
                return np.array([plate,plate])
            top, low = side(1), side(-1)
            if top.mean() < low.mean():
                p,q = q,p
                top, low = low[::-1], top[::-1]
            if (top-low).max() < .003:
                continue
            low = np.minimum(low, top)
            m.poly([(*p,low[0]),(*q,low[1]),(*q,top[1]),(*p,top[0])], WALL, BODY)
            r = np.array([d[1],-d[0]])*.045/np.linalg.norm(d)
            if (q-p)@d < 0:
                r = -r
            m.poly([(*(p+r),top[0]-.16),(*(q+r),top[1]-.16),
                    (*(q+r),top[1]),(*(p+r),top[0])], 'wood', TRIM)
            m.poly([(*(p+r),top[0]),(*(q+r),top[1]),(*q,top[1]),(*p,top[0])], 'metal', TRIM)


def elevation(m, ring, edge, plate, openings, lod):
    """Wall in edge coordinates. Each opening is centre, width, sill, head, type."""
    start = ring[edge]
    dx, dy = ring[(edge+1)%len(ring)]-start
    length = math.hypot(dx,dy)
    f = Mesh()
    box = f.box
    def panel(a,b,z,h,y,slot,col):
        if h-z > .003 and b-a > .003:
            f.poly([(a,y,z),(b,y,z),(b,y,h),(a,y,h)],slot,col)
    wall = sh.box(0,-1.48,length,plate)
    for x,w,z,h,kind in openings:
        a,b = x-w/2,x+w/2
        assert a>0 and b<length and h<plate, (edge, x, length, h)
        door = kind != 'window'
        if lod:
            panel(a,b,z,h,-.04,'wood' if door else 'glass',DOOR if door else GLASS)
            continue
        wall = wall.difference(sh.box(a,z,b,h))
        for u in [a,b]:
            box(u-.07,u+.07,-.095,.17,z,h,'wood',TRIM)
        box(a-.1,b+.1,-.13,.17,h,h+.1,'wood',TRIM)
        box(a-.09,b+.09,-.18,.17,z-.08,z,'stone' if door else 'wood',TRIM)
        panel(a,b,z,h,.14,'wood' if door else 'glass',DOOR if door else GLASS)
        if door:
            if kind == 'gate':
                for u in np.arange(a+.24,b-.1,.28):
                    box(u-.015,u+.015,.09,.13,z,h,'wood',DOOR)
                box(x-.045,x+.045,.04,.08,z,h,'metal',IRON)
                for rail in (z+.25,h-.25):
                    box(a+.07,b-.07,-.01,.035,rail,rail+.105,'wood',TRIM)
                box(a-.16,b+.16,-.17,-.07,h+.11,h+.19,'metal',IRON)
            else:
                panel(a+.16,b-.16,z+.94,h-.2,.10,'glass',GLASS)
                box(a+.14,b-.14,.04,.09,z+1.46,z+1.5,'wood',TRIM)
                box(b-.18,b-.14,-.04,.12,z+.78,z+1.08,'metal',IRON)
                box(a+.1,b-.1,-.01,.11,h-.13,h-.05,'metal',IRON)
                box(a-.25,b+.25,-.62,-.01,z-.22,z-.08,'concrete','#948c80')
                box(x-.14,x+.14,-.24,-.02,h+.2,h+.32,'metal',IRON)
                box(x-.1,x+.1,-.19,-.04,h+.13,h+.2,'paint','#e6d5ad')
        else:
            box(x-.025,x+.025,.04,.12,z,h,'wood',TRIM)
            box(a+.07,b-.07,.00,.035,(z+h)/2-.03,(z+h)/2+.03,'wood',TRIM)
    for t in sh.get_parts(sh.constrained_delaunay_triangles(wall)):
        f.poly([(x,0,z) for x,z in sh.get_coordinates(sh.orient_polygons(t))[:-1]],WALL,BODY)
    if not lod and length>3:
        box(.08,.19,-.135,-.015,-.55,plate,'metal',IRON)
        box(.06,.21,-.16,-.01,.48,.55,'metal',TRIM)
    m.add(f,(*start,0),math.atan2(dy,dx))


NAME = 'cloud_na312_019'
IDS = ['na312-019']
WALL, BODY, TRIM = 'metal_panel', '#747e71', '#d1cdbb'
ROOF, TILE = 'roof_seam', '#739083'
GLASS, DOOR, IRON = '#3b5056', '#424f46', '#383c3b'


def build(b,lod,m,pieces):
    yaw = math.radians(-18)
    c,s = math.cos(yaw),math.sin(yaw)
    ring = np.array(b['ring']) @ [[c,-s],[s,c]]
    hall = Mesh()
    plan = sh.Polygon(ring)
    south = plan.intersection(sh.box(-4.3,-80,30,-44.25))
    north = plan.intersection(sh.box(-30,61.7,30,80))
    west = plan.intersection(sh.box(-30,32.65,-6.8,61.7))
    dock = plan.intersection(sh.box(17.65,7,26,25))
    main = plan.difference(sh.union_all([south,north,west,dock]))
    skin(hall,plan,[(main,[(.251,-.002,9.67),(-.246,-.001,12.25)]),
                    (south,[(.25,.004,5.19),(-.252,.004,8.94)]),
                    (west,[(.265,-.001,7.36)]),(north,[(0,-.271,22.39)]),
                    (dock,[(-.251,0,10.7)])],3.42)
    # Each rack follows its host pitch, with narrow exposed seams between strings.
    def rack(a,b,y,t,plane):
        u,v,w=plane
        count=1 if lod else max(1,round((b-a)/1.18))
        for i in range(count):
            x=a+i*(b-a)/count
            end=x+(b-a)/count-.046
            hall.poly([(j,k,u*j+v*k+w+.095) for j,k in
                       [(x,y),(end,y),(end,t),(x,t)]],'glass','#273746' if i%3 else '#2e3e4a')
    for y,t in [(-43.5,-12.6),(-10.9,-5),( -2.2,30.2)]:
        rack(-16.55,4.26,y,t,(.251,-.002,9.67))
        rack(6.4,13.04,y,t,(-.246,-.001,12.25))
    rack(-2.9,5.5,-57.8,-45.4,(.25,.004,5.19))
    rack(8.6,14.6,-57.8,-45.4,(-.252,.004,8.94))
    for y in (-18.4,-4.4,36.2,51.5):
        hall.box(4.16,6.33,y-1.05,y+1.05,10.41,12.47,'metal',DOOR)
        hall.box(3.97,6.52,y-1.27,y+1.27,12.44,12.7,ROOF,TILE)
        if not lod:
            for z in np.arange(11.15,12.42,.21):
                hall.box(4.11,6.38,y-1.12,y+1.12,z,z+.082,'metal',TRIM)
    hall.box(-8.7,-6.35,-11.43,-9.26,7.15,10.97,'block','#918b81')
    hall.box(-8.86,-6.2,-11.58,-9.11,10.96,11.14,'metal',IRON)
    # West entrance pavilion, secondary loading at the low south end.
    bays={
        0:[(x,2.7,1.71,3.06,'window') for x in (4,10,16,22,28,34,40,46)],
        2:[(3,3.8,1.36,3.25,'gate'),(9,1.04,1.43,3.39,'door')],
        4:[(x,2.4,2.32,3.18,'window') for x in (4,10,16,22,28,34)],
        7:[(15,1.12,.42,2.52,'door'),(19,4,.41,3.18,'gate')],
        8:[(x,1.68,1.12,2.78,'window') for x in range(3,34,5)],
        10:[(x,2.6,1.4,2.9,'window') for x in range(3,38,5)],
        12:[(1.44,1.47,.96,2.62,'window'),(4,1.38,.28,2.38,'door'),
            (6.23,1.55,.96,2.62,'window')],
        14:[(x,2.55,1.26,2.87,'window') for x in (3,8,13,18,23,28)],
        15:[(4,3.65,-1.24,2.5,'gate'),(12,1.08,-1.23,.87,'door')],
        16:[(x,1.47,.18,1.94,'window') for x in (3,7,11)],
        19:[(3,1.2,-1.2,.9,'door'),(8.34,4.1,-1.21,2.75,'gate'),
            (14,1.88,.1,2.1,'window')],
        20:[(x,2,.36,1.8,'window') for x in (3,8,13,18)]}
    for edge in range(22):
        elevation(hall,ring,edge,3.42,bays.get(edge,[]),lod)
    hall.box(-23.52,-22,-14.28,-6.6,3.06,3.25,'metal',DOOR)
    for y in (-13.92,-6.96):
        hall.box(-23.35,-23.15,y-.11,y+.11,.12,3.09,'metal',TRIM)
    m.add(hall,yaw=yaw)
