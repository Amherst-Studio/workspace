"""Short west field barn. In 2024 the old west nineteen metres are open ground.
MEASURED MassGIS roofprint and spring 2024 USGS MA_Western_1_B24 pitches.
FOUND MassGIS 2023 and 2025 aerials. See out/research/na312-090.md for links.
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

NAME = 'cloud_na312_090'
IDS = ['na312-090']
ANGLE = -11.8
PLATE = 4.6
WALL, TRIM, LEAF, ROOF = '#786859', '#bbb197', '#574638', '#c6cbc9'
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

    slope(plan.intersection(box(-20,-10,20,-.04)), lambda x,y:8.23+.636*(y+.04))
    slope(plan.intersection(box(-20,-.04,20,10)), lambda x,y:8.23-.623*(y+.04))
    lights = {}
    entries = {0:[(29.8,.22)]}
    sliders = {1:[(5.15,4.92,4.15)],3:[(5.17,4.7,4.1)]}
    drains = {0:4.87,2:4.81}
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
            q(f,4.09,6.19,4.77,6.47,.04,LEAF,'board_batten')
            if not lod:
                for j in (4.09,5.14,6.19):
                    bx(f,j-.048,j+.048,.04,.12,4.75,6.5,TRIM,'wood')
                bx(f,3.94,6.34,.04,.18,4.68,4.76,TRIM,'wood')
                for j in (1.2,8.98):
                    louvre(f,j,1.05,2.67,3.45)
                if edge == 1:
                    lamp(f,2.21,2.98)
        else:
            for bay in range(8):
                x = (bay+.5)*length/8
                if edge == 0 and bay == 7:
                    continue
                q(f,x-1.22,x+1.22,.56,4.22,.023,'#483e36','wood')
                if not lod:
                    for j in (x-.79,x,x+.79):
                        bx(f,j-.35,j+.35,.03,.087,.61,4.17,shade(WALL,.9),'board_batten','')
                        for z in (1,3.71):
                            bx(f,j-.32,j+.32,.09,.135,z,z+.09,LEAF,'wood','')
            if not lod:
                bx(f,0,length,0,.13,4.4,4.56,TRIM,'wood')
                for j in range(1,8):
                    x=j*length/8
                    bx(f,x-.075,x+.075,0,.086,.02,4.4,LEAF,'wood')

    for edge, a in enumerate(ring):
        face(m, a, ring[(edge+1) % len(ring)], elevation)


draw.angle = ANGLE
build = turned(draw)
