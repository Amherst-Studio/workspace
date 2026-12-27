"""Broad paddock barn with a central ventilating cupola.
MEASURED MassGIS roofprint and spring 2024 USGS MA_Western_1_B24 pitches.
FOUND MassGIS 2023 and 2025 aerials. See out/research/na312-112.md for links.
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

NAME = 'cloud_na312_112'
IDS = ['na312-112']
ANGLE = 75.7
PLATE = 3.68
WALL, TRIM, LEAF, ROOF = '#976154', '#e0d5bd', '#633f34', '#736f68'
SIDING, ROOFING = 'board_batten', 'roof_asphalt'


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

    slope(plan.intersection(box(-21,-11,21,.04)),lambda x,y:7.30+.332*(y-.04))
    slope(plan.intersection(box(-21,.04,21,11)),lambda x,y:7.30-.33*(y-.04))
    m.box(-1.73,1.17,-1.45,1.45,6.75,9.63,'clapboard',TRIM)
    cap = [(-1.92,-1.64),(1.36,-1.64),(1.36,1.64),(-1.92,1.64)]
    for a,c in zip(cap,cap[1:]+cap[:1]):
        m.poly([(*a,9.63),(*c,9.63),(-.28,0,10.38)],'roof_asphalt',ROOF)
    if not lod:
        vent = [(-1.73,-1.45),(1.17,-1.45),(1.17,1.45),(-1.73,1.45)]
        for a,c in zip(vent,vent[1:]+vent[:1]):
            face(m,a,c,lambda f,L:louvre(f,L/2,1.93,7.85,9.28))
    lights = {1:[(x,1.85,2.06,1.34,(2,1)) for x in (3,8,13,18,23,28,33)],
              3:[(x,1.52,2.14,1.31,(2,1)) for x in (5.6,10.1,14.6,22.6,27.1,31.6)],
              0:[(x,1.44,1.4,1.34,(1,1)) for x in (3.3,16.06)]}
    entries = {0:[(5.72,.08)],3:[(2.26,.16)]}
    sliders = {0:[(9.7,4.51,3.4)],2:[(9.7,4.28,3.41)],3:[(18.6,3.56,3.25)]}
    drains = {1:3.94,3:3.91}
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
        if edge in (0,2):
            louvre(f,9.68,2.08,4.81,5.88)
            if not lod:
                for x in (7.11,12.32):
                    bx(f,x-.088,x+.088,0,.16,-.1,3.93,TRIM,'wood')
                lamp(f,12.97,2.72)
        if not lod and edge in (1,3):
            bx(f,.01,length-.01,0,.15,3.72,3.87,TRIM,'wood')
            for j in (7.85,12.35,25,29.44) if edge==3 else (5.5,10.5,15.5,20.5,25.5,30.5):
                bx(f,j-.079,j+.079,0,.07,-.14,3.71,LEAF,'wood')

    for edge, a in enumerate(ring):
        face(m, a, ring[(edge+1) % len(ring)], elevation)


draw.angle = ANGLE
build = turned(draw)
