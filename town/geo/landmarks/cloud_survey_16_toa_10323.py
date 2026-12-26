"""Chestnut Court housing row.

MEASURED: two low end ranges, higher central ridge and east projection.
FOUND: the parking court and stepped roof runs are visible in MassGIS 2025.
FOUND: brick, white casings, dark shutters, and the west pediment and columns
in the housing authority gallery. INFERRED: unpictured opening locations.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bays, bx, face, lamp, pitched, q, turned, wall

NAME = 'cloud_survey_16_toa_10323'
IDS = ['toa-10323']
BRICK = '#b68070'
WING = '#b17b6b'
TRIM = '#e5e0d5'
SHUTTER = '#4a4c4b'
FOUNDATION = '#8c8681'
ROOF = '#777973'


def range_shell(mesh, lod, bounds, eave, pitch, color, sections, axis='v', hip=False):
    x0, x1, y0, y1 = bounds
    ring = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    for side, a in enumerate(ring):
        b = ring[(side + 1) % 4]

        internal_end = axis == 'v' and ((side == 0 and y0 > -24) or
                                         (side == 2 and y1 < 24))
        if axis == 'u' and side == 3:
            continue

        def elevation(f, length):
            openings = []
            road_facing = side == 3
            long = side in (1, 3) if axis == 'v' else side in (0, 2)
            windows = [] if internal_end else bays(length, sections * 2 if long else 2, .22)
            tall = eave > 4.5
            if side == 1 and tall:
                windows = [x for x in windows if abs(y0 + x) > 4.1]
            if road_facing and tall:
                center = y1
                windows = [x for x in windows if abs(x-center) > 3.7]
                openings.append(W(center, 1.29, .36, 2.46, door=True,
                                  head=None, sill=False, leaf=TRIM, frame=TRIM))
                if not lod:
                    for x in (center-.74, center+.645):
                        bx(f, x, x+.095, 0, .10, .36, 2.46, TRIM, 'wood', 'b')
                    bx(f, center-.74, center+.740, 0, .10, 2.46, 2.58, TRIM, 'wood', 'b')
                for x in (center - 2.15, center + 2.15):
                    openings.append(W(x, 1.05, 3.65, 4.83, bars=(1, 1),
                                      frame=TRIM, head=None))
                if not lod:
                    for i in range(3):
                        bx(f, center-.89, center+.89, 1.53+i*.30, 1.83+i*.30,
                           -.18, .36-i*.12, FOUNDATION, 'concrete', 'b')
                    bx(f, center-3.04, center+3.04, 0, 1.53, -.18, .36, FOUNDATION, 'concrete', 'b')
            for i, x in enumerate(windows):
                if road_facing and long and not tall and sections and i % 2 == 0:
                    openings.append(W(x, 1.02, .27, 2.37, door=True, head=None,
                                      sill=False, frame=TRIM, leaf='#536665'))
                    if not lod:
                        bx(f, x-.65, x+.65, 0, .63, -.27, .27, FOUNDATION, 'concrete', 'b')
                        bx(f, x-.65, x+.65, .63, .95, -.27, .10, FOUNDATION, 'concrete', 'b')
                        bx(f, x-.84, x+.84, 0, .96, 2.43, 2.55, TRIM, 'wood', 'b')
                        for xx in (x-.68, x+.68):
                            bx(f, xx-.055, xx+.055, .79, .90, .27, 2.45, TRIM, 'wood', 'b')
                        lamp(f, x+.71, 1.91)
                else:
                    openings.append(W(x, .98, 1.02, 2.22, bars=(0, 1),
                                      frame=TRIM, head=None, depth=.15))
                    if eave > 4.5:
                        openings.append(W(x, .92, 3.71, 4.85, bars=(0, 1),
                                          frame=TRIM, head=None, depth=.15))
                    if not lod:
                        for xx in (x-.56, x+.49):
                            bx(f, xx, xx+.07, 0, .045, .98, 2.28, TRIM, 'wood', 'b')
                        q(f, x-.56, x+.56, 2.22, 2.29, .05, TRIM, 'wood')
                        for lo, hi in ((x-.85, x-.57), (x+.57, x+.85)):
                            q(f, lo, hi, 1.02, 2.23, .025, SHUTTER, 'wood')
                            if tall:
                                q(f, lo, hi, 3.72, 4.85, .025, SHUTTER, 'wood')
            wall(f, length, -.68, eave, color, openings, lod, 'brick')

        face(mesh, a, b, elevation)
    pitched(mesh, x0, x1, y0, y1, eave, pitch, axis=axis, hip=hip, over=.34,
            color=ROOF, gable=TRIM, lod=lod)


def draw(mesh, record, lod, pieces):
    range_shell(mesh, lod, (-4.22, 3.65, 11.04, 24.35), 3.14, 23, WING, 3, hip=True)
    range_shell(mesh, lod, (-4.15, 3.24, -11.20, 11.04), 5.58, 27, BRICK, 4)
    range_shell(mesh, lod, (-4.46, 3.25, -24.38, -11.20), 3.14, 23, WING, 3, hip=True)
    range_shell(mesh, lod, (3.05, 7.08, -3.53, 3.46), 3.07, 26, WING, 1, axis='u')
    # The large west portico is open below the pediment, unlike the small
    # rear extension. Its ridge accounts for the higher central scan returns.
    pitched(mesh, -5.65, -.37, -3.06, 3.06, 5.59, 33,
            over=.34, color=ROOF, gable=TRIM, lod=lod, ends=(True, False))
    for y in (-2.87, -.99, .99, 2.87):
        mesh.box(-5.66, -5.43, y-.115, y+.115, .35, 5.52,
                 'wood', TRIM, 'd')
    mesh.box(-5.95, -4.12, -3.19, 3.19, 5.42, 5.59, 'wood', TRIM, 'd')


draw.angle = -14.5
build = turned(draw)
