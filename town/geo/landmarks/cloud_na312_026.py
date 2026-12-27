"""Leverett steep central roof, cross wings and lower garage.

MEASURED B24 main pitch 1.16, garage 0.50, east catslide 0.457, south
skirt 0.45 and secondary transverse ridges. FOUND MassGIS 2025 grey
roof and apron on east. INFERRED Drive approach and service wing use.
MADE UP Clapboards, sash arrangement, garage doors, lights, trim.
LOOKS UNPROVEN. See research for evidence and residuals.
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
            if np.max(abs(top-low)) < .003:
                continue
            # Split a flashing where two pitches exchange vertical order.
            def cheek(a,b,upper,lower):
                if upper.mean() < lower.mean():
                    a,b = b,a
                    upper,lower = lower[::-1],upper[::-1]
                points = [(*a,lower[0]),(*b,lower[1])]
                if upper[1]-lower[1]>.0005:
                    points.append((*b,upper[1]))
                if upper[0]-lower[0]>.0005:
                    points.append((*a,upper[0]))
                if len(points)>2:
                    m.poly(points,WALL,BODY)
            delta=top-low
            if delta[0]*delta[1]<0 and min(abs(delta))>.001:
                k=delta[0]/(delta[0]-delta[1])
                mid=p+k*(q-p)
                h=top[0]+k*(top[1]-top[0])
                cheek(p,mid,np.array([top[0],h]),np.array([low[0],h]))
                cheek(mid,q,np.array([h,top[1]]),np.array([h,low[1]]))
                continue
            cheek(p,q,top,low)
            if top.mean() < low.mean():
                p,q = q,p
                top = low[::-1]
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
                box(a-.25,b+.25,-.62,-.01,max(-1.47,z-1),z-.08,'concrete','#948c80')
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


NAME = 'cloud_na312_026'
IDS = ['na312-026']
WALL, BODY, TRIM = 'clapboard', '#a39a83', '#ded8c8'
ROOF, TILE = 'roof_asphalt', '#706962'
GLASS, DOOR, IRON = '#324653', '#465956', '#45423f'


def build(b,lod,m,pieces):
    yaw = math.radians(10)
    c,s = math.cos(yaw),math.sin(yaw)
    ring = np.array(b['ring']) @ [[c,-s],[s,c]]
    house = Mesh()
    remaining = sh.Polygon(ring)
    roofs = []
    def cut(bounds,*planes):
        nonlocal remaining
        piece = remaining.intersection(sh.box(*bounds))
        roofs.append((piece,planes))
        remaining = remaining.difference(piece)
    # North cross ridge and lower connector.
    cut((-15,12.7,12,22),(0,1.11,-10.07),(0,-1.118,22.13))
    cut((1.42,2.15,12,12.7),(-.44,0,5.83))
    cut((-5.78,2.15,12,12.7),(.506,0,6.14),(-.5,0,4.87))
    # South eave apron and east return.
    cut((-15,-21,12,-15.36),(0,.45,11.36))
    cut((6.4,-16,12,2),(-.457,0,7.59))
    cut((-14,-11,-5.63,-3.35),(.39,0,6.54))
    # East dormer, west shed dormer and transverse gable.
    cut((3.43,-10.58,6.45,-4.45),(0,1.138,18.58),(0,-1.174,1.05))
    cut((-5.65,-10.57,-2.74,-4.3),(.396,0,8.42))
    cut((-14,-3.35,-3.48,3.4),(0,-1.17,5.91),(0,1.131,7.47))
    cut((-3.48,-2.65,2.15,2.15),(1.165,0,10.54),(-1.159,0,7.58))
    cut((2.15,-2.65,6.42,2.15),(-.44,0,5.83))
    roofs.append((remaining,[(1.165,0,10.54),(-1.158,-.006,12.01)]))
    skin(house,sh.Polygon(ring),roofs,2.86)
    bays={
        0:[(x,1.46,1.22,2.63,'window') for x in (1.8,4.7,11.85)]
          +[(8.8,1.22,.56,2.66,'door')],
        1:[(2.65,1.76,1.24,2.67,'window')],
        2:[(2.45,1.5,1.23,2.65,'window')],
        4:[(3.3,1.04,.66,2.76,'door'),(8.04,4.38,.65,2.83,'gate')],
        5:[(2.1,1.3,1.33,2.49,'window'),(6,1.3,1.33,2.49,'window')],
        6:[(x,1.08,1.17,2.42,'window') for x in (3,6,12)],
        7:[(3.4,1.9,1.03,2.38,'window')],
        8:[(2.77,3.36,.15,1.96,'window')],
        9:[(2.8,1.52,.44,1.91,'window')],
        10:[(1.62,1.12,-.67,1.43,'door')],
        12:[(2.2,2.46,.14,1.89,'window')],
        14:[(2.76,1.68,.25,1.85,'window')],
        15:[(x,1.54,.87,2.31,'window') for x in (2.1,5.1,11.5,14.7)]
           +[(8.3,1.18,-.12,1.98,'door')]}
    for edge in range(16):
        elevation(house,ring,edge,2.86,bays.get(edge,[]),lod)
    house.box(-1.5,-.52,-12.65,-11.87,8.65,11.36,'brick','#855349')
    house.box(-1.58,-.44,-12.73,-11.79,11.34,11.5,'stone','#a09b8d')
    # South gable rises directly behind the shallow skirt.
    for x in (-.77,1.94):
        house.box(x-.64,x+.64,-15.47,-15.32,5.51,7.37,'wood',TRIM)
        house.box(x-.55,x+.55,-15.49,-15.46,5.62,7.26,'glass',GLASS)
        if not lod:
            house.box(x-.59,x+.59,-15.56,-15.49,6.39,6.48,'wood',TRIM)
            house.box(x-.72,x+.72,-15.65,-15.39,5.4,5.5,'stone','#aba08e')
    house.box(6.32,6.51,-8.25,-6.52,5.31,7.05,'wood',TRIM)
    house.box(6.51,6.54,-8.14,-6.63,5.42,6.94,'glass',GLASS)
    house.box(6.54,6.62,-7.43,-7.34,5.4,6.96,'wood',TRIM)
    m.add(house,yaw=yaw)
