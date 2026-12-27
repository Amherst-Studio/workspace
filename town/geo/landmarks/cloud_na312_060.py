"""Hadley Road house with crosswise garage and raised southeast end.
MEASURED MassGIS roofprint and spring 2024 USGS MA_Western_1_B24 pitches.
FOUND MassGIS 2023 and 2025 aerials. See out/research/na312-060.md for links.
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

NAME = 'cloud_na312_060'
IDS = ['na312-060']
ANGLE = -58.3
PLATE = 2.48
WALL, TRIM, LEAF, ROOF = '#c7c6b6', '#e8e2cf', '#41565a', '#bfc9cb'
SIDING, ROOFING = 'clapboard', 'roof_seam'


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

    garage = plan.intersection(box(-30,-20,-8.63,20))
    slope(garage.intersection(box(-30,-20,-13.31,20)), lambda x,y: 10.07+.405*x)
    slope(garage.intersection(box(-13.31,-20,0,20)), lambda x,y: -.657-.401*x)
    link = plan.intersection(box(-8.63,-20,-5.61,20))
    slope(link.intersection(box(-20,-20,0,-.94)), lambda x,y: 4.36+.414*y)
    slope(link.intersection(box(-20,-.94,0,20)), lambda x,y: 3.60-.39*y)
    high = plan.intersection(box(6.89,-3.55,30,20))
    slope(high.intersection(box(0,-10,30,.75)), lambda x,y: 6.38+.13*y)
    slope(high.intersection(box(0,.75,30,20)), lambda x,y: 6.78-.404*y)
    core = plan.intersection(box(-5.61,-20,30,20)).difference(high)
    porch = core.intersection(box(3.58,-15,10,-3.4))
    slope(porch.intersection(box(0,-20,6.17,0)), lambda x,y: 1.83+.347*x)
    slope(porch.intersection(box(6.17,-20,15,0)), lambda x,y: 6.00-.329*x)
    hall = core.difference(porch)
    slope(hall.intersection(box(-20,-20,20,.69)), lambda x,y: 4.61+.412*y)
    slope(hall.intersection(box(-20,.69,20,20)), lambda x,y: 5.18-.418*y)
    lights = {2:[(1.4,.94,1,1.3,(0,1))],1:[(4.3,1.4,1,1.35,(1,1))],3:[(x,1.36,.85,1.4,(1,1)) for x in (2,6,10)],
              5:[(3.8,1,.94,1.35,(0,1))],7:[(3,2,.86,1.45,(2,1))],
              8:[(x,1.5,.88,1.4,(1,1)) for x in (2.1,5.3,8.5)],
              9:[(x,1.24,.88,1.45,(1,1)) for x in (2,6.8)],
              11:[(x,1.6,.8,1.48,(1,1)) for x in (2.2,5.6,9.3)]}
    entries = {13:[(1.54,.13)],5:[(1.4,.12)]}
    sliders = {0:[(3.82,5.5,2.26)]}
    lights[12] = [(1.85,1.13,.82,1.39,(1,1))]
    drains = {1:2.98,3:3.04,9:3.78,11:2.85}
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
        if edge == 8:
            for x in (3.8,6.8):
                q(f,x-.57,x+.57,3.42,4.71,.025,'#374549','glass')
                if not lod:
                    for j in (x-.6,x,x+.6):
                        bx(f,j-.04,j+.04,0,.09,3.35,4.78,TRIM,'wood')
                    bx(f,x-.69,x+.69,0,.15,3.31,3.42,TRIM,'wood')
        if edge == 0 and not lod:
            for z in (.55,1.1,1.65):
                q(f,1.13,6.51,z,z+.035,.052,'#252f36','metal')
        if edge == 7:
            for x in (1.55,4.55):
                q(f,x-.66,x+.66,3.48,4.72,.03,'#384951','glass')
                if not lod:
                    for j in (x-.68,x,x+.68):
                        bx(f,j-.05,j+.05,0,.105,3.43,4.77,TRIM,'wood')
                    bx(f,x-.78,x+.78,0,.15,3.36,3.48,TRIM,'wood')
        if edge == 13 and not lod:
            bx(f,.38,2.8,0,1.08,2.48,2.61,TRIM,'wood')
            for x in (.5,2.66):
                bx(f,x-.06,x+.06,.84,.96,-.12,2.48,TRIM,'wood','')

    for edge, a in enumerate(ring):
        face(m, a, ring[(edge+1) % len(ring)], elevation)


draw.angle = ANGLE
build = turned(draw)
