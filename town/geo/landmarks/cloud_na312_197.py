"""Nursery hall at Sugarloaf Gardens.
MEASURED  MassGIS and spring 2024 USGS roof planes in the local frame.
FOUND  Access and roof finish from state orthophotos. Links and side notes
in out/research/na312-197.md.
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

NAME = 'cloud_na312_197'
IDS = ['na312-197']
ANGLE = -13.65
TRIM = '#d6d2bf'
BASE = 2.52
SIDING, WALL = 'metal_panel', '#b8b7a6'
COVER, ROOF = 'roof_seam', '#d7d7cc'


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

    # Translucent inserts in the two long slopes above the nursery floor.
    for north in (False,True):
        low,high = (0,12) if north else (-12,0)
        def height(x,y):
            return 6.5 - (.322 if north else .317)*abs(y)
        strip = plan.intersection(box(-18,low,18,high))
        lights = (-9.5,-3.2,3.1,10.4) if north else (-10.5,-1.1,9.3)
        for x in lights:
            patch = box(x-.52,4 if north else -7,x+.52,7 if north else -4)
            pitch(strip.intersection(patch),height,'#aec3c1')
            strip = strip.difference(patch)
        pitch(strip,height,'#c3c3b9' if north else ROOF)
    def yard(f,L):
        ops=[]
        if i in (1,3):
            x=L*.5
            ops=[W(x,2.32,.12,2.24,door=True,leaf='#425845'),
                 W(x-3.1,2.85,.53,2.28,bars=(3,1)),W(x+3.1,2.85,.53,2.28,bars=(3,1))]
            if not lod:
                bx(f,x-1.38,x+1.38,0,.46,.04,.12,'#adaca1','concrete')
                lamp(f,x-1.48,2.36)
                bx(f,x-1.42,x+1.42,0,.67,2.43,2.51,'#506953','metal')
                louvre(f,x,1.8,4.2,4.95)
        elif i==0:
            ops=[W(x,2.4,.81,2.24,bars=(3,1)) for x in (3,6,9,14,17,20,25,28)]
            ops.append(W(30.8,1.04,.12,2.22,door=True))
        else:
            ops=[W(x,1.8,1.25,2.26,bars=(2,0)) for x in (3,7,11,22,26,30)]
            ops.append(W(16.35,2.15,.12,2.22,door=True,leaf='#556758'))
            if not lod:
                lamp(f,17.85,2.03)
                louvre(f,13.6,1.4,1.37,2.08)
        wall(f,L,-1.2,BASE,WALL,ops,lod,SIDING)
        if not lod:
            for x in (.24,L-.24):
                downpipe(f,x,2.46)
            if i in (0,2):
                bx(f,0,L,0,.14,2.58,2.69,TRIM,'metal')
    for i,p in enumerate(ring):
        face(m,p,ring[(i+1)%4],yard)


draw.angle = ANGLE
build = turned(draw)
