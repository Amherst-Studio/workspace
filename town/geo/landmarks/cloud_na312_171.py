"""Sunderland Elementary School, classroom wings and bell frame.
MEASURED  MassGIS and spring 2024 USGS roof planes in the local frame.
FOUND  Access and roof finish from state orthophotos. Links and side notes
in out/research/na312-171.md.
INFERRED  Entrance orientation and use from circulation.
MADE UP  Unseen wall finishes, openings, hardware and drainage.
"""
import os
import sys
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import (W, bx, face, lamp, louvre, q, shade, turned, uv, wall, downpipe, plant, steps)

NAME = 'cloud_na312_171'
IDS = ['na312-171']
ANGLE = 13
TRIM = '#d6d2bf'
BASE = 3.1
SIDING, WALL = 'clapboard', '#fcf7ee'
COVER, ROOF = 'roof_asphalt', '#dedbd8'
TRIM = '#7c9289'


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    plan = Polygon(ring)

    def pitch(region, z, colour=ROOF):
        # Triangulate on each side of a true pitch break. Close the rake to the plate.
        for part in getattr(region, 'geoms', [region]):
            if part.geom_type != 'Polygon' or part.area < .00001:
                continue
            for tri in constrained_delaunay_triangles(part).geoms:
                m.poly([(x,y,z(x,y)) for x,y in list(orient(tri).exterior.coords)[:3]], COVER, colour)
            pts = list(orient(part).exterior.coords)
            for (x,y),(u,v) in zip(pts,pts[1:]):
                a,c = z(x,y),z(u,v)
                m.poly([(x,y,BASE),(u,v,BASE),(u,v,c-.12),(x,y,a-.12)], SIDING, WALL)
                m.poly([(x,y,a-.12),(u,v,c-.12),(u,v,c),(x,y,a)], 'paint', TRIM)

    from shapely.ops import split
    from shapely.geometry import LineString
    import math

    def halves(area,a,b,c):
        # Cut where two surveyed planes meet.
        t = math.hypot(a,b)
        x,y = -a*c/t**2,-b*c/t**2
        dx,dy = -200*b/t,200*a/t
        halves = [[],[]]
        for part in split(area,LineString([(x-dx,y-dy),(x+dx,y+dy)])).geoms:
            p = part.representative_point()
            halves[int(a*p.x+b*p.y+c>0)].append(part)
        from shapely import union_all
        return [union_all(group) for group in halves]

    def ridge(area,left,right):
        a,b,c = left
        d,e,f = right
        lo,hi = halves(area,a-d,b-e,c-f)
        pitch(lo,lambda x,y:a*x+b*y+c)
        pitch(hi,lambda x,y:d*x+e*y+f)

    # West teaching wing turns thirty degrees. Round stair projects through its return.
    wing = Polygon([ring[i] for i in (12,13,14,15,53,11)])
    stair = Polygon(ring[15:54])
    west = plan.intersection(wing)
    ridge(west,(.159,.29,16.37),(-.158,-.29,-1.27))
    ridge(stair,(.568,.013,31.51),(-.568,-.015,-17.46))
    m.tube((-38.8,-29.9,3),(-38.8,-29.9,6.75),2.37,n=32,slot=SIDING,color=WALL)
    m.tube((-38.8,-29.9,6.74),(-38.8,-29.9,9.15),2.5,0,n=32,slot=COVER,color=ROOF)

    # Main spine, east cross gable, rear service strip and high hall.
    rest = plan.difference(wing.union(stair))
    library = Polygon([ring[i] for i in (0,1,2,3,66)])
    rest = rest.difference(library)
    spine = rest.intersection(box(-80,-40,30.7,7))
    ridge(spine,(-.007,.330,9.59),(.007,-.331,5.48))
    rest = rest.difference(box(-80,-40,30.7,7))
    east = rest.intersection(box(56,-16,70,16))
    pitch(east,lambda x,y:25.69-.339*x-.009*y)
    rest = rest.difference(box(56,-16,70,16))
    south = rest.intersection(box(30,-33,60,-6.5))
    porch = south.intersection(box(35,-32,54,-26.6))
    pitch(porch,lambda x,y:13.83+.33*y)
    ridge(south.difference(box(35,-32,54,-26.6)),(.334,.011,-6.365),(-.333,-.003,22.774))
    rest = rest.difference(box(30,-33,60,-6.5))
    side = rest.intersection(box(20,-2,32,22))
    pitch(side,lambda x,y:.401*x+.01*y-5.9)
    hall = rest.difference(box(20,-2,32,22))
    rear = hall.intersection(box(20,13,60,40))
    pitch(rear,lambda x,y:11.41+.006*x-.309*y)
    ridge(hall.difference(box(20,13,60,40)),(-.008,.337,9.91),(.004,-.312,12.26))

    # Four sloping faces of the oblique north reading room and its glazed monitor.
    for a,c in zip(list(library.exterior.coords),list(library.exterior.coords)[1:]):
        if math.dist(a,c)<.01:
            continue
        apex=(23.6,26.2)
        tri=Polygon([a,c,apex]).intersection(library)
        def hip(x,y):
            def cross(p):
                return (c[0]-a[0])*(p[1]-a[1])-(c[1]-a[1])*(p[0]-a[0])
            return 4.45+4.4*cross((x,y))/cross(apex)
        pitch(tri,hip)
    def cap(x,y,r,z,h):
        pts=[(x-r,y-r,z),(x+r,y-r,z),(x+r,y+r,z),(x-r,y+r,z)]
        for a,c in zip(pts,pts[1:]+pts[:1]):
            m.poly([a,c,(x,y,z+h)],'roof_seam',TRIM)
    m.box(21.9,25.3,24.5,27.9,7.2,9.63,SIDING,WALL)
    cap(23.6,26.2,2,9.63,.8)
    if not lod:
        for x in (22.55,23.6,24.65):
            m.box(x-.37,x+.37,24.46,27.94,8.68,9.44,'glass','#526465')
    # Bell frame on the square crossing.
    m.box(21.35,29.75,-9.7,-1.3,5.8,8.53,SIDING,WALL)
    cap(25.55,-5.5,4.42,8.53,2.65)
    m.box(24.26,26.84,-6.79,-4.21,10.12,11.98,'paint','#ebe4d5')
    for x in (24.57,26.53):
        for y in (-6.48,-4.52):
            m.box(x-.1,x+.1,y-.1,y+.1,11.98,14.25,'wood','#914338')
    for y in (-6.48,-4.52):
        m.box(24.52,26.58,y-.075,y+.075,12.6,12.77,'wood','#874539')
    cap(25.55,-5.5,1.35,14.25,1.2)

    # Projecting entry gable and paired supports, visible from the drop-off.
    for s in (-1,1):
        x=13.7+4.24*s
        points=[(13.7,-18.65,6.52),(x,-18.65,3.71),(x,-11,3.71),(13.7,-11,6.52)]
        m.poly(points[::s],COVER,ROOF)
    m.poly([(9.5,-18.6,3.64),(17.9,-18.6,3.64),(13.7,-18.6,6.48)],SIDING,WALL)
    m.box(9.5,17.9,-18.67,-17.17,3.44,3.67,'paint',TRIM)
    for x in (10.1,10.55,16.85,17.3):
        m.box(x-.13,x+.13,-18.22,-17.96,-.1,3.46,'paint','#f5f2e5')
        m.box(x-.18,x+.18,-18.27,-17.91,0,.44,'stone','#ada498')
    if not lod:
        m.box(12.49,14.91,-18.68,-18.58,4.04,4.77,'glass','#413934')
        m.tube((44.35,-26.7,6.22),(44.35,-26.45,6.22),.54,n=20,slot='glass',color='#443a37')

    def facade(f,L):
        ops=[]
        if i==55:
            ops=[W(3.28*j+1.94,1.43,.91,2.69,bars=(1,1),head=None) for j in range(12)]
            ops+=[W(45.9,3.1,.22,3,door=True,leaf='#503630'),W(51,1.8,.96,2.68),W(56,3.3,.91,2.69,bars=(3,1))]
            if not lod:
                bx(f,43.7,48.1,0,1.68,-.2,.22,'#aca798','concrete')
                for x in (43.8,48):
                    lamp(f,x,2.39)
        elif i==57:
            ops=[W(13.5,2.8,.24,3,door=True),W(9.7,1.2,.9,2.59),W(17.3,1.2,.9,2.59)]
        elif i in (1,2,3,8,12,13,14,15,52,56,58,60,62,64):
            count=max(1,int(L/3.45))
            ops=[W((j+.5)*L/count,1.72 if i!=8 else 2.65,.92,2.65,bars=(2,1),head=None) for j in range(count)]
            if i in (8,14,60):
                ops[1]=W(1.5*L/count,1.35,.19,2.32,door=True)
                if not lod:
                    lamp(f,1.5*L/count+1.1,2.28)
        elif i==4:
            ops=[W(2.3+2.5*j,2.45,.43,3.02,bars=(2,2),frame='#453f38',sill=False,head=None) for j in range(7)]
        elif L>5 and not lod:
            louvre(f,L*.45,1.64,1.64,2.38)
        wall(f,L,-1.2,BASE,WALL,ops,lod,SIDING)
        if L>8 and not lod:
            bx(f,0,L,0,.13,2.99,3.09,TRIM,'metal')
            downpipe(f,.26,2.92)
    for i,p in enumerate(ring):
        face(m,p,ring[(i+1)%len(ring)],facade)


draw.angle = ANGLE
build = turned(draw)
