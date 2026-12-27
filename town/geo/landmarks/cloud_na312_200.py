"""Two heights of workshop roof on the gravel court.
MEASURED  MassGIS and spring 2024 USGS roof planes in the local frame.
FOUND  Access and roof finish from state orthophotos. Links and side notes
in out/research/na312-200.md.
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

NAME = 'cloud_na312_200'
IDS = ['na312-200']
ANGLE = -15
TRIM = '#d6d2bf'
BASE = 3.59
SIDING, WALL = 'board_batten', '#b4ab98'
COVER, ROOF = 'roof_seam', '#666360'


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

    # Taller oxidised east roof and narrower slate grey western shop.
    seam = ring[2][0]
    for lo,hi,peak,rise,centre in [(-20,seam,7.53,.63,.38),(seam,20,9.46,.69,.34)]:
        west = lo < -10
        wing = Polygon([ring[j] for j in ((0,1,2,7) if west else (2,3,4,5,6,7))])
        pitch(wing.intersection(box(-22,-10,22,centre)),
              lambda x,y:peak+rise*(y-centre),'#707074' if west else '#a7775d')
        pitch(wing.intersection(box(-22,centre,22,10)),
              lambda x,y:peak-rise*(y-centre),'#58595b' if west else ROOF)
    def shop(f,L):
        ops=[]
        if i==3:
            ops=[W(x,1.15,.15,2.25,door=True,leaf='#564b40') for x in (1.4,17.6)]
            for x in (4.7,9.4,14.1):
                # Panelled overhead doors with a glazed row and steel channels.
                q(f,x-1.86,x+1.86,.08,3.51,.034,'#585b59','metal_panel')
                if not lod:
                    for t in (x-1.92,x+1.92):
                        bx(f,t-.06,t+.06,0,.13,.09,3.57,TRIM,'wood')
                    for t in (x-1.32,x-.44,x+.44,x+1.32):
                        q(f,t-.36,t+.36,2.32,2.74,.06,'#283d44','glass')
                    for z in (.61,1.16,1.71,2.26,2.81,3.36):
                        q(f,x-1.86,x+1.86,z,z+.028,.05,'#383b39','metal')
                    bx(f,x-.26,x+.26,.04,.12,.47,.52,TRIM,'metal')
            if not lod:
                lamp(f,2.4,2.6)
                lamp(f,16.53,2.6)
        if i==1:
            ops=[W(2,1.1,.08,2.18,door=True)]+[W(x,1.72,1.04,2.46,bars=(2,1)) for x in (5,8.3,11.6,14.8)]
        if i==4:
            ops=[W(3,1.2,.24,2.34,door=True),W(8,2.5,1,2.65,bars=(3,1))]
            if not lod:
                louvre(f,L/2,1.55,5.86,6.88)
                lamp(f,4,2.3)
        if i==0 and not lod:
            louvre(f,L/2,1.4,4.5,5.45)
            bx(f,1,1.54,0,.19,.9,1.56,'#787973','metal')
        if i in (5,7):
            ops=[W(x,1.35,1.42,2.65,bars=(1,1)) for x in (2,6,10,14)]
            if not lod:
                downpipe(f,.3,3.56)
                louvre(f,4,1.2,1.9,2.58)
        wall(f,L,-1.2,BASE,shade(WALL,.95 if i in (0,1,7) else 1),ops,lod,SIDING)
    for i,p in enumerate(ring):
        face(m,p,ring[(i+1)%8],shop)


draw.angle = ANGLE
build = turned(draw)
