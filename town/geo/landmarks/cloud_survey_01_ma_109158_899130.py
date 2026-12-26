"""Survey of the detached field building. See the research note for confidence."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_01_ma_109158_899130'
IDS = ['ma-109158_899130']

WALL = '#a7a49b'
TRIM = '#ccc9bf'
ROOF = '#b3b5b5'
DOOR = '#858982'
EAVE = 4.32
RIDGE = 8.01


def between(a, b, fraction):
    return tuple(x + fraction * (y-x) for x, y in zip(a, b))


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], 3.2)
    ridge_north = between(ring[0], ring[1], .385)
    ridge_south = between(ring[3], ring[2], .385)
    for edge, a in enumerate(ring):
        b = ring[(edge + 1) % 4]

        def facade(f, length):
            openings = []
            if edge == 3:
                openings.append(W(3.5, 1.0, -.03, 2.1, door=True, leaf=DOOR,
                                  frame=TRIM, depth=.15, head=None))
            wall(f, length, -.23, EAVE, WALL, openings, lod, 'metal_panel')
            if edge in (0, 2):
                ridge_x = length * (.385 if edge == 0 else .615)
                f.poly([(0, 0, EAVE), (length, 0, EAVE), (ridge_x, 0, RIDGE)],
                       'metal_panel', WALL)
                half_width = 1.83 if edge == 2 else 1.50
                left, right = length/2-half_width, length/2+half_width
                q(f, left, right, -.035, 3.05, .035, DOOR, 'metal_panel')
                for x in (left, right):
                    bx(f, x-.045, x+.045, .005, .11, -.035, 3.13, TRIM, 'metal_panel')
                bx(f, left+.045, right-.045, .005, .11, 3.05, 3.13, TRIM, 'metal_panel')
                if not lod:
                    for row in range(1, 7):
                        q(f, left+.045, right-.045, row*.44, row*.44+.018,
                          .042, '#696f68', 'metal_panel')
                    bx(f, length/2-.12, length/2+.12, .04, .11, 1.0, 1.06,
                       '#50554f', 'metal')
            else:
                bx(f, 0, length, 0, .09, EAVE-.12, EAVE, TRIM, 'metal_panel')
            if not lod:
                for x in (.06, length-.06):
                    bx(f, x-.038, x+.038, 0, .055, -.14, EAVE-.13, TRIM, 'metal_panel')

        face(mesh, a, b, facade)

    roof_panels = [
        [(*ring[1], EAVE), (*ring[2], EAVE), (*ridge_south, RIDGE), (*ridge_north, RIDGE)],
        [(*ridge_north, RIDGE), (*ridge_south, RIDGE), (*ring[3], EAVE), (*ring[0], EAVE)],
    ]
    for panel in roof_panels:
        mesh.poly(panel, 'roof_seam', ROOF)
        if not lod:
            a, b, c, d = panel
            for i in range(1, 44):
                t = i / 44
                ends = [between(a, b, t-.0004), between(a, b, t+.0004),
                        between(d, c, t+.0004), between(d, c, t-.0004)]
                mesh.poly([(x, y, z+.018) for x, y, z in ends], 'roof_seam', '#a0a4a3')


draw.angle = 3.2
build = turned(draw)
