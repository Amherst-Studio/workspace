"""Pasture outbuilding, Hadley.

MEASURED: The survey ring and LiDAR show a 32.5 m long agricultural
outbuilding with an offset ridge at 5.09 m, a short west pitch and a long
east pitch. Grade varies by less than 0.3 m around the ring.
FOUND: MassGIS 2025 orthophoto shows the light roof and four rows of paired
dark roof panels. The road approaches from the west. The south-west viewing angle shows both the gable and the road side.
INFERRED: The dark roof inserts are modeled as flush translucent strips.
MADE UP: Ground-level cladding, openings and their hardware are unproven.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import bx, face, offset, q

NAME = 'cloud_survey_27_ma_109101_894178'
IDS = ['ma-109101_894178']
ANGLE = math.radians(3)
RIDGE = -1.82
ROOF = '#dadbd8'
WEST_INSERT = '#c8c7c5'
EAST_INSERT = '#929188'
SIDING = '#a9aaa0'
TRIM = '#bdbfb6'
BASE = '#8d8b7e'
DOOR = '#85877b'


def across(x, y):
    return x * math.cos(ANGLE) + y * math.sin(ANGLE)


def level(x, y):
    u = across(x, y)
    return 5.086 - max(0.326 * (RIDGE - u), 0.335 * (u - RIDGE))


def split_edge(a, b):
    left, right = across(*a), across(*b)
    t = (RIDGE - left) / (right - left) if abs(right - left) > 0.01 else -1
    if 0 < t < 1:
        return a, tuple(x + t * (y - x) for x, y in zip(a, b)), b
    return a, b


def envelope_wall(mesh, ring, edge, lod):
    start, end = ring[edge], ring[(edge + 1) % 4]
    roofline = split_edge(start, end)

    def draw(wall, length):
        height = min(level(*p) for p in roofline) - 0.11
        for a, b in zip(roofline, roofline[1:]):
            xa, xb = math.dist(start, a), math.dist(start, b)
            wall.poly([(xa, 0, height), (xb, 0, height),
                       (xb, 0, level(*b)), (xa, 0, level(*a))],
                      'metal_panel', SIDING)
        q(wall, 0, length, -0.29, 0.18, 0, BASE, 'concrete')
        # Flush cladding is cut away at the doors to leave actual reveals.
        opening = {0: (length * .48, 3.6, 2.30),
                   2: (length * .45, 2.7, 2.28),
                   3: (length * .87, 0.96, 2.28)}.get(edge)
        cuts = [(0, length)]
        if opening:
            mid, width, top = opening
            a, b = mid - width / 2, mid + width / 2
            cuts = [(0, a), (b, length)]
            q(wall, a, b, top, height, 0, SIDING, 'metal_panel')
            q(wall, a, b, 0.18, top, -0.11, DOOR, 'metal_panel')
            bx(wall, a - .05, a + .04, -.12, .035, .18, top - .04, TRIM, 'metal')
            bx(wall, b - .04, b + .05, -.12, .035, .18, top - .04, TRIM, 'metal')
            bx(wall, a - .05, b + .05, -.12, .055, top - .04, top + .07, TRIM, 'metal')
            if not lod:
                bx(wall, b - .26, b - .19, -.11, -.035, 1.04, 1.16, '#4c4d46', 'metal')
                if width > 2:
                    for z in (.55, 1.17, 1.79):
                        q(wall, a + .05, b - .05, z, z + .018, -.107, TRIM, 'metal')
        for a, b in cuts:
            q(wall, a, b, .18, height, 0, SIDING, 'metal_panel')
            if not lod:
                for i in range(1, int(length / .48)):
                    x = i * .48
                    if a + .03 < x < b - .03:
                        q(wall, x, x + .018, .19, height, .006, TRIM, 'metal_panel')
        if not lod:
            for x in (.035, length - .12):
                bx(wall, x, x + .08, 0, .03, .18, height, TRIM, 'metal')
            if edge in (1, 3):
                x = .35 if edge == 1 else length - .45
                bx(wall, x, x + .08, .025, .105, .33, height, TRIM, 'metal')

    face(mesh, start, end, draw)


def build(record, lod, mesh, pieces):
    ring = record['ring']
    for edge in range(4):
        envelope_wall(mesh, ring, edge, lod)

    roof = offset(ring, .095)
    south = split_edge(roof[0], roof[1])[1]
    north = split_edge(roof[2], roof[3])[1]
    for plane in ([roof[0], south, north, roof[3]],
                  [south, roof[1], roof[2], north]):
        mesh.poly([(x, y, level(x, y)) for x, y in plane], 'roof_seam', ROOF)
        for a, b in zip(plane, plane[1:] + plane[:1]):
            if abs(across(*a) - RIDGE) < .01 and abs(across(*b) - RIDGE) < .01:
                continue
            face(mesh, a, b, lambda wall, length: wall.poly(
                [(0, 0, level(*a) - .12), (length, 0, level(*b) - .12),
                 (length, 0, level(*b)), (0, 0, level(*a))], 'metal_panel', TRIM))
    if not lod:
        # The panel rows are separated by uninterrupted roof between bays.
        for v in (-7.9, -2.5, 3.0, 10.3):
            for u, color in ((-4.45, WEST_INSERT), (1.0, EAST_INSERT)):
                corners = [(u - 1.1, v - .32), (u + 1.1, v - .32),
                           (u + 1.1, v + .32), (u - 1.1, v + .32)]
                xy = [(x * math.cos(ANGLE) - y * math.sin(ANGLE),
                       x * math.sin(ANGLE) + y * math.cos(ANGLE)) for x, y in corners]
                mesh.poly([(x, y, level(x, y) + .012) for x, y in xy], 'roof_seam', color)
