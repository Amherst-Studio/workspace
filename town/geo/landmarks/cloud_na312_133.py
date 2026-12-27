"""Brown gable and oblique south wing above the slope.
MEASURED  MassGIS and spring 2024 USGS roof planes in the local frame.
FOUND  Access and roof finish from state orthophotos. Links and side notes
in out/research/na312-133.md.
INFERRED  Entrance orientation and use from circulation.
MADE UP  Unseen wall finishes, openings, hardware and drainage.
"""
import os
import sys
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box, LineString, Point
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_na312_103 import entry_steps
from old_campus_common import W, bx, face, lamp, louvre, turned, uv, wall, downpipe

NAME = 'cloud_na312_133'
IDS = ['na312-133']
ANGLE = -37
TRIM = '#d6d2bf'
BASE = 2.81
SIDING, WALL = 'clapboard', '#b6ab94'
COVER, ROOF = 'roof_asphalt', '#816b5e'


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
                # Drop the cheeks to the lower wall on the bay and link.
                mid = Point((x+u)/2,(y+v)/2)
                base = 5.19 if any(LineString([ring[i],ring[i+1]]).distance(mid)<.001
                                   for i in (0,1,2,3,10,11,12,14)) else BASE
                m.poly([(x,y,base),(u,v,base),(u,v,c-.12),(x,y,a-.12)], SIDING, WALL)
                m.poly([(x,y,a-.12),(u,v,c-.12),(u,v,c),(x,y,a)], 'paint', TRIM)

    # Main range, projection towards the pool, high link and skew shed.
    main = Polygon(ring[:5]+[ring[7],ring[8],(2.5,-.62)]).intersection(plan)
    bay = Polygon(ring[4:8])
    east = plan.difference(main.union(bay))
    pitch(main.intersection(box(-15,-6,5,5.24)),lambda x,y:6.17+.655*y)
    pitch(main.intersection(box(-15,5.24,5,15)),lambda x,y:13.01-.65*y)
    pitch(bay,lambda x,y:5.59+.51*y)
    low = box(-3,-6,2.58,.3)
    pitch(east.intersection(low),lambda x,y:3.23+.025*y)
    link = box(2.58,-.52,6.3,3)
    pitch(east.intersection(link),lambda x,y:9.39-.34*y)
    pitch(east.difference(low.union(link)),lambda x,y:7.93-.2*x-.197*y,'#796556')
    # Dark stack on the upper slope.
    m.box(-6.1,-5.42,6.43,7.05,8.05,9.79,'brick','#795948')
    m.box(-6.18,-5.34,6.35,7.13,9.79,9.91,'stone','#a39b90')
    def rooms(f,L):
        ops=[]
        if i in (0,1,2,3,10,11,12,14):
            centres={0:[2,4.5,7],1:[1.62,4.25,6.63,9.27,11.9],2:[2,5.8,9.6],
                     3:[1.34,3.4],10:[1.71,4,6.4,8.87],11:[1.85,4.17,6.49],
                     12:[1.56,4.52],14:[1.42,3.9,6.44]}[i]
            for j,x in enumerate(centres):
                if (i,j) in ((1,1),(14,2)):
                    level=.46 if i==1 else .18
                    ops.append(W(x,1.1,level,level+2.11,door=True,leaf='#544437'))
                    if not lod:
                        lamp(f,x+.81,level+1.76)
                        entry_steps(f,x,1.6,level,2,.15 if i==1 else .19)
                        bx(f,x-1,x+1,0,.62,level+2.17,level+2.29,TRIM,'wood')
                else:
                    z=1.56 if i in (1,2) else .96
                    ops.append(W(x,1.31 if i==10 else 1.03,z,z+1.35,bars=(1,1)))
                ops.append(W(x,1.05,3.79,5.07,bars=(1,1)))
            top=5.19
            if not lod and i in (1,2,10,11):
                downpipe(f,.22,5.12)
        else:
            top=BASE
            if i==5:
                ops=[W(x,1.25,.86,2.49,bars=(1,1)) for x in (1.02,2.44,3.86)]
            if i==7:
                ops=[W(1.33,1.47,.31,2.42,door=True,leaf='#66523c')]
                if not lod:
                    entry_steps(f,1.33,1.76,.31,3,.155)
            if i==15 and not lod:
                louvre(f,1.55,1.14,1.32,2.19)
        wall(f,L,-2.45,top,WALL,ops,lod,SIDING)
        if not lod:
            bx(f,0,.113,0,.062,.08,top,TRIM,'wood')
    for i,p in enumerate(ring):
        face(m,p,ring[(i+1)%len(ring)],rooms)


draw.angle = ANGLE
build = turned(draw)
