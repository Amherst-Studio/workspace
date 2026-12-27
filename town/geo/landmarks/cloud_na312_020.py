"""Leverett pond-side elbow.

MEASURED Spring 2024 planes about 0.39 pitch turning through three axes,
with a lower south gable dropping toward the water. FOUND MassGIS 2025
grey roof and curved north approach. INFERRED Lower roofs shelter open
terraces. MADE UP Clapboard, sashes, door leaves, posts and colours.
LOOKS UNPROVEN. See research for grade and canopy caveats.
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
                edges = sh.get_coordinates(outline)
                mid = sh.Point((p+q)/2)
                index = min(range(len(plate)), key=lambda i: sh.LineString(edges[i:i+2]).distance(mid))
                return np.full(2,plate[index])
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
                box(a-.25,b+.25,-.62,-.01,max(-1.48,z-.34),z-.08,'concrete','#948c80')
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


NAME = 'cloud_na312_020'
IDS = ['na312-020']
WALL, BODY, TRIM = 'clapboard', '#938877', '#dbd2c2'
ROOF, TILE = 'roof_asphalt', '#76716b'
GLASS, DOOR, IRON = '#3e5562', '#3d5353', '#343b40'


def build(b,lod,m,pieces):
    r = np.array(b['ring'])
    plan = sh.Polygon(r)
    west = sh.Polygon(r[2:6])
    lower = sh.Polygon([*r[5:9],(-2.85,-3.8),(-6,-2.32)])
    east = sh.Polygon([r[1],(2,-3.8),r[8],*r[9:],r[0]])
    bend = plan.difference(sh.union_all([east,west,lower]))
    entry = east.intersection(sh.box(4.8,-2.54,11.6,3))
    east = east.difference(entry)
    roofs = [
        (west,[(.219,.257,6.45),(-.249,-.306,2.85)]),
        (bend,[(.167,.413,6.07),(-.149,-.357,3.57)]),
        (lower,[(-.376,.173,1.70),(.42,-.163,3.86)]),
        (east,[(.037,.372,6.01),(-.043,-.388,3.4)]),
        (entry,[(.398,-.032,1.64),(-.39,.034,7.48)])]
    plates = [2.65,2.54,2.56,2.76,1.16,1.16,1.16,1.16,2.62,2.8,3,2.92,2.74,2.76]
    skin(m,plan,roofs,plates)
    openings={
        0:[(2,1.6,1.16,2.42,'window')],
        1:[(x,1.5,.89,2.19,'window') for x in (1.9,5,8.1)],
        2:[(1.7,1.46,.87,2.24,'window'),(5.6,1.14,.1,2.2,'door'),
           (9.1,2.08,.82,2.25,'window')],
        3:[(3.18,2.76,1.33,2.54,'window')],
        4:[(x,1.83,-.59,.87,'window') for x in (2,5,8,11)],
        6:[(1.56,1.22,-1.34,.76,'door'),(4.1,2.3,-.58,.87,'window')],
        7:[(2.19,2.1,-.51,.79,'window')],
        8:[(3,2.32,-.53,.93,'window')],
        9:[(x,2.05,-.48,.98,'window') for x in (2,5.8,9.55)],
        10:[(2.72,2.56,1.63,2.85,'window')],
        11:[(3,2.16,1.48,2.73,'window')],
        12:[(2.23,1.81,1.48,2.56,'window')],
        13:[(1.72,1.24,1.39,2.51,'window'),(4.66,1.23,1.39,2.51,'window')]}
    for edge,plate in enumerate(plates):
        elevation(m,r,edge,plate,openings.get(edge,[]),lod)
    # Open downslope awning, below the east eave.
    def shade(x,y):
        return (x,y,.029*x+.292*y+3.60)
    m.poly([shade(.2,-9),shade(11.4,-9.35),shade(11.4,-7.34),
            shade(5.9,-7.32),shade(.2,-5.42)],'roof_seam','#85817a')
    for x in (.5,4,7.5,11):
        m.box(x-.082,x+.082,-8.97,-8.81,-1.47,shade(x,-8.97)[2],'wood',TRIM)
    # Western run returns around the bend on a different pitch.
    def west_eave(x,y):
        return (x,y,.171*x+.236*y+3.89)
    m.poly([west_eave(-17.45,4.36),west_eave(-19.0,2.36),
            west_eave(-9.15,-6.55),west_eave(-7.29,-4.28)],'roof_seam','#827e77')
    for x,y in [(-18.86,2.36),(-15.7,-.52),(-12.42,-3.45),(-9.18,-6.37)]:
        m.box(x-.075,x+.075,y-.075,y+.075,-1.47,west_eave(x,y)[2],'wood',TRIM)
    for x,y,h in [(-14,5.5,5.22),(-10.4,2.15,5.17)]:
        m.box(x-.29,x+.29,y-.24,y+.24,3.52,h,'brick','#795548')
        m.box(x-.36,x+.36,y-.31,y+.31,h,h+.11,'stone','#928b81')
