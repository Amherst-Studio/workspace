"""Munson Hall, UMass Amherst.

MEASURED: two intersecting hipped roofs, lower west wings, east bays and
low east entrance. FOUND: the roof arrangement and the paved east approach
in the 2025 MassGIS aerial. INFERRED: wall and sash finishes and openings.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bays, bx, chimney, face, lamp, pitched, turned, uv, wall

NAME = 'cloud_survey_16_toa_10579'
IDS = ['toa-10579']
BRICK = '#945e4f'
TRIM = '#dad1bd'
ROOF = '#a6a39e'
EAVE = 10.78


def exterior(mesh, ring, height, lod, floors, entrance=None, skip=()):
    for i, a in enumerate(ring):
        if i in skip:
            continue
        b = ring[(i + 1) % len(ring)]

        def elevation(f, length):
            openings = []
            width = min(1.12, length - .27)
            for x in bays(length, max(1, round(length / 3.0)), .10) if length > 1.46 else ():
                for z in floors:
                    if i == entrance and z < 2 and abs(x-length/2) < 1.4:
                        continue
                    openings.append(W(x, width, z, z + 1.49, bars=(1, 1),
                                      frame=TRIM, depth=.20, head=None))
            if i == entrance:
                x = length / 2
                openings.append(W(x, 1.65, .22, 2.77, door=True, sill=False,
                                  frame=TRIM, leaf='#575448', depth=.30))
                if not lod:
                    bx(f, x-.99, x+.99, 0, .90, -.18, .22, '#b4aba0', 'stone', 'b')
                    for d in (-1.13, 1.13):
                        lamp(f, x+d, 2.40)
            wall(f, length, -.72, height, BRICK, openings, lod)
            if not lod:
                bx(f, 0, length, 0, .058, height-.20, height, TRIM, 'wood', 'b')
        face(mesh, a, b, elevation)


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def draw(mesh, record, lod, pieces):
    floors = (1.15, 4.31, 7.59)
    main = rect(-.35, 8.94, -9.25, 9.26)
    # The west wall is broken around the intersecting ridge.
    exterior(mesh, main, EAVE, lod, floors, skip=(1, 3))
    exterior(mesh, [(8.94,-9.25),(8.94,-7.90),(8.54,-7.90),(8.54,-9.25)], EAVE, lod, floors, skip=(1,2,3))
    exterior(mesh, [(8.94,8.23),(8.94,9.26),(8.54,9.26),(8.54,8.22)], EAVE, lod, floors, skip=(1,2,3))
    exterior(mesh, [(8.94,-2.54),(8.94,2.76),(8.52,2.76),(8.52,-2.54)], EAVE, lod, floors, skip=(1,2,3))
    for a,b in (((-.35,9.26),(-.35,4.83)),((-.35,-4.83),(-.35,-9.25))):
        exterior(mesh, [a,b,(b[0]+.4,b[1]),(a[0]+.4,a[1])], EAVE, lod, floors, skip=(1,2,3))
    pitched(mesh, -.35, 8.94, -9.25, 9.26, EAVE, 29, axis='v',
            hip=True, over=.36, color=ROOF, lod=lod)
    exterior(mesh, rect(-10.56, -.35, -4.83, 4.83), EAVE, lod, floors, skip=(1,))
    pitched(mesh, -10.56, 4.34, -4.83, 4.83, EAVE, 27, hip=True,
            over=.36, color=ROOF, lod=lod)

    for y0,y1 in ((-9.20,-4.83),(4.83,9.27)):
        wing = rect(-10.55, -.35, y0, y1)
        exterior(mesh, wing, 6.34, lod, (1.16, 3.82), skip=(1, 2 if y0 < 0 else 0))
        inner = y1 if y0 < 0 else y0
        mesh.poly([(x,y,7.10 if y == inner else 6.34) for x,y in wing],
                  'roof_seam', '#81827d')
        for a,b in zip(wing,wing[1:]+wing[:1]):
            if abs(a[1]-b[1]) < .01:
                continue
            top = (*a,7.10) if a[1] == inner else (*b,7.10)
            mesh.poly([(*a,6.34),(*b,6.34),top],'brick',BRICK)

    ring = uv(record['ring'], 16.65)
    for ids in ((0,1,2,3,4),(7,8,9,10)):
        outer = [ring[i] for i in ids]
        bay = [(8.94, outer[0][1]), *outer, (8.94, outer[-1][1])]
        bay = [p for i, p in enumerate(bay) if i == 0 or
               abs(p[0] - bay[i-1][0]) + abs(p[1] - bay[i-1][1]) > .08]
        exterior(mesh, bay, EAVE, lod, floors, skip=(len(bay)-1,))
        mid = (8.53, sum(v for _,v in bay)/len(bay), 11.57)
        for a,b in zip(bay,bay[1:]):
            mesh.poly([(*a,EAVE),(*b,EAVE),mid],'roof_slate',ROOF)

    entry = rect(8.94, 12.36, -2.54, 2.78)
    exterior(mesh, entry, 5.35, lod, (1.18,), entrance=1, skip=(3,))
    pitched(mesh, 8.94, 12.36, -2.54, 2.78, 5.35, 13, over=.30,
            hip=True, color=ROOF, lod=lod)
    chimney(mesh, -1.81, .12, 12.87, 15.82, w=.91, d=.72, lod=lod)


draw.angle = 16.65
build = turned(draw)
