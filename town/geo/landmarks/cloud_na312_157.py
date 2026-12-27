"""White membrane roof on the six-sided parking court building.
MEASURED  MassGIS and spring 2024 USGS roof planes in the local frame.
FOUND  Access and roof finish from state orthophotos. Links and side notes
in out/research/na312-157.md.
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

NAME = 'cloud_na312_157'
IDS = ['na312-157']
ANGLE = -66.65
TRIM = '#d6d2bf'
BASE = 6.54
SIDING, WALL = 'brick', '#976e58'
COVER, ROOF = 'roof_membrane', '#e4e1d6'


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

    pitch(plan,lambda x,y:6.85+.005*y)
    plant(m,-10.6,.95,6.82,2.1,1.55,.79,lod)
    for x in (-6.5,2.7,6.4):
        m.tube((x,.2,6.8),(x,.2,7.2),.16,n=8,slot='metal',color='#82857d')
    def elevation(f,L):
        # Opposing clipped corners have lower roofs at the parking approaches.
        if i in (1,4):
            x=5.2 if i==1 else 7.1
            ops=[W(x,2.24,.66,2.97,door=True,leaf='#31494a'),
                 W(x-2.15,1.68,.95,2.96,bars=(1,0)),W(x+2.15,1.68,.95,2.96,bars=(1,0))]
            ops.extend(W(x+t,1.81,4.04,5.85,bars=(1,1)) for t in (-2.4,0,2.4))
            bx(f,x-3.32,x+3.32,0,2.81,3.16,3.39,'#e1decf','metal','')
            for t in (x-2.89,x+2.89):
                bx(f,t-.14,t+.14,2.28,2.56,-.27,3.17,'#b7b6a6','concrete','')
            if not lod:
                bx(f,x-2.7,x+2.7,0,2.86,-.24,.66,'#a09d94','concrete')
                steps(f,x-1.7,x+1.7,.66,2.86)
                for t in (x-3.45,x+3.45):
                    lamp(f,t,2.54)
        elif i in (0,3):
            centres = [2.3,5.1,8,11,13.9,16.8,19.65] if i==0 else [2,4.46,8.72,11.22,13.72,17.98,20.44]
            ops=[W(x,1.95,z,z+1.66,bars=(1,1),frame='#3d4a46',head=None)
                 for x in centres for z in (1.12,4.16)]
            if not lod:
                for t in (.67,L-.67):
                    downpipe(f,t,6.27)
                if i==0:
                    louvre(f,4.5,2.6,-.58,.33)
        else:
            ops=[W(L/2,2.81,4.09,5.91,bars=(2,1))]
            if i==2:
                ops.append(W(2,1.09,.4,2.51,door=True))
                if not lod:
                    lamp(f,3.05,2.41)
            elif not lod:
                louvre(f,L/2,1.96,1.51,2.27)
                bx(f,.77,1.41,0,.26,.96,1.72,'#636d67','metal')
        wall(f,L,-1.2,BASE,WALL,ops,lod,SIDING)
        bx(f,0,L,0,.11,6.56,6.72,'#d7d0bf','stone')
        bx(f,0,L,-.21,.08,6.76,7.02,'#bbc0b9','metal','')
        if not lod:
            bx(f,0,L,0,.075,3.46,3.62,'#b0a28d','stone')
    for i,p in enumerate(ring):
        face(m,p,ring[(i+1)%6],elevation)


draw.angle = ANGLE
build = turned(draw)
