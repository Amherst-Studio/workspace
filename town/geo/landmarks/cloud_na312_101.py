"""River Road ranch with low west garage, garden ell and taller east return.
MEASURED MassGIS roofprint and spring 2024 USGS MA_Western_1_B24 pitches.
FOUND MassGIS 2023 and 2025 aerials. See out/research/na312-101.md for links.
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

NAME = 'cloud_na312_101'
IDS = ['na312-101']
ANGLE = -29.5
PLATE = 2.32
WALL, TRIM, LEAF, ROOF = '#b6ab94', '#e9dfc9', '#6a4438', '#796659'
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

    west = plan.intersection(box(-20,-10,-8.45,10))
    slope(west.intersection(box(-20,-10,0,.58)), lambda x,y:4.11+.36*y)
    slope(west.intersection(box(-20,.58,0,10)), lambda x,y:4.53-.36*y)
    # Valleys cut back to the horizontal ridge. East gable stands proud.
    main = plan.intersection(box(-8.45,-12,20,12))
    garden_cut = Polygon([(-5.5,11),(-5.5,5.8),(-1,.16),(3.5,5.8),(3.5,11)])
    garden = main.intersection(garden_cut)
    slope(garden.intersection(box(-10,0,-1,12)), lambda x,y:4.66+.448*(x+1))
    slope(garden.intersection(box(-1,0,10,12)), lambda x,y:4.66-.448*(x+1))
    main = main.difference(garden_cut)
    east_cut = Polygon([(6.3,-10),(6.3,-5.68),(10.9,.12),(7.12,5.6),(7.12,10),(20,10),(20,-10)])
    east = main.intersection(east_cut)
    slope(east.intersection(box(0,-12,11.77,12)),lambda x,y:5.14+.49*(x-11.77))
    slope(east.intersection(box(11.77,-12,20,12)),lambda x,y:5.14-.49*(x-11.77))
    hall = main.difference(east_cut)
    slope(hall.intersection(box(-20,-10,20,.1)),lambda x,y:4.72+.36*(y-.1))
    slope(hall.intersection(box(-20,.1,20,10)),lambda x,y:4.72-.36*(y-.1))
    m.box(-1.5,-.86,-.5,.16,4.34,5.52,'brick','#86574a')
    m.box(-1.57,-.79,-.57,.23,5.52,5.65,'concrete',TRIM)
    lights = {1:[(2.8,1.1,.92,1.32,(1,1))],2:[(3,.86,1.2,.88,(0,1))],
              3:[(x,w,.79,1.38,(n,1)) for x,w,n in [(8.9,2.6,2),(12.6,1,1),(19,2,2)]],
              5:[(2.4,1.55,.85,1.35,(1,1)),(7.42,1.55,.85,1.35,(1,1))],
              6:[(x,1.2,.86,1.33,(1,1)) for x in (2.1,5.3,7.25)],
              7:[(4,2,.8,1.4,(2,1))],9:[(2.5,1.3,.92,1.32,(1,1))],
              11:[(4.75,2.94,.63,1.56,(3,1))],13:[(2.2,1,.92,1.32,(1,1))]}
    entries = {3:[(15.48,.14)],11:[(1.65,.13)]}
    sliders = {3:[(3.15,5.15,2.1)]}
    drains = {2:2.49,3:2.92,6:2.75,11:2.74}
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
        if edge == 3 and not lod:
            for j in (14.76,16.2):
                bx(f,j-.07,j+.07,0,.15,.14,2.31,TRIM,'paint')
            bx(f,14.41,16.55,0,.68,2.34,2.49,LEAF,'wood')
            for z in (.56,1.04,1.52):
                q(f,.61,5.68,z,z+.028,.061,'#423c36','metal')
        if edge == 5 and not lod:
            louvre(f,5,1.19,3.51,4.08)

    for edge, a in enumerate(ring):
        face(m, a, ring[(edge+1) % len(ring)], elevation)


draw.angle = ANGLE
build = turned(draw)
