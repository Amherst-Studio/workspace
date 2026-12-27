"""Long east field barn, bright metal roof and west yard approach.
MEASURED MassGIS roofprint and spring 2024 USGS MA_Western_1_B24 pitches.
FOUND MassGIS 2023 and 2025 aerials. See out/research/na312-086.md for links.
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

NAME = 'cloud_na312_086'
IDS = ['na312-086']
ANGLE = -12
PLATE = 4.35
WALL, TRIM, LEAF, ROOF = '#847361', '#b5a58d', '#574735', '#d2d5cc'
SIDING, ROOFING = 'board_batten', 'roof_seam'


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

    # Different pitches meet just north of the centre line.
    slope(plan.intersection(box(-30,-10,30,.07)), lambda x,y: 7.92+.605*(y-.07))
    slope(plan.intersection(box(-30,.07,30,10)), lambda x,y: 7.92-.632*(y-.07))
    lights = {}
    entries = {2:[(4.3,.14)]}
    sliders = {1:[(5,4.4,3.96)],3:[(5,4.38,3.98)]}
    drains = {0:4.61,2:4.62}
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
        if edge in (1,3):
            louvre(f,5,1.45,5.18,6.34)
            if not lod:
                for x in (1.3,8.7):
                    bx(f,x-.09,x+.09,0,.09,-.16,4.55,LEAF,'wood')
                lamp(f,2.22,3.14)
        else:
            # Paired tall drying shutters separated by structural posts.
            for bay in range(11):
                x = length*(bay+.5)/11
                for j in (x-.87,x+.87):
                    if edge == 2 and abs(j-4.3) < 1.64:
                        continue
                    q(f,j-.59,j+.59,.58,4.03,.018,'#493f34','wood')
                    if not lod:
                        bx(f,j-.56,j+.52,.023,.071,.62,3.99,shade(WALL,.85),'board_batten','')
                        for z in (.84,3.71):
                            bx(f,j-.61,j+.59,.075,.117,z,z+.095,LEAF,'metal','')
                if not lod:
                    bx(f,x-.063,x+.063,0,.085,.03,4.41,LEAF,'wood')
            if not lod:
                bx(f,0,length,0,.12,4.29,4.4,TRIM,'wood')
                bx(f,0,length,0,.045,-.56,.28,'#878275','concrete')

    for edge, a in enumerate(ring):
        face(m, a, ring[(edge+1) % len(ring)], elevation)


draw.angle = ANGLE
build = turned(draw)
