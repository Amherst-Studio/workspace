"""Long apartment block behind the North East Street parking approach.

The west gable, lower connecting gable and east cross gable are measured
separately. Gray roof and south-side porch line are visible in MassGIS 2025.
Porch construction, siding, doors and windows are inferred.
"""
import sys
from pathlib import Path

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import panel, shell
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_39_toa_9797'
IDS = ['toa-9797']
ANGLE = -9.61
SIDING = '#c5c0b3'
TRIM = '#e0dbcd'
ROOF = '#7b7d7c'
PLINTH = '#9c9387'

CELLS = [
    (box(-23, -9, -4.5, 9), [(0, .51, 10.01), (0, -.51, 8.74)]),
    (box(-4.5, -9, 7.54, 9), [(0, .50, 5.76), (0, -.47, 5.57)]),
    (box(7.54, -9, 21, 9), [(.68, 0, .27), (-.63, 0, 16.83)]),
]


def facade(m, p0, p1, h0, h1, lod):
    height = min(h0, h1)
    along = p1[0] - p0[0]
    front = along > abs(p1[1] - p0[1])

    def build_wall(f, length):
        ops = []
        door_centers = []
        if front and height > 2.65:
            for u in (-15.6, -10.6, 1.6, 5.0, 11.4, 15.0):
                x = (u - p0[0]) * length / along
                if .66 < x < length - .66:
                    ops.append(W(x, 1.0, .13, 2.26, door=True,
                                 leaf='#5c5348', frame=TRIM, depth=.23))
                    door_centers.append(x)
        if length > 1.6:
            count = max(1, round(length / 2.8))
            for j in range(count):
                x = length * (j + .5) / count
                if height > 2.62 and all(abs(x - e) > 1.18 for e in door_centers):
                    ops.append(W(x, 1.04, 1.06, 2.34, bars=(0, 1), frame=TRIM, head=None))
                if height > 4.8:
                    ops.append(W(x, 1.04, 3.35, 4.57, bars=(0, 1), frame=TRIM, head=None))
        wall(f, length, -.7, .04, PLINTH, lod=lod, slot='stone')
        wall(f, length, .04, height, SIDING, ops, lod, 'clapboard')
        if not lod:
            for x in door_centers:
                bx(f, x-.60, x+.60, 0, .47, -.22, .13, PLINTH, 'stone', '')
                bx(f, x-.60, x+.60, .47, .65, -.22, -.05, PLINTH, 'stone', '')
        if abs(h0 - h1) > .003:
            panel(f, [(0, 0, height), (length, 0, height),
                      (length, 0, h1), (0, 0, h0)], 'clapboard', SIDING)
        f.poly([(0, -.025, h0-.16), (length, -.025, h1-.16),
                (length, -.025, h1), (0, -.025, h0)], 'wood', TRIM)
    face(m, p0, p1, build_wall)


def draw(m, record, lod, pieces):
    outline = orient(Polygon(uv(record['ring'], ANGLE)), sign=1)
    shell(m, outline, CELLS, facade, ROOF, SIDING, lod)
    # Both vent stacks can be seen on the west gable in the aerial.
    for x, y, height in [(-10.8, -.58, 9.1), (-12.7, 1.25, 8.05)]:
        m.box(x-.19, x+.19, y-.15, y+.15, height-.25, height+.54,
              'metal', '#595753', 'd')


draw.angle = ANGLE
build = turned(draw)
