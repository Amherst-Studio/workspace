"""UMass Rowing Boathouse. Evidence and inferred details are in the research note."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from letters import sign
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_01_ma_108091_899165'
IDS = ['ma-108091_899165']
ANGLE = 32.34
SIDING = '#d0c7bd'
TRIM = '#ddd8d3'
RED = '#985851'
FASCIA = '#aa6251'
DOOR = '#d7d4cf'
GLASS = '#4a565d'


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    west = min(p[0] for p in ring)
    east = max(p[0] for p in ring)
    south = min(p[1] for p in ring)
    north = max(p[1] for p in ring)
    # Outer roof planes continue the measured slope below each monitor offset.
    profile = [
        (south, 8.50 + .286 * south), (-3.22, 7.58), (-3.22, 8.84),
        (1.23, 10.17), (5.44, 8.86), (5.44, 7.61),
        (north, 9.20 - .293 * north),
    ]
    for (a, za), (b, zb) in zip(profile, profile[1:]):
        points = [(west, a, za), (east, a, za), (east, b, zb), (west, b, zb)]
        if b == a:
            mesh.poly(points, 'wood', SIDING)
        else:
            mesh.poly(points, 'roof_seam', RED)
            if not lod:
                for i in range(1, 27):
                    x = west + (east - west) * i / 27
                    mesh.poly([(x-.014, a, za+.016), (x+.014, a, za+.016),
                               (x+.014, b, zb+.016), (x-.014, b, zb+.016)],
                              'roof_seam', '#8d514c')

    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        eave = profile[-1][1] if i == 3 else profile[0][1] if i == 1 else 5.25

        def facade(f, length):
            openings = []
            if i == 3:
                openings.append(W(1.4, 1.02, -.02, 2.1, door=True, frame=TRIM, leaf=DOOR, head=None))
            elif i == 1:
                openings = [W(length * k / 6, .86, 3.52, 4.76, bars=(0, 1),
                              frame=TRIM, glass=GLASS, head=None) for k in range(1, 6)]
            wall(f, length, -.42, eave, SIDING, openings, lod, 'wood')
            if i in (0, 2):
                # Gable infill uses each scan break, including the monitor risers.
                x0 = a[1]
                for (v0, z0), (v1, z1) in zip(profile, profile[1:]):
                    if v0 == v1:
                        continue
                    factor = length / abs(b[1] - a[1])
                    x, y = sorted((abs(v0-x0)*factor, abs(v1-x0)*factor))
                    if i == 0:
                        z0, z1 = z1, z0
                    f.poly([(x, 0, eave), (y, 0, eave), (y, 0, z1), (x, 0, z0)],
                           'wood', SIDING)
            else:
                bx(f, 0, length, 0, .11, eave-.19, eave-.02, FASCIA, 'metal_panel')
                bx(f, 0, length, .07, .17, eave-.24, eave-.15, TRIM, 'metal_panel')
            if i == 3:
                bx(f, length/2-2.4, length/2+2.4, .01, .09, 4.12, 5.13,
                   '#353133', 'metal_panel')
                sign(f, 'UMASS ROWING', length/2, -.11, 4.39, .50, depth=.025,
                     color=TRIM, lod=lod)
                if not lod:
                    for dx in (-1.7, 0, 1.7):
                        x = length/2 + dx
                        bx(f, x-.085, x+.085, .02, .28, 5.26, 5.32,
                           '#393738', 'metal')
                        bx(f, x-.16, x+.16, .21, .38, 5.18, 5.26,
                           '#393738', 'metal')
                for center in (length*.23, length*.5, length*.77):
                    left, right = center-1.86, center+1.86
                    for edge in (left, right):
                        bx(f, edge-.06, edge+.06, .01, .16, -.04, 3.73, TRIM, 'metal_panel')
                    bx(f, left+.06, right-.06, .01, .16, 3.65, 3.73, TRIM, 'metal_panel')
                    q(f, left, right, .02, 3.65, .06, DOOR, 'metal_panel')
                    if not lod:
                        for row in range(1, 9):
                            z = .02 + row*.4
                            q(f, left, right, z, z+.018, .065, '#aaa5a0', 'metal_panel')
                        for row in range(3):
                            for col in range(3):
                                x = left + .19 + col*1.14
                                z = 2.55 + row*.35
                                q(f, x, x+1.05, z, z+.21, .071, GLASS, 'glass')
                        bx(f, center-.11, center+.11, .065, .115, .88, .93, TRIM, 'metal')

        face(mesh, a, b, facade)

    # Glazed cupola and shallow metal cap above the scan ridge.
    radius = .68
    cupola = [(radius*math.cos(k*math.pi/4), 1.23+radius*math.sin(k*math.pi/4))
              for k in range(8)]
    for a, b in zip(cupola, cupola[1:] + cupola[:1]):
        mesh.poly([(*a, 9.92), (*b, 9.92), (*b, 11.05), (*a, 11.05)], 'glass', GLASS)
        mesh.poly([(*a, 11.05), (*b, 11.05), (0, 1.23, 11.45)], 'roof_seam', RED)
        if not lod:
            mesh.box(a[0]-.035, a[0]+.035, a[1]-.035, a[1]+.035,
                     9.96, 11.07, 'paint', TRIM)


draw.angle = ANGLE
build = turned(draw)
