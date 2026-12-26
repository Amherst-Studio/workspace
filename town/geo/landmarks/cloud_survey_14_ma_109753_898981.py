"""Hadley two-family exterior. LOOKS UNPROVEN.

MEASURED: main and east parallel ridges, south cross-gable, north shed,
and step between main and east roofs. FOUND: silver-gray roof and west
drive approach in 2025 MassGIS imagery. INFERRED: west entrance.
MADE UP: siding and trim colors, window rhythms, doors and exterior lamps.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mesh import Mesh
from cloud_survey_14_common import trimmed_plane
from cloud_north_amherst_homes_common import O, wall
from old_campus_common import bx, face, lamp, steps


NAME = 'cloud_survey_14_hadley_cross_gable'
IDS = ['ma-109753_898981']
SIDING = '#c1b8a7'
TRIM = '#dfdacf'
SILVER = '#cfceca'
WEST, SEAM, EAST = -6.94, 5.79, 10.10
WING_EAST = 1.91
SOUTH, JOINT, BREAK, EAST_NORTH, NORTH = -15.78, -3.23, 7.58, 8.37, 12.50
RIDGE, MAIN, CROSS = 2.231, 9.016, -2.229
EAST_RIDGE = 2.331


def main(y):
    if y <= RIDGE:
        return MAIN + .626 * (y - RIDGE)
    at_break = MAIN - .657 * (BREAK - RIDGE)
    if y <= BREAK:
        return MAIN - .657 * (y - RIDGE)
    return at_break - .402 * (y - BREAK)


def wing(x):
    slope = .635 if x < CROSS else .653
    return 6.873 - slope * abs(x - CROSS)


def east(y):
    slope = .636 if y < EAST_RIDGE else .649
    return 8.328 - slope * abs(y - EAST_RIDGE)


def window(center, high=False, width=.96):
    z = 3.78 if high else 1.02
    return O(center, width, z, z + 1.34, cols=2, rows=2, trim=TRIM)


def door(center):
    return O(center, 1.20, .24, 2.39, 'door', leaf='#4c4e46', trim=TRIM, transom=.27)


def build(record, lod, m, pieces):
    local = Mesh()

    def elevation(start, end, profile, openings=(), entry=None):
        wall(local, start, end, -.64, profile, SIDING, openings, lod,
             corners=(True, True), trim=TRIM)
        if entry is not None and not lod:
            def details(frame, length):
                steps(frame, entry - .71, entry + .71, .24)
                lamp(frame, entry + .89, 1.97)
                bx(frame, entry-.78, entry+.78, 0, .35, 2.44, 2.57, TRIM, "wood")

            face(local, start, end, details)

    def along_y(x, start, end, fn, breaks, openings=(), entry=None):
        levels = sorted([(0, fn(start)), (abs(end-start), fn(end))]
                        + [(abs(y-start), fn(y)) for y in breaks
                           if min(start, end) < y < max(start, end)])
        elevation((x, start), (x, end), levels, openings, entry)

    def along_x(y, start, end, fn, breaks, openings=(), entry=None):
        levels = sorted([(0, fn(start)), (abs(end-start), fn(end))]
                        + [(abs(x-start), fn(x)) for x in breaks
                           if min(start, end) < x < max(start, end)])
        elevation((start, y), (end, y), levels, openings, entry)

    # Outer perimeter is counter-clockwise. Roof and wall meet at their shared height.
    along_x(SOUTH, WEST, WING_EAST, wing, (CROSS,), [window(2.25), window(6.25)])
    along_y(WING_EAST, SOUTH, JOINT, lambda y: wing(WING_EAST), (),
            [window(2.55), window(6.5, width=1.35), window(10.2)])
    along_x(JOINT, WING_EAST, SEAM, lambda x: main(JOINT), (), [window(1.89), window(1.89, True)])
    along_x(JOINT, SEAM, EAST, lambda x: east(JOINT), (), [door(2.35)], 2.35)
    along_y(EAST, JOINT, EAST_NORTH, east, (EAST_RIDGE,),
            [window(2.2), window(5.82), window(9.35), window(4.1, True), window(7.6, True)])
    along_x(EAST_NORTH, EAST, SEAM, lambda x: east(EAST_NORTH), (), [window(2.1)])
    along_y(SEAM, EAST_NORTH, NORTH, main, (), [window(2.0, width=.76)])
    along_x(NORTH, SEAM, WEST, lambda x: main(NORTH), (),
            [window(2.2, width=1.20), window(6.2), window(10.7)])
    along_y(WEST, NORTH, JOINT, main, (RIDGE, BREAK),
            [window(2.4), window(5.9), door(9.3), window(13.4),
             window(6.2, True), window(9.3, True), window(12.5, True)], 9.3)
    along_y(WEST, JOINT, SOUTH, lambda y: wing(WEST), (),
            [window(2.6), window(6.7, width=1.28), window(10.3)])

    def panel(points, fn, color=SILVER, fascia=()):
        trimmed_plane(local, points, fn, 'roof_seam', color, fascia, lod, TRIM)

    # Clip the valleys at the intersection of the cross gable and the main slope.
    join_height = main(JOINT)
    left = CROSS - (6.873 - join_height) / .635
    right = CROSS + (6.873 - join_height) / .653
    tip = RIDGE + (6.873 - MAIN) / .626
    panel([(WEST, JOINT), (left, JOINT), (CROSS, tip), (right, JOINT),
           (SEAM, JOINT), (SEAM, RIDGE), (WEST, RIDGE)], lambda x, y: main(y), fascia=(4, 6))
    panel([(WEST, SOUTH), (CROSS, SOUTH), (CROSS, tip), (left, JOINT),
           (WEST, JOINT)], lambda x, y: wing(x), '#dedfdf', (0, 4))
    panel([(CROSS, SOUTH), (WING_EAST, SOUTH), (WING_EAST, JOINT),
           (right, JOINT), (CROSS, tip)], lambda x, y: wing(x), '#dedfdf', (0, 1))
    for low, high in ((RIDGE, BREAK), (BREAK, NORTH)):
        panel([(WEST, low), (SEAM, low), (SEAM, high), (WEST, high)],
              lambda x, y: main(y), fascia=(1, 2, 3) if high == NORTH else (3,))
    for low, high in ((JOINT, EAST_RIDGE), (EAST_RIDGE, EAST_NORTH)):
        panel([(SEAM, low), (EAST, low), (EAST, high), (SEAM, high)],
              lambda x, y: east(y), '#bec2c1', (1, 2) if high == EAST_NORTH else (0, 1))

    local.poly([(WEST, JOINT, wing(WEST)), (left, JOINT, join_height),
                (WEST, JOINT, join_height)], 'clapboard', SIDING)
    local.poly([(right, JOINT, join_height), (WING_EAST, JOINT, wing(WING_EAST)),
                (WING_EAST, JOINT, join_height)], 'clapboard', SIDING)
    joints = (JOINT, RIDGE, EAST_RIDGE, BREAK, EAST_NORTH)
    for y0, y1 in zip(joints, joints[1:]):
        local.poly([(SEAM, y0, east(y0)), (SEAM, y1, east(y1)),
                    (SEAM, y1, main(y1)), (SEAM, y0, main(y0))], 'clapboard', SIDING)

    m.add(local, yaw=math.radians(1.564))
