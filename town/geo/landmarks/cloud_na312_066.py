"""Leverett field barn. Also houses the polygon and joinery primitives for this batch.
MEASURED two long pitches and off-map centre from 3DEP. FOUND pale roof in
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED agricultural use. MADE UP board colour, doors, vents and hardware.
"""
import math
import numpy as np
import shapely as sh
from mesh import Mesh

NAME = "leverett_field_barn"
IDS = ["na312-066"]


def half(a, b, c):
    """Half plane ax + by + c >= 0 within the working area."""
    n = np.array([a, b], float)
    length = np.linalg.norm(n)
    if length < 1e-8:
        return sh.box(-100,-100,100,100) if c >= 0 else sh.Polygon()
    n /= length
    u = np.array([n[1], -n[0]]) * 200
    p = -c / length * n
    return sh.Polygon([p-u, p+u, p+u+400*n, p-u+400*n])


def gable(area, *planes):
    """Lower envelope of the opposing pitches. Coefficients are dz/dx, dz/dy, datum."""
    faces = []
    for f in planes:
        face = area
        for g in planes:
            if f != g:
                face = face.intersection(half(*(np.subtract(g, f))))
        if face.area > 1e-6:
            faces.append((face, f))
    return faces


def valley(first, second):
    """Intersect the adjacent roof planes at their true valley line."""
    result = []
    for a, b in ((first, second), (second, first)):
        for p, f in a:
            for q, g in b:
                if f != g:
                    p = p.difference(q.intersection(half(*np.subtract(g, f))))
            if p.area > 1e-6:
                result.append((p, f))
    return result


def frame(b, angle, shift):
    t = math.radians(angle)
    matrix = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
    return sh.Polygon(np.array(b['ring']) @ matrix + shift), matrix


def roof(m, faces, matrix, shift, material, colour, siding, wall, base=2.4):
    """Clipped planar surfaces, rakes and vertical closures above the window heads."""
    for area, plane in faces:
        def top(x, y):
            xy = (np.array([x,y]) - shift) @ matrix.T
            return (*xy, x*plane[0]+y*plane[1]+plane[2])
        for part in sh.get_parts(sh.set_precision(area, .001)):
            if part.area < .0001:
                continue
            part = sh.orient_polygons(part)
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
                m.poly([top(*v) for v in sh.orient_polygons(tri).exterior.coords[:-1]], material, colour)
            for loop in (part.exterior, *part.interiors):
                points = [top(*v) for v in loop.coords]
                for a,b in zip(points, points[1:]):
                    if math.dist(a,b)<.0001:
                        continue
                    c,d = (*a[:2],a[2]-.14), (*b[:2],b[2]-.14)
                    m.poly([c,d,b,a], 'metal', '#6b6a62')
                    m.poly([(*a[:2],base),(*b[:2],base),d,c], siding, wall)


def elevation(m, b, index, lod, slot, paint, trim, accent, bays, head=2.4, floor=.12):
    """Bays are (distance along wall, width, sill above floor, height, type)."""
    a = np.array(b['ring'][index])
    delta = b['ring'][(index+1)%len(b['ring'])] - a
    length = np.linalg.norm(delta)
    side = Mesh()
    outer = sh.box(0,-1.2,length,head)
    for x,w,s,h,kind in bays:
        l,r = x-w/2,x+w/2
        z,t = floor+s, floor+s+h
        assert 0 < l < r < length and t < head, (index,x,w,length,t)
        outer = outer.difference(sh.box(l,z,r,t))
        door = kind in ('door','double','slide')
        inset = .14 if not lod else .02
        side.box(l,r,inset,inset+.045,z,t,'wood' if door else 'glass',
                 accent if door else '#384e58',skip='lrbdu')
        for u in (l,r):
            side.box(u-.047,u+.047,-.055,inset,z,t,'wood',trim)
        for v in (z,t):
            side.box(l-.05,r+.05,-.11 if v==z else -.065,inset,v-.043,v+.043,'wood',trim)
        if lod:
            continue
        if door:
            leaves = 1 if kind=='door' else 2
            for j in range(leaves):
                p = l+j*w/leaves
                q = p+w/leaves
                if kind=='slide':
                    for u in np.linspace(p+.09,q-.09,10):
                        side.box(u-.018,u+.018,.085,.138,z+.05,t-.05,'wood',trim)
                    for v in (z+.17,t-.17):
                        side.box(p+.04,q-.04,.02,.084,v-.055,v+.055,'wood',accent)
                else:
                    side.box(p+.14,q-.14,.087,.14,z+1.04,t-.16,'glass','#48606b')
                    side.box(p+.1,q-.1,.066,.14,z+.2,z+.84,'wood',accent)
                    side.box(p+.07,q-.07,.06,.14,t-.12,t-.07,'metal',trim)
                u = q-.11 if j==0 else p+.11
                side.box(u-.025,u+.025,-.035,.135,z+.83,z+1.09,'metal','#393c39')
            side.box(l-.14,r+.14,-.59,-.01,z-.19,z-.05,'concrete','#928c80')
            side.box(r+.12,r+.28,-.18,-.02,t-.39,t-.16,'metal','#383530')
            side.box(r+.14,r+.26,-.195,-.18,t-.35,t-.21,'glass','#e3d5ac')
        else:
            mid = (z+t)/2
            side.box(l+.05,r-.05,.028,.139,mid-.028,mid+.028,'wood',trim)
            if kind!='light':
                side.box(x-.025,x+.025,.015,.13,z+.045,t-.045,'wood',trim)
            if kind=='pair':
                for u in (x-w/4,x+w/4):
                    side.box(u-.015,u+.015,.072,.14,z+.05,t-.05,'wood',trim)
    for tri in sh.get_parts(sh.constrained_delaunay_triangles(outer)):
        side.poly([(x,0,z) for x,z in sh.orient_polygons(tri).exterior.coords[:-1]],slot,paint)
    if not lod and length>.7:
        side.box(.055,length-.055,-.035,0,-1.17,min(floor-.06,.035),'concrete','#827f73')
        side.box(.012,.109,-.048,.005,.04,head,'wood',trim)
    m.add(side,(*a,0),math.atan2(delta[1],delta[0]))


def build(b, lod, m, pieces):
    shift = (0,-1.9)
    p, matrix = frame(b,-58.25,shift)
    faces = gable(p,(0,.591,9.02),(0,-.577,6.78))
    roof(m, faces, matrix, shift, 'roof_seam','#a0afb1','board_batten','#74483c',4.68)
    for i in range(4):
        openings = {1:[(5.1,4.4,0,3.8,'slide'),(8.6,1,0,2.1,'door')],
                    3:[(5.1,3.8,0,3.65,'slide')],
                    2:[(4,1,0,2.1,'door'),(30,1.4,2.65,.68,'light')],
                    0:[(x,1.25,2.85,.68,'light') for x in (6,12,25,31)]}
        elevation(m,b,i,lod,'board_batten','#74483c','#c3baa1','#553a31',openings[i],4.68)
    if lod:
        return
    barn = Mesh()
    for sign in (-1,1):
        for x in np.linspace(-18.55,18.55,33):
            barn.tube((x,0,7.91),(x,sign*5.08,4.96),.021,n=5,slot='metal',color='#98a5a5')
        for x in (-18.44,18.44):
            barn.tube((x,sign*5.18,.1),(x,sign*5.18,4.8),.067,n=7,slot='metal',color='#999d97')
        for z in np.arange(5.28,6.35,.125):
            barn.box(sign*18.72,sign*18.82,-.62,.62,z,z+.075,'wood','#c1b59f')
        barn.box(sign*18.7,sign*18.76,-.64,.64,5.2,6.46,'metal','#443c34')
        barn.box(-18.68,18.68,sign*5.09,sign*5.23,4.72,4.84,'metal','#929896')
    barn.box(-18.74,18.74,-.11,.11,7.86,7.96,'metal','#bac3bf')
    m.add(barn,yaw=math.radians(-58.25))
