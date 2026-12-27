"""Sugarloaf Storage, east range beside the repair yard.
MEASURED  MassGIS and spring 2024 USGS roof planes in the local frame.
FOUND  Access and roof finish from state orthophotos. Links and side notes
in out/research/na312-176.md.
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

NAME = 'cloud_na312_176'
IDS = ['na312-176']
ANGLE = -12.8
TRIM = '#d6d2bf'
BASE = 2.61
SIDING, WALL = 'metal_panel', '#b8b6ab'
COVER, ROOF = 'roof_seam', '#deded7'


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

    # Shallow east range. The south half is slightly steeper.
    pitch(plan.intersection(box(-25,-10,25,0)), lambda x,y:3.16+.043*y)
    pitch(plan.intersection(box(-25,0,25,10)), lambda x,y:3.16-.044*y, '#d9dad6')

    def elevation(f,L):
        q(f,0,L,-1.2,.12,0,'#888780','concrete')
        if i in (0,2):
            wall(f,L,.12,BASE,WALL,[W(3.1,1.04,.13,2.23,door=True,leaf='#455653')] if i==2 else [],lod,SIDING)
            if not lod:
                louvre(f,L/2,1.4,1.86,2.35)
                if i==2:
                    lamp(f,4,2.05)
                    bx(f,2.46,3.74,0,.28,.03,.13,'#98978b','concrete')
                for x in (.28,L-.28):
                    bx(f,x-.08,x+.08,0,.15,.07,BASE,TRIM,'metal')
            return
        # Recessed roll curtains between the frame posts. Gasket, top flashing and latch.
        for j in range(15):
            x=(j+.5)*L/15
            a,c=x-1.27,x+1.27
            q(f,j*L/15,a,.12,BASE,0,WALL,SIDING)
            q(f,c,(j+1)*L/15,.12,BASE,0,WALL,SIDING)
            q(f,a,c,2.34,BASE,0,WALL,SIDING)
            q(f,a,c,.12,2.34,-.10,'#476261' if j%3 else '#4a6565',SIDING)
            if lod:
                continue
            for t in (a,c):
                bx(f,t-.04,t+.04,-.11,.05,.12,2.36,TRIM,'metal','')
            bx(f,a,c,-.11,.08,2.34,2.41,TRIM,'metal','')
            bx(f,a,c,-.11,.01,.09,.16,'#313a3c','metal','')
            for z in (.53,.95,1.37,1.79,2.21):
                q(f,a+.04,c-.04,z,z+.018,-.085,'#324945','metal')
            bx(f,c-.24,c-.02,-.105,-.03,.82,.91,'#c2beb1','metal')
        if not lod:
            for x in (L/5,L*.6,L*.93):
                lamp(f,x,2.49)
            for x in (.14,L-.14):
                downpipe(f,x,2.47)
            bx(f,0,L,0,.14,2.69,2.8,TRIM,'metal')

    for i,p in enumerate(ring):
        face(m,p,ring[(i+1)%4],elevation)


draw.angle = ANGLE
build = turned(draw)
