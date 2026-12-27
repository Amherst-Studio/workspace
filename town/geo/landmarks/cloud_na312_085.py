"""Hadley Road connected range, four different ridge levels and a long south pitch.
MEASURED MassGIS roofprint and spring 2024 USGS MA_Western_1_B24 pitches.
FOUND MassGIS 2023 and 2025 aerials. See out/research/na312-085.md for links.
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

NAME = 'cloud_na312_085'
IDS = ['na312-085']
ANGLE = -13.3
PLATE = 2.21
WALL, TRIM, LEAF, ROOF = '#b6ad98', '#e5dcc5', '#4e564b', '#555c5b'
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

    def range_roof(start, end, ridge, peak, rise, fall, colour=ROOF):
        slope(plan.intersection(box(start,-20,end,ridge)),
              lambda x,y: peak+rise*(y-ridge), colour)
        slope(plan.intersection(box(start,ridge,end,20)),
              lambda x,y: peak-fall*(y-ridge), colour)

    # Shallow cornice to the west and a lower roof along the walk.
    slope(plan.intersection(box(-25,-12,-19.45,20)), lambda x,y:3.77)
    slope(plan.intersection(box(-19.45,-1,-3.60,.74)),lambda x,y:3.87+.35*y)
    for a,c,y,h in [(-19.45,-9.35,4.25,9.19),(-9.35,-1,4.84,7.10)]:
        slope(plan.intersection(box(a,.74,c,y)),lambda u,v:h+.64*(v-y))
        slope(plan.intersection(box(a,y,c,12)),lambda u,v:h-.656*(v-y))
    range_roof(-1,6.86,4.85,6.09,.63,.62)
    slope(plan.intersection(box(6.86,2,24,20)), lambda x,y: 9.02-.58*y, '#a6b0ae')
    slope(plan.intersection(box(6.86,-5,24,2)), lambda x,y: 6.55+.62*y, '#c2cac6')
    slope(plan.intersection(box(6.86,-10,24,-5)), lambda x,y: 3.45+.27*(y+5), '#d1d1c6')
    lights = {1:[(x,1,.75,1.32,(1,2)) for x in (3,5.2,10.5,13,16.25)],
              3:[(x,1.06,.75,1.32,(1,1)) for x in (1.55,5.8,8.6)],
              4:[(x,.92,.92,1.08,(0,1)) for x in (3,7)],
              6:[(x,1.1,.73,1.37,(1,2)) for x in (5,10,14)],
              7:[(x,1.04,.74,1.33,(1,2)) for x in (2,6,10,15,19,22,27,30,34,37)]}
    entries = {1:[(7.8,.1)],3:[(3.6,.08)],6:[(7.5,.06)]}
    sliders = {5:[(3.2,4.3,2),(9.55,4.3,2)]}
    drains = {1:3.58,3:3.8,7:3.59}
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
        if edge in (1,7):
            inset = -1.01 if edge == 1 else 0
            for x in ([3,5.2,7.8,10.5] if edge == 1 else [31,34,37]):
                q(f,x-.49,x+.49,4.21,5.55,inset+.026,'#384652','glass')
                if not lod:
                    for j in (x-.51,x+.51):
                        bx(f,j-.05,j+.05,inset,inset+.085,4.16,5.61,TRIM,'wood')
                    for z in (4.20,4.87,5.55):
                        bx(f,x-.46,x+.46,inset,inset+.11,z-.04,z+.04,TRIM,'wood')
        if edge == 0 and not lod:
            louvre(f,4.4,1.35,2.5,3.34)

    for edge, a in enumerate(ring):
        face(m, a, ring[(edge+1) % len(ring)], elevation)


draw.angle = ANGLE
build = turned(draw)
