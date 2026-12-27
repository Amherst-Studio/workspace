"""Linked paddock buildings. The steep west barn has a broken south pitch.
MEASURED MassGIS roofprint and spring 2024 USGS MA_Western_1_B24 pitches.
FOUND MassGIS 2023 and 2025 aerials. See out/research/na312-113.md for links.
INFERRED Function and access from the site layout.
MADE UP Wall finishes, window and door detailing, trim and hardware.
"""
import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import (W, bx, face, lamp, louvre, q, shade, turned, uv, wall)

NAME = 'cloud_na312_113'
IDS = ['na312-113']
ANGLE = -14
PLATE = 2.26
WALL, TRIM, LEAF, ROOF = '#b5ab96', '#e7dfc9', '#564b3a', '#716b61'
SIDING, ROOFING = 'clapboard', 'roof_asphalt'


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    plan = Polygon(ring)

    def slope(region, height, colour=ROOF):
        # Clip the pitch at the surveyed eaves and close the exposed gable or step.
        for part in getattr(region, 'geoms', [region]):
            if part.geom_type != 'Polygon' or part.area < .00001:
                continue
            outline = list(orient(part).exterior.coords)[:-1]
            top = [(x, y, height(x, y)) for x, y in outline]
            for tri in constrained_delaunay_triangles(part).geoms:
                m.poly([(x,y,height(x,y)) for x,y in list(orient(tri).exterior.coords)[:3]], ROOFING, colour)
            for a, c in zip(top, top[1:] + top[:1]):
                x, y, z = a
                u, v, w = c
                m.poly([(x,y,PLATE), (u,v,PLATE), (u,v,w-.13), (x,y,z-.13)], SIDING, WALL)
                m.poly([(x,y,z-.13), (u,v,w-.13), c, a], 'paint', TRIM)

    # The west range and ell meet along a short seam at the yard corner.
    west_cut = box(-25,-22,-6.06,-2.83)
    west = plan.intersection(west_cut)
    slope(west.intersection(box(-25,-22,0,-12.25)),lambda x,y:9.05+.368*y)
    slope(west.intersection(box(-25,-12.25,0,-8.54)),lambda x,y:14.01+.773*y)
    slope(west.intersection(box(-25,-8.54,0,0)),lambda x,y:.96-.756*y)
    rest = plan.difference(west_cut)
    head_cut = box(0,6.36,20,20)
    head = rest.intersection(head_cut)
    slope(head.intersection(box(0,6,8,20)),lambda x,y:1.18+.283*x)
    slope(head.intersection(box(8,6,12.79,20)),lambda x,y:3.534+.235*x)
    slope(head.intersection(box(12.79,6,20,20)),lambda x,y:16.03-.742*x)
    rest = rest.difference(head_cut)
    bend = Polygon([(8.65,7),(8.65,1.6),(12.25,-1.77),(16.56,1.88),(20,1.88),(20,7)])
    cross = rest.intersection(bend)
    slope(cross.intersection(box(0,-7,12.3,7)),lambda x,y:5.49+.717*(x-12.3))
    slope(cross.intersection(box(12.3,-7,20,7)),lambda x,y:5.49-.705*(x-12.3))
    long = rest.difference(bend)
    slope(long.intersection(box(-10,-10,20,-2)),lambda x,y:5.49+.746*(y+2))
    slope(long.intersection(box(-10,-2,20,1.63)),lambda x,y:5.49-.734*(y+2))
    slope(long.intersection(box(-10,1.63,20,5)),lambda x,y:2.83-.18*(y-1.63))
    lights = {2:[(x,1,.85,1.3,(1,1)) for x in (1.6,4.8)],
              7:[(x,1.24,.73,1.36,(1,1)) for x in (2.2,6.1,10.45,13.1)],
              9:[(x,1.25,.85,1.32,(1,1)) for x in (2.5,5,8.5)],
              13:[(x,1.16,.77,1.35,(1,1)) for x in (2.2,5,10.9,14.2,18.4,20.5)],
              14:[(x,1.3,.79,1.36,(1,1)) for x in (2.2,7.74,10.4)],
              16:[(x,1.18,.81,1.35,(1,1)) for x in (1.7,4.7,7,9.8)],
              17:[(2.5,1.1,.78,1.34,(1,1)),(5.3,1.1,.78,1.34,(1,1))]}
    entries = {7:[(8.29,.15)],13:[(8.15,.12)],14:[(5,.18)]}
    sliders = {11:[(5.94,4.38,2.35)],12:[(6,4,2.42)]}
    drains = {7:3.37,9:3.4,13:2.51,16:2.46}
    def elevation(f, length):
        finish = shade(WALL, .97) if edge % 3 == 1 else WALL
        openings = [W(x, width, z, z+h, bars=bars, frame=TRIM, depth=.16)
                    for x, width, z, h, bars in lights.get(edge, [])]
        for x, z in entries.get(edge, []):
            openings.append(W(x, 1.08, z, z+2.1, door=True, depth=.23, leaf=LEAF))
            if not lod:
                bx(f,x-.81,x+.81,0,.93,-.45,z-.01,'#979387','concrete')
                lamp(f,x+.82,z+1.96)
                for j in (x-.58,x+.58):
                    bx(f,j-.045,j+.045,0,.07,z,z+2.22,TRIM,'wood')
                bx(f,x-.69,x+.69,0,.12,z+2.14,z+2.26,TRIM,'wood')
        wall(f,length,-1.2,PLATE,finish,openings,lod,SIDING)
        for x, width, high in sliders.get(edge, []):
            a, c = x-width/2, x+width/2
            q(f,a,c,-.18,high,.045,LEAF,'board_batten')
            if lod:
                continue
            bx(f,a-.22,c+.22,.04,.23,high+.06,high+.19,'#535354','metal','')
            for j in (a,x,c):
                bx(f,j-.057,j+.057,.05,.114,-.08,high,TRIM,'wood','')
            for z in (.14,high-.13):
                bx(f,a,c,.06,.14,z-.07,z+.07,TRIM,'wood','')
            for j in (x-.16,x+.16):
                bx(f,j-.025,j+.025,.04,.18,.89,1.2,'#322f2a','metal','')
        if not lod and length > 1:
            bx(f,.01,.13,0,.05,-.15,PLATE,TRIM,'wood')
            if edge in drains:
                f.tube((length-.23,-.085,.1),(length-.23,-.085,drains[edge]),.05,n=8,slot='metal',color=TRIM)
                bx(f,length-.31,length-.15,0,.16,drains[edge]-.04,drains[edge]+.08,TRIM,'metal')
        if edge in (10,12):
            louvre(f,8.7 if edge==10 else 8.86,1.32,4.04,4.71)
        if edge == 17:
            for x in (3.9,6):
                q(f,x-.56,x+.56,3.41,4.68,.027,'#384751','glass')
                if not lod:
                    bx(f,x-.63,x+.63,0,.12,3.32,3.42,TRIM,'wood')
                    bx(f,x-.035,x+.035,0,.07,3.43,4.7,TRIM,'wood')
        if edge == 13 and not lod:
            bx(f,7.27,9.03,0,.63,2.35,2.47,TRIM,'wood')

    for edge, a in enumerate(ring):
        face(m, a, ring[(edge+1) % len(ring)], elevation)


draw.angle = ANGLE
build = turned(draw)
