"""Field barn near Lawrence Plain Road, Hadley. LOOKS UNPROVEN.

MEASURED: 40 by 11 m footprint, 8.925 m ridge with a 1.038 m west
offset in the building frame, and pitches of 0.674 and 0.696 rise/run.
FOUND: The 2025 MassGIS aerial shows a white uninterrupted roof between
cultivated fields. A field track runs along its west side.
INFERRED: Vertical sheet cladding, west equipment doors, south personnel
entry and a concrete plinth. No ground-level facade photograph was found.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import bx, face, offset, q

NAME = 'cloud_survey_27_ma_111409_896889'
IDS = ['ma-111409_896889']
RIDGE = 1.038
ROOF = '#e3e4df'
WALL = '#b5b1a2'
DOOR = '#8d8e83'
TRIM = '#c8c7bf'
CONCRETE = '#99958b'


def across(p):
    return -p[0] + .0069 * p[1]


def elevation(p):
    u = across(p)
    return 8.925 - max(.674 * (RIDGE - u), .696 * (u - RIDGE)) + .004 * p[1]


def split(a, b):
    u, v = across(a), across(b)
    if (u - RIDGE) * (v - RIDGE) < 0:
        t = (RIDGE - u) / (v - u)
        return [a, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])), b]
    return [a, b]


def frontages(mesh, ring, lod):
    for edge, a in enumerate(ring):
        b = ring[(edge + 1) % 4]
        roofline = split(a, b)

        def draw(wall, length):
            eave = min(map(elevation, roofline)) - .1
            for p, r in zip(roofline, roofline[1:]):
                x, y = math.dist(a, p), math.dist(a, r)
                wall.poly([(x, 0, eave), (y, 0, eave),
                           (y, 0, elevation(r)), (x, 0, elevation(p))],
                          'metal_panel', WALL)
            q(wall, 0, length, -.45, .18, 0, CONCRETE, 'concrete')
            if edge == 0:
                openings = [(7.2, 4.7, 3.62), (25.8, 4.7, 3.62)]
            elif edge == 1:
                openings = [(2.2, 1.05, 2.28)]
            else:
                openings = []
            last = 0
            runs = []
            for x, width, top in openings:
                left, right = x - width / 2, x + width / 2
                runs.append((last, left))
                last = right
                q(wall, left, right, top, eave, 0, WALL, 'metal_panel')
                q(wall, left, right, .18, top, -.135, DOOR, 'metal_panel')
                for j in (left, right):
                    bx(wall, j - .044, j + .044, -.145, .033,
                       .18, top, TRIM, 'metal')
                bx(wall, left - .044, right + .044, -.145, .05,
                   top, top + .08, TRIM, 'metal')
                if not lod:
                    bx(wall, right - .23, right - .16, -.138, -.06,
                       1.02, 1.16, '#414543', 'metal')
                    if width > 2:
                        for z in (.76, 1.44, 2.12, 2.80):
                            q(wall, left + .05, right - .05, z, z + .02,
                              -.13, TRIM, 'metal')
            runs.append((last, length))
            for x, y in runs:
                q(wall, x, y, .18, eave, 0, WALL, 'metal_panel')
                if not lod:
                    for i in range(1, int(length / .51)):
                        seam = i * .51
                        if x + .05 < seam < y - .05:
                            q(wall, seam, seam + .022, .19, eave, .007,
                              TRIM, 'metal_panel')
            if not lod and edge in (0, 2):
                for x in (.28, length - .40):
                    bx(wall, x, x + .085, .012, .104, .28, eave,
                       TRIM, 'metal')

        face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    ring = record['ring']
    frontages(mesh, ring, lod)
    roof = offset(ring, .14)
    south = split(roof[1], roof[2])[1]
    north = split(roof[3], roof[0])[1]
    for panel in ([roof[0], roof[1], south, north],
                  [south, roof[2], roof[3], north]):
        mesh.poly([(*p, elevation(p)) for p in panel], 'roof_seam', ROOF)
        for a, b in zip(panel, panel[1:] + panel[:1]):
            if abs(across(a) - RIDGE) < .01 and abs(across(b) - RIDGE) < .01:
                continue
            face(mesh, a, b, lambda wall, length: wall.poly(
                [(0, 0, elevation(a) - .14), (length, 0, elevation(b) - .14),
                 (length, 0, elevation(b)), (0, 0, elevation(a))],
                'metal_panel', TRIM))
