"""Echo Hill townhouse row, 1965 (toa-16502).

MEASURED: three paired roof runs, north walk, six south deck bays and grade.
FOUND: 2025 MassGIS aerial; Echo Hill family exterior research.
INFERRED: brick and paired entrance and window arrangement from other rows.
INVENTED: exact openings, door hardware, end walls, and deck supports.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, lamp, q, wall
from mesh import Mesh

NAME = 'cloud_survey_37_toa_16502'
IDS = ['toa-16502']
ANGLE = math.radians(178)
CUTS = (-14.65, -9.75, -4.8, .15, 5.1, 10.05, 15.05)
FRONT = -8.0
BACK = 1.83
YARD = 8.44
DECK = 1.31
BRICKS = ('#784d40', '#7b4c3d', '#815647')
ROOF = '#79766f'
CAP = '#b9b8ad'
TRIM = '#645a51'


def front(f, length, lod, brick, mirror, grade, eave):
    door_x = length * (.73 if mirror else .27)
    bay_x = length - door_x
    threshold = grade + .08
    openings = [
        W(door_x, 1.04, threshold, threshold + 2.10, door=True,
          depth=.29, frame='#deddd3', leaf='#deddd3', head=None),
        W(door_x, .94, 4.23, 5.40, frame=TRIM, bars=(0, 1), sill=True, head=None),
        W(bay_x, 1.52, 1.98, 3.28, frame=TRIM, bars=(1, 0), sill=True, head=None),
        W(bay_x, 1.52, 4.18, 5.53, frame=TRIM, bars=(1, 0), sill=True, head=None),
    ]
    wall(f, length, -1.48, eave, brick, openings, lod)
    if not lod:
        q(f, bay_x - .75, bay_x + .75, 3.28, 4.18, .018, TRIM, 'wood')
        bx(f, door_x - .63, door_x + .63, -.01, .49, threshold - .20,
           threshold, '#a39c8e', 'concrete', '')
        lamp(f, door_x + (.65 if not mirror else -.65), threshold + 1.82)


def rear(f, length, lod, brick, mirror, eave):
    door_x = length * (.60 if mirror else .40)
    wall(f, length, -1.48, eave, brick, [
        W(door_x, 1.83, DECK + .07, DECK + 2.13, depth=.17, bars=(1, 0), frame=TRIM),
        W(length * .52, 1.58, 4.37, 5.52, bars=(1, 0), frame=TRIM, sill=True, head=None),
        W(length * .57, 1.10, -.73, 1.21, door=True, depth=.25, frame=TRIM),
    ], lod)


def build(b, lod, m, pieces):
    shell = Mesh()
    for i, (left, right) in enumerate(zip(CUTS, CUTS[1:])):
        group = i // 2
        shift = .37 if group == 1 else 0
        vf, vb = FRONT + shift, BACK + shift
        ridge = -3.075 + shift
        peak = (8.40, 8.37, 8.35)[group]
        brick = BRICKS[group]

        def height(v):
            return peak - .414 * abs(v - ridge)

        grade = (1.02, 1.14, 1.10, 1.01, .96, .98)[i]
        face(shell, (left, vf), (right, vf),
             lambda f, length: front(f, length, lod, brick, bool(i % 2), grade, height(vf)))
        face(shell, (right, vb), (left, vb),
             lambda f, length: rear(f, length, lod, brick, bool(i % 2), height(vb)))

        for a, c in ((vf - .17, ridge), (ridge, vb + .17)):
            shell.poly([(left, a, height(a)), (right, a, height(a)),
                        (right, c, height(c)), (left, c, height(c))], 'roof_asphalt', ROOF)
        for v, sign in ((vf - .17, -1), (vb + .17, 1)):
            eave = height(v)
            shell.box(left, right, min(v, v + sign*.06), max(v, v + sign*.06),
                      eave - .14, eave - .012, 'wood', TRIM)
        for x, flip in ((left, True), (right, False)):
            end = [(x, vf, -1.48), (x, vb, -1.48), (x, vb, height(vb)),
                   (x, ridge, peak), (x, vf, height(vf))]
            shell.poly(end[::-1] if flip else end, 'brick', brick)

        shell.box(left + .08, right - .08, vb - .02, YARD, DECK - .23, DECK,
                  'concrete', '#a9a69b')
        shell.box(left + .10, right - .10, YARD - .08, YARD + .015, DECK + .87,
                  DECK + .95, 'wood', '#827b6e')
        if not lod:
            for j in range(1, 22):
                x = left + (right - left)*j/22
                shell.box(x - .025, x + .025, YARD - .067, YARD - .02,
                          DECK, DECK + .88, 'wood', '#817969')
            center = (left + right)/2
            shell.box(center - .09, center + .09, YARD - .39, YARD - .21,
                      -1.48, DECK - .22, 'wood', TRIM)
        for x in ([left, right] if i == 5 else [left]):
            shell.box(x - .08, x + .08, vb, YARD + .03, -1.48, 2.32, 'brick', brick)
            shell.box(x - .10, x + .10, vb, YARD + .06, 2.32, 2.41, 'concrete', CAP)
        if i in (1, 3):
            for a, c in ((vf - .07, ridge), (ridge, vb + .07)):
                lo, hi = right - .11, right + .11
                top = [(lo, a, height(a) + .24), (hi, a, height(a) + .24),
                       (hi, c, height(c) + .24), (lo, c, height(c) + .24)]
                shell.poly(top, 'metal', CAP)
                for p, t in ((0, 3), (2, 1)):
                    u, v = top[p], top[t]
                    shell.poly([(u[0], u[1], u[2] - .36), (v[0], v[1], v[2] - .36),
                                v, u][::-1], 'brick', brick)
                for v in ((a,) if a < ridge else (c,)):
                    z = height(v)
                    ends = [(lo, v, z - .12), (hi, v, z - .12),
                            (hi, v, z + .24), (lo, v, z + .24)]
                    shell.poly(ends if v == a else ends[::-1], 'brick', brick)
    m.add(shell, yaw=ANGLE)
