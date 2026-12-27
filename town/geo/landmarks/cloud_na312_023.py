"""Leverett long barn with red cupola and four west shed dormers.

MEASURED B24 asymmetric ridge line, transverse west gable, lower end roof
and pyramidal cap. FOUND MassGIS 2025 aerial and partial WWLP oblique
confirm grey slopes, dormer spacing and paved aprons.
INFERRED Loading from west and south. MADE UP Siding, sash, lamps, paired
leaves and vent slats. LOOKS UNPROVEN. See research for source details.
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


NAME = 'cloud_na312_023'
IDS = ['na312-023']
WALL, BODY, TRIM = 'board_batten', '#84453a', '#e0d7c3'
ROOF, TILE = 'roof_asphalt', '#82796e'
GLASS, DOOR, IRON = '#364950', '#623b32', '#3d3f3b'


def build(b,lod,m,pieces):
    yaw = math.radians(55)
    c,s = math.cos(yaw),math.sin(yaw)
    ring = np.array(b['ring']) @ [[c,-s],[s,c]]
    barn = Mesh()
    plan = sh.Polygon(ring)
    end = sh.Polygon([ring[1],ring[2],ring[3],ring[4]])
    main = plan.difference(end)
    skin(barn,plan,[(main, [(-.001,.54,9.31),(.001,-.539,8.07)]),
                    (end,[(0,.528,5.98),(0,-.549,4.87)])],3.45)
    # The four shed cheeks meet the main roof at y=1.36.
    for x in (-20.9,-10.7,9.4,19.6):
        a,bx = x-2.32,x+2.32
        barn.poly([(a,1.33,7.35),(bx,1.33,7.35),(bx,6.85,5.92),(a,6.85,5.92)],ROOF,TILE)
        for u,side in [(a,-1),(bx,1)]:
            pts=[(u,1.33,7.35),(u,6.85,4.29),(u,6.85,5.92)]
            barn.poly(pts[::side],WALL,BODY)
        barn.box(a,bx,6.68,6.84,4.3,5.91,WALL,BODY,skip='lr')
        for u in (x-1.38,x,x+1.38):
            barn.box(u-.55,u+.55,6.85,6.94,4.74,5.65,'glass',GLASS)
            if not lod:
                barn.box(u-.03,u+.03,6.94,7,4.74,5.65,'wood',TRIM)
        barn.box(a-.05,bx+.05,6.83,7.05,5.83,5.95,'wood',TRIM)
    # Cross gable over the west doors.
    barn.poly([(-5.42,2.2,4.2),(-.78,2.2,6.72),(-.78,9,6.72),(-5.42,9,4.2)],ROOF,TILE)
    barn.poly([(-.78,2.2,6.72),(3.88,2.2,4.2),(3.88,9,4.2),(-.78,9,6.72)],ROOF,TILE)
    barn.poly([(3.88,9,3.85),(-5.42,9,3.85),(-5.42,9,4.2),(-.78,9,6.72),(3.88,9,4.2)],WALL,BODY)
    barn.box(-5.36,3.82,7.66,8.99,3.81,4.17,'wood',TRIM)
    for u in (-4.96,3.1):
        barn.box(u-.12,u+.12,8.53,8.77,0,3.84,'wood',TRIM)
    # Square lantern, louvered drum and four copper faces.
    barn.box(-3.05,1.75,-3.55,1.27,7.12,10.55,WALL,BODY)
    barn.box(-3.2,1.9,-3.7,1.42,10.47,10.64,'wood',TRIM)
    for j in range(4):
        face=Mesh()
        face.poly([(-2.77,-2.77,10.45),(2.77,-2.77,10.45),(0,0,11.72)],'roof_seam','#ac534a')
        face.box(-1.74,1.74,-2.46,-2.34,8.96,10.26,'metal',IRON)
        if not lod:
            for z in np.arange(9,10.25,.16):
                face.box(-1.79,1.79,-2.55,-2.47,z,z+.058,'wood',TRIM)
        barn.add(face,(-.65,-1.14,0),j*math.pi/2)
    # Steeper crown above the shallow apron, returns at 13.55 m.
    for j in range(4):
        cap = Mesh()
        cap.poly([(-1.17,-1.17,11.12),(1.17,-1.17,11.12),(0,0,13.57)],'roof_seam','#a54b42')
        barn.add(cap,(-.65,-1.14,0),j*math.pi/2)
    for edge in [0,1,2,3,4]:
        bays={0:[(3,1.2,1.44,2.78,'window')],1:[(3,1.1,.48,2.58,'door')],
              2:[(3.1,3.6,.5,3.26,'gate')],3:[(3,1.5,1.44,2.72,'window')],
              4:[(2.5,1.56,1.46,2.74,'window')]}
        elevation(barn,ring,edge,3.45,bays[edge],lod)
    elevation(barn,ring,5,3.45,[(x,1.62,1.18,2.79,'window') for x in
              (3,8,12,17,22,25,36,40,45,50,54,59)]
              + [(30.7,5.2,.16,3.2,'gate'),(34.45,1.08,.16,2.26,'door')],lod)
    elevation(barn,ring,6,3.45,[(3,1.64,1.3,2.9,'window'),(8.95,4.9,.12,3.25,'gate'),
                                (14,1.08,.1,2.2,'door')],lod)
    elevation(barn,ring,7,3.45,[(x,1.82,1.26,2.63,'window') for x in range(3,60,5)]
              +[(30.5,1.1,.03,2.13,'door')],lod)
    barn.box(-31.8,29.5,-1.25,-1.05,8.6,8.77,'metal','#8e8679')
    m.add(barn,yaw=yaw)
