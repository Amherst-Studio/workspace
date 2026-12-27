"""Tan cross-roof house with north drive, hipped south end and a small entry projection.
MEASURED MassGIS roofprint and spring 2024 USGS MA_Western_1_B24 pitches.
FOUND MassGIS 2023 and 2025 aerials. See out/research/na312-114.md for links.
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

NAME = 'cloud_na312_114'
IDS = ['na312-114']
ANGLE = 81
PLATE = 2.72
WALL, TRIM, LEAF, ROOF = '#c6b7a3', '#e9e0cf', '#45534c', '#aa8d73'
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

    north_cut = Polygon([(5.28,-11),(5.28,-4.94),(9.4,.37),(13.75,6.37),(18,7),(18,-11)])
    north = plan.intersection(north_cut)
    slope(north.intersection(box(0,-12,9.39,10)), lambda x,y:7.23+.83*(x-9.39))
    slope(north.intersection(box(9.39,-12,18,10)), lambda x,y:7.23-.823*(x-9.39))
    rest = plan.difference(north_cut)
    south_cut = Polygon([(-20,-12),(-5.64,-12),(-5.64,-5.15),(-9.54,.37),(-5.48,5.85),(-5.48,11),(-20,11)])
    south = rest.intersection(south_cut)
    hip = Polygon([(-9.54,5.29),(-4,10.83),(-15.08,10.83)])
    slope(south.intersection(hip), lambda x,y:11.44-.818*y)
    slopes = south.difference(hip)
    slope(slopes.intersection(box(-15,-10,-9.54,10)),lambda x,y:7.21+.823*(x+9.54))
    slope(slopes.intersection(box(-9.54,-10,0,10)),lambda x,y:7.21-.819*(x+9.54))
    core = rest.difference(south_cut)
    porch = box(-8,-8,-5,-5.5)
    slope(core.intersection(porch),lambda x,y:3.83+.16*(y+5.5))
    main = core.difference(porch)
    slope(main.intersection(box(-20,-10,20,.37)),lambda x,y:7.17+.579*(y-.37))
    slope(main.intersection(box(-20,.37,20,10)),lambda x,y:7.17-.58*(y-.37))
    lights = {1:[(x,1.3,.82,1.4,(1,1)) for x in (2.1,5.2,8.3,15.6,17.42)],
              3:[(x,1.1,.93,1.31,(1,1)) for x in (2,5.6)],
              8:[(x,1.12,.91,1.35,(1,1)) for x in (2,4.4,7.4)],
              9:[(x,1.32,.8,1.4,(1,1)) for x in (1.4,3.84)],
              13:[(x,1.28,.84,1.36,(1,1)) for x in (2.6,5.36,8.1)],
              15:[(x,1.27,.87,1.38,(1,1)) for x in (1.9,5.95)]}
    entries = {11:[(1.44,.14)],1:[(11.2,.12)],0:[(11.74,.22)]}
    sliders = {0:[(2.85,4.32,2.34),(7.89,4.32,2.34)]}
    drains = {1:3.83,3:3.72,8:3.48,13:3.58}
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
        if edge in (8,15):
            for x in (3.14,5.19):
                q(f,x-.51,x+.51,3.54,4.87,.02,'#3b4851','glass')
                if not lod:
                    for j in (x-.54,x,x+.54):
                        bx(f,j-.034,j+.034,0,.09,3.49,4.92,TRIM,'wood')
                    bx(f,x-.64,x+.64,0,.14,3.41,3.52,TRIM,'wood')
        if edge==11 and not lod:
            bx(f,.14,2.72,0,.84,2.53,2.68,TRIM,'wood')
            for x in (.31,2.58):
                bx(f,x-.065,x+.065,.63,.76,-.14,2.53,TRIM,'wood','')

    for edge, a in enumerate(ring):
        face(m, a, ring[(edge+1) % len(ring)], elevation)


draw.angle = ANGLE
build = turned(draw)
