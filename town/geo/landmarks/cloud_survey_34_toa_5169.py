"""Hospice of the Fisher Home, west wing.

MEASURED: shingled west and south ridges, the west hip, and low inside roof.
FOUND: red brick, pale grouped sash, green double entry and window awning.
https://www.fisherhome.org/
INFERRED: the parts of the east service wall hidden by the other wing.
MADE UP: service lights and exact rear opening spacing.
"""
import math
import sys
from pathlib import Path

from shapely import box, orient_polygons
from shapely.geometry import Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import panel, shell
from old_campus_common import Mesh, W, bays, bx, face, q, uv, wall

NAME = 'cloud_survey_34_toa_5169'
IDS = ['toa-5169']
BRICK = '#ad7748'
WHITE = '#e7e5d9'
SIDING = '#d8d9d2'
GREEN = '#32765e'
AWNING = '#00543c'
ROOF = '#c6c1ba'
MEMBRANE = '#dddcd2'


def facade(model, a, b, h0, h1, lod):
    west = max(a[0], b[0]) < -8 and a[1] > b[1]
    south = min(a[1], b[1]) < -10
    siding = not west and (south or min(a[0], b[0]) > 3)
    wall_color = SIDING if siding else BRICK
    material = 'clapboard' if siding else 'brick'

    def draw(m, length):
        eave = min(h0, h1)
        ops = []
        glass_bays = []
        doors = []
        if west:
            for station, width, door in ((10.8, 1.55, False), (7.3, 1.55, False),
                                          (3.85, 1.72, False), (-3.1, 1.55, True),
                                          (-5.68, 2.30, False)):
                center = length * (station - a[1]) / (b[1] - a[1])
                if width/2+.10 < center < length-width/2-.10:
                    (doors if door else glass_bays).append((center, width))
        elif length > 3.0:
            centers = bays(length, max(1, round(length / 3.1)), .36)
            for index, center in enumerate(centers):
                service = a[0] > 4.5 and b[1] > a[1] and index == 0 and length > 5
                (doors if service else glass_bays).append((center, 1.25))
        for x, width in glass_bays:
            ops.append(W(x, width, .76, 2.20, bars=(2, 2), frame=WHITE,
                         head=None, depth=.15))
        for x, width in doors:
            ops.append(W(x, width, .08, 2.18, door=True, frame=WHITE,
                         leaf=GREEN if west else '#77786e', depth=.27))
        wall(m, length, -.34, eave, wall_color, ops, lod, material)
        panel(m, [(0, 0, eave), (length, 0, eave), (length, 0, h1), (0, 0, h0)],
              material, wall_color)
        m.poly([(0, -.028, h0-.14), (length, -.028, h1-.14),
                (length, -.028, h1), (0, -.028, h0)], 'wood', WHITE)
        if lod:
            return
        for x, width in glass_bays:
            if west:
                q(m, x-width/2, x+width/2, .22, .74, .027, WHITE, 'wood')
            if west and width > 2:
                l, r = x-width/2-.13, x+width/2+.13
                m.poly([(l, -.67, 2.18), (r, -.67, 2.18),
                        (r, 0, 2.49), (l, 0, 2.49)], 'paint', AWNING)
                q(m, l, r, 2.12, 2.18, .67, GREEN, 'paint')
        for x, width in doors:
            if west:
                for j in (x-width/2-.105, x+width/2):
                    q(m, j, j+.105, .10, 2.24, .048, WHITE, 'wood')
                q(m, x-width/2-.105, x+width/2+.105, 2.18, 2.30, .048, WHITE, 'wood')
                q(m, x-.026, x+.026, .14, 2.12, -.235, GREEN, 'wood')
            bx(m, x-width/2-.22, x+width/2+.22, 0, .63, -.16, .08,
               '#aba498', 'concrete', '')
            bx(m, x-width/2-.14, x-width/2-.03, .03, .11, 1.68, 1.88,
               '#564b42', 'metal', '')

    face(model, a, b, draw)


def build(record, lod, mesh, pieces):
    angle = 7.8
    ring = orient_polygons(Polygon(uv(record['ring'], angle)))
    model = Mesh()
    cells = [
        (box(-12, -1.8, -1.48, 17), [(.58, 0, 7.68), (-.48, 0, 2.84)]),
        (box(-12, -8.0, -1.48, -1.8),
         [(.56, 0, 7.93), (-.52, 0, 3.25), (0, .75, 8.94), (0, -.51, 3.53)]),
        (box(-12, -20, -1.48, -8.0), [(0, 0, 3.04)]),
        (box(-1.48, -20, 15, -2.65), [(.45, 0, 4.36), (-.46, 0, 5.34)]),
        (box(-1.48, -2.65, 15, 8.08), [(0, 0, 3.29)]),
        (box(-1.48, 8.08, 8.4, 16), [(0, .49, -.75), (0, -.47, 9.25)]),
        (box(8.4, 8.08, 15, 16), [(0, 0, 3.27)]),
    ]
    def material(x, y, dx, dy, _):
        return ('roof_membrane', MEMBRANE) if not (dx or dy) else ('roof_asphalt', ROOF)

    shell(model, ring, cells, facade, material, SIDING, lod, exact_walls=True)
    for x, y in ((-4.3, -3.7), (-3.8, -3.6)):
        model.tube((x, y, 4.80), (x, y, 5.62), .13, n=8,
                   slot='metal', color='#a2a8a6')
    mesh.add(model, yaw=math.radians(angle))
