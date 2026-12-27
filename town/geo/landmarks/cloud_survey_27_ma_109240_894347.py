"""Green agricultural outbuilding near Hockanum Road. LOOKS UNPROVEN.

MEASURED: Rectangular 26.9 by 16.8 m plan. The scan shows three adjacent
roof zones, separated at local x -5.3 and 2.8 m. Each zone has a different
ridge or upper pitch. The south ground is as low as -1.19 m.
FOUND: MassGIS 2025 shows muted green roof sheeting, two visible changes
in roof profile and an apron on the south.
INFERRED: Metal facade, apron-side equipment doors and service fittings.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import bx, face, q, turned

NAME = 'cloud_survey_27_ma_109240_894347'
IDS = ['ma-109240_894347']
ROOF = '#8a937c'
WALL = '#aaa89a'
DARK = '#777e6c'
TRIM = '#9b9e8b'
BASE = '#8a8272'
X = [-13.45, -5.3, 2.8, 13.44]
SOUTH, NORTH = -8.4, 8.4
WEST_JOIN = (5.26 - (7.78 - .718 * 3.86)) / (.718 - .18)
MIDDLE_JOIN = (5.34 - (6.74 - .71 * 2.12)) / (.71 - .187)


def gable(y, ridge, height, south, north):
    return height - max(south * (ridge - y), north * (y - ridge))


def base(y):
    return 5.34 + .187 * y if y < MIDDLE_JOIN else gable(y, 2.12, 6.74, .71, .405)


def west(y):
    return 5.26 + .18 * y if y < WEST_JOIN else gable(y, 3.86, 7.78, .718, .705)


def east(y):
    return gable(y, -.108, 7.556, .416, .414)


def divisions(function, knots):
    return [(y, function(y)) for y in (SOUTH, *knots, NORTH)]


def end_wall(mesh, start, finish, profile, low, openings, lod):
    def facade(wall, length):
        top = min(z for _, z in profile) - .09
        for (x, z), (y, next_z) in zip(profile, profile[1:]):
            wall.poly([(x, 0, top), (y, 0, top), (y, 0, next_z), (x, 0, z)],
                      'metal_panel', WALL)
        q(wall, 0, length, low, .12, 0, BASE, 'concrete')
        last = 0
        panels = []
        for x, width, height in openings:
            left, right = x - width / 2, x + width / 2
            upper = .12 + height
            panels.append((last, left))
            last = right
            q(wall, left, right, upper, top, 0, WALL, 'metal_panel')
            q(wall, left, right, .12, upper, -.14, DARK, 'metal_panel')
            for edge in (left, right):
                bx(wall, edge - .045, edge + .045, -.15, .045,
                   .12, upper, TRIM, 'metal')
            bx(wall, left - .045, right + .045, -.15, .06,
               upper, upper + .11, TRIM, 'metal')
            if not lod:
                for z in (.63, 1.22, 1.81):
                    q(wall, left + .06, right - .06, z, z + .02,
                      -.134, TRIM, 'metal')
                bx(wall, right - .25, right - .16, -.14, -.06,
                   1.04, 1.16, '#484d43', 'metal')
        panels.append((last, length))
        for a, b in panels:
            q(wall, a, b, .12, top, 0, WALL, 'metal_panel')
            if not lod:
                for j in range(1, int(length / .52)):
                    x = j * .52
                    if a + .05 < x < b - .05:
                        q(wall, x, x + .021, .13, top, .008, TRIM, 'metal_panel')
        if not lod:
            bx(wall, .22, .31, 0, .07, .32, top, TRIM, 'metal')
    face(mesh, start, finish, facade)


def draw(mesh, record, lod, pieces):
    profiles = [(west, (WEST_JOIN, 3.86)),
                (base, (MIDDLE_JOIN, 2.12)),
                (east, (-.108,))]
    for i, (function, knots) in enumerate(profiles):
        left, right = X[i:i + 2]
        roof = divisions(function, knots)
        for (y0, z0), (y1, z1) in zip(roof, roof[1:]):
            mesh.poly([(left, y0, z0), (right, y0, z0),
                       (right, y1, z1), (left, y1, z1)], 'roof_seam', ROOF)
        width = right - left
        south, north = function(SOUTH), function(NORTH)
        doors = [(width * .50, 3.65, 2.58)] if i != 1 else [(2.0, 1.05, 2.10)]
        end_wall(mesh, (left, SOUTH), (right, SOUTH), [(0, south), (width, south)],
                 -1.23, doors, lod)
        end_wall(mesh, (right, NORTH), (left, NORTH), [(0, north), (width, north)],
                 -.15, [], lod)
        if i == 0:
            end_wall(mesh, (left, NORTH), (left, SOUTH),
                     [(NORTH - y, z) for y, z in reversed(roof)], -1.23, [], lod)
        if i == 2:
            end_wall(mesh, (right, SOUTH), (right, NORTH),
                     [(y - SOUTH, z) for y, z in roof], -.94, [], lod)
    # Close the real height transitions between the three roof sections.
    for i, x in enumerate(X[1:-1]):
        first, k0 = profiles[i]
        second, k1 = profiles[i + 1]
        knots = sorted({SOUTH, NORTH, *k0, *k1})
        for y, z in zip(knots, knots[1:]):
            a0, a1, b0, b1 = first(y), first(z), second(y), second(z)
            d0, d1 = a0 - b0, a1 - b1
            intervals = [y, z]
            if d0 * d1 < 0:
                intervals.insert(1, y + (z - y) * d0 / (d0 - d1))
            for lo, hi in zip(intervals, intervals[1:]):
                points = [(x, lo, second(lo)), (x, hi, second(hi)),
                          (x, hi, first(hi)), (x, lo, first(lo))]
                if abs(first((lo + hi) / 2) - second((lo + hi) / 2)) > .003:
                    if abs(first(lo) - second(lo)) < .001:
                        points.pop()
                    if abs(first(hi) - second(hi)) < .001:
                        points.pop(2)
                    mesh.poly(points, 'metal_panel', DARK)


draw.angle = -19
build = turned(draw)
