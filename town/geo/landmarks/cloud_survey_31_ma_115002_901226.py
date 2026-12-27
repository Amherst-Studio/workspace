"""Fort River agricultural greenhouse.

MEASURED: record alignment and longitudinal grade, plus the LiDAR arch section.
FOUND: the public aerial shows the northern house in a group of parallel
covered growing houses, with a drive at the east end and tracks on both sides.
INFERRED: galvanized ribs and pale diffuse greenhouse film.
MADE UP: end-door framing, handle, and ventilation details obscured in the aerial.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, turned, wall

NAME = 'cloud_survey_31_ma_115002_901226'
IDS = ['ma-115002_901226']
WEST, EAST = -30.9, 30.9
FOOT = -1.08
FILM = '#c3c7c1'
SIDE = '#b7bcb3'
RAIL = '#818c85'
BASE = '#838776'
DOOR = '#c4c8bc'

# Cross section sampled from mostly unobstructed returns along the middle.
# Some returns are below the cover, through the film.
PROFILE = (
    (-4.33, 3.02), (-3.85, 3.71), (-3.25, 4.10), (-2.55, 4.44),
    (-1.75, 4.73), (-.95, 4.88), (-.25, 4.85), (.45, 4.63),
    (1.2, 4.28), (1.95, 3.86), (2.65, 3.38), (3.25, 2.68),
    (3.67, 2.06),
)


def grade(u):
    return .0145 * u


def roof_point(u, section, lift=0):
    v, z = section
    return u, v, z + grade(u) + lift


def end_wall(m, u, east, profile, lod):
    # The center of the section clears the drive-facing sliding entry.
    left, right = profile[0][0], profile[-1][0]
    shoulder = min(profile[0][1], profile[-1][1]) + grade(u)
    a, b = (left, right) if east else (right, left)
    threshold = (.25 if east else -.48)
    center = abs(b - a) * .47

    def lower(f, length):
        opening = W(center, 2.38 if east else 1.17, threshold,
                    threshold + 2.10, depth=.12, head=None, sill=False,
                    bars=(1, 1) if east else (0, 1), frame=RAIL, glass=DOOR)
        top = opening['z1'] + .05
        wall(f, length, FOOT, shoulder, SIDE, (opening,), lod, 'paint')
        if not lod:
            x0, x1 = opening['x0'], opening['x1']
            bx(f, x0 - .11, x1 + .11, .08, .156, top, top + .064, RAIL, 'metal')
            bx(f, center + .13, center + .17, .092, .168, threshold + .95,
               threshold + 1.13, '#545a53', 'metal')
            bx(f, x0 - .09, x1 + .09, 0, .24, threshold - .1, threshold, BASE, 'concrete')

    face(m, (u, a), (u, b), lower)
    upper = [roof_point(u, p) for p in profile]
    panel = [(*upper[0][:2], shoulder), *reversed(upper)]
    if not east:
        panel.reverse()
    m.poly(panel, 'paint', FILM)


def draw(m, record, lod, pieces):
    profile = PROFILE if not lod else PROFILE[::2]
    for a, b in zip(profile, profile[1:]):
        m.poly([roof_point(WEST, a), roof_point(EAST, a),
                roof_point(EAST, b), roof_point(WEST, b)], 'roof_membrane', FILM)
    for section, eastward in ((profile[0], True), (profile[-1], False)):
        a, b = (WEST, EAST) if eastward else (EAST, WEST)
        v = section[0]
        za, zb = .58 + grade(a), .58 + grade(b)
        m.poly([(a, v, FOOT), (b, v, FOOT), (b, v, zb), (a, v, za)], 'metal_panel', BASE)
        m.poly([(a, v, za), (b, v, zb), roof_point(b, section),
                roof_point(a, section)], 'paint', SIDE)
        if not lod:
            m.tube((a, v, za + .09), (b, v, zb + .09), .036, n=6, slot='metal', color=RAIL)

    end_wall(m, EAST, True, profile, lod)
    end_wall(m, WEST, False, profile, lod)

    if not lod:
        for a, b in zip(profile, profile[1:]):
            m.poly([roof_point(-.46, a, .009), roof_point(.46, a, .009),
                    roof_point(.46, b, .009), roof_point(-.46, b, .009)],
                   'roof_membrane', '#a9ada5')
        for k in range(1, 25):
            u = WEST + k * (EAST - WEST) / 25
            for a, b in zip(profile, profile[1:]):
                m.poly([roof_point(u - .032, a, .018), roof_point(u + .032, a, .018),
                        roof_point(u + .032, b, .018), roof_point(u - .032, b, .018)],
                       'metal', RAIL)


draw.angle = math.degrees(math.atan2(13.41, 60.55))
build = turned(draw)
