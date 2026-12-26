"""Tillson Farm service building.

Measured: three gabled sections and west projection from the survey scan.
Seen: gray roof, several vents and south/east paved access in MassGIS 2025.
Inferred: wall finish and openings aligned to the visible access pads.
Unproven: exact facade treatment, door count, and service hardware.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import bx, face, q, turned

NAME = 'cloud_survey_26_toa_3476'
IDS = ['toa-3476']

ROOF = '#a09d91'
WALL = '#a29f93'
PLINTH = '#929187'
FLASHING = '#606561'
DOOR = '#70746e'

# East and west use the same low gable. The center has its own shallower pitch.
WEST = (5.75, .326)
CENTER = (6.30, .185)
EAST = (5.75, .326)
WEST_END, WEST_BREAK, EAST_BREAK, EAST_END = -16.29, -11.55, 3.65, 18.37
EAVE = 9.82


def height(profile, v):
    peak, pitch = profile
    return peak - pitch * abs(v)


def roof(m, u0, u1, v0, v1, profile):
    for a, b in ((v0, 0), (0, v1)):
        m.poly([(u0, a, height(profile, a)), (u1, a, height(profile, a)),
                (u1, b, height(profile, b)), (u0, b, height(profile, b))],
               'roof_asphalt', ROOF)


def end_fill(m, u, lo, hi, low, high, east):
    for a, b in ((lo, 0), (0, hi)):
        points = [(u, a, height(low, a)), (u, b, height(low, b)),
                  (u, b, height(high, b)), (u, a, height(high, a))]
        if points[0] == points[-1]:
            points.pop()
        if points[1] == points[2]:
            points.pop(2)
        m.poly(points if east else points[::-1], 'metal_panel', WALL)


def eave_wall(m, p0, p1, top, grade, lod, entries=()):
    def draw(f, length):
        bottom = grade - .36
        if lod:
            q(f, 0, length, bottom, top, 0, WALL, 'metal_panel')
            for x, width, h in entries:
                q(f, x - width / 2, x + width / 2, grade,
                  grade + h, .012, DOOR, 'metal_panel')
            return

        def pier(a, b):
            q(f, a, b, bottom, grade + .24, .012, PLINTH, 'concrete')
            q(f, a, b, grade + .24, top, 0, WALL, 'metal_panel')

        last = 0
        for x, width, h in entries:
            a, b = x - width / 2, x + width / 2
            pier(last, a)
            z = grade + h
            q(f, a, b, z, top, 0, WALL, 'metal_panel')
            q(f, a, b, bottom, grade, 0, PLINTH, 'concrete')
            q(f, a, b, grade, z, -.14, DOOR, 'metal_panel')
            bx(f, a, a + .065, -.13, .021, grade, z, FLASHING, 'metal')
            bx(f, b - .065, b, -.13, .021, grade, z, FLASHING, 'metal')
            bx(f, a + .065, b - .065, -.13, .021, z - .065, z, FLASHING, 'metal')
            bx(f, a + .065, b - .065, -.13, .16, grade - .06,
               grade - .001, PLINTH, 'concrete')
            if width > 2:
                for index in range(1, 6):
                    seam = grade + index * h / 6
                    q(f, a + .065, b - .065, seam, seam + .013, -.135,
                      FLASHING, 'metal')
            bx(f, b - .24, b - .18, -.133, -.08, grade + .94,
               grade + 1.03, FLASHING, 'metal')
            last = b
        pier(last, length)
        q(f, 0, length, top - .12, top, .044, FLASHING, 'metal')
    face(m, p0, p1, draw)


def draw(m, b, lod, pieces):
    sections = ((WEST_END, WEST_BREAK, WEST, ((2.15, 2.7, 2.13),), ()),
                (WEST_BREAK, EAST_BREAK, CENTER,
                 ((2.3, 3.2, 2.8), (7.1, 1.06, 2.1), (12.8, 2.5, 2.55)),
                 ((4.0, 1.06, 2.10),)),
                (EAST_BREAK, EAST_END, EAST, ((8.8, 2.5, 2.3),), ()))
    for u0, u1, profile, south, north in sections:
        eave = height(profile, EAVE)
        roof(m, u0, u1, -EAVE, EAVE, profile)
        eave_wall(m, (u0, -EAVE), (u1, -EAVE), eave, -.18, lod, south)
        eave_wall(m, (u1, EAVE), (u0, EAVE), eave, -.19, lod, north)
    for u, low, east in ((WEST_BREAK, WEST, False), (EAST_BREAK, EAST, True)):
        end_fill(m, u, -EAVE, EAVE, low, CENTER, east)

    east_eave = height(EAST, EAVE)
    flat = (east_eave, 0)
    eave_wall(m, (EAST_END, -EAVE), (EAST_END, EAVE), east_eave, -.09, lod,
              ((7.2, 1.06, 2.10), (13.6, 2.5, 2.4)))
    end_fill(m, EAST_END, -EAVE, EAVE, flat, EAST, True)

    # The narrow west projection shares the pitch and ridge of the low west roof.
    west_tip, half = -21.16, 3.89
    roof(m, west_tip, WEST_END, -half, half, WEST)
    tip_eave = height(WEST, half)
    eave_wall(m, (west_tip, half), (west_tip, -half), tip_eave, .0, lod,
              ((3.0, 2.3, 2.25),))
    end_fill(m, west_tip, -half, half, (tip_eave, 0), WEST, False)
    for v in (-half, half):
        a, c = ((WEST_END, v), (west_tip, v)) if v < 0 else ((west_tip, v), (WEST_END, v))
        eave_wall(m, a, c, tip_eave, 0, lod)
    for a, c in ((-EAVE, -half), (half, EAVE)):
        p = [(WEST_END, c, -.5), (WEST_END, a, -.5),
             (WEST_END, a, height(WEST, a)), (WEST_END, c, height(WEST, c))]
        m.poly(p, 'metal_panel', WALL)

    for u, v in ((-6.8, -4.3), (-3.5, 1.4), (.8, -4.8), (2.1, 5.1),
                 (4.2, 4.9), (5.7, 4.8), (8.1, -4.7), (12.5, -4.3)):
        profile = CENTER if WEST_BREAK < u < EAST_BREAK else EAST
        z = height(profile, v)
        m.tube((u, v, z - .15), (u, v, z + .25), .15,
               n=8 if not lod else 5, slot='metal', color=FLASHING)


draw.angle = -4.68
build = turned(draw)
