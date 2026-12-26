"""Russell Street medical office with intersecting hips. LOOKS UNPROVEN.

MEASURED: roof blocks from the record, 2025 MassGIS and the survey scan.
FOUND: standing professional building at the public GIS medical-office pin.
INFERRED: north parking entrance and south street-facing window bands.
MADE UP: cladding, openings, door hardware and secondary approaches.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'engine')]
from old_campus_common import W, bx, face, turned, uv, wall
from roofs import _Wing, _emit, _rect_poly, _side

NAME = 'cloud_survey_29_ma_111595_900197'
IDS = ['ma-111595_900197']
ANGLE = 30.5
CEILING = 7.02
WALL = '#a69786'
TRIM = '#b9b6ad'
FRAME = '#6b6660'
GLASS = '#445358'
ROOF = '#858680'
HIPS = (
    ((-16.40, -2.10, -9.59, 3.76), 7.62, (1.21, 1.40, .420, .517)),
    ((-5.94, 13.24, -10.68, 5.79), 7.49, (.96, .381, .461, .510)),
    ((-1.83, 9.18, 1.15, 15.88), 7.25, (1.35, .331, 1.34, .694)),
    ((-6.23, -1.65, 2.0, 5.52), 6.31, (.102, .39, .339, .420)),
    ((-.70, 3.78, -4.43, -.02), 12.99, (.36, .35, .33, .33)),
)


def windows(length, near_street):
    count = max(1, math.floor(length/3.30))
    for k in range(count):
        center = length*(k+.5)/count
        width = 1.56 if near_street else 1.18
        for bottom in (1.13, 4.14):
            yield W(center, width, bottom, bottom+1.43, frame=FRAME,
                    glass=GLASS, bars=(1, 0), depth=.18, head=None)


def elevation(mesh, a, b, side, lod):
    def features(f, length):
        near_street = side in (5, 7)
        openings = list(windows(length, near_street)) if length > 3.2 else []
        if side in (8, 11):
            center = length*.57
            openings = [o for o in openings if o['z0']>3 or
                        not (o['x0']<center+1.38 and o['x1']>center-1.38)]
            openings.append(W(center, 2.35, .08, 2.18, bars=(1, 0),
                              frame=FRAME, glass=GLASS, depth=.26,
                              head=None, sill=False))
        wall(f, length, -.64, CEILING, WALL, openings, lod, 'clapboard')
        if lod:
            return
        bx(f, 0, length, 0, .06, 3.21, 3.31, TRIM, 'wood', 'b')
        if side in (8, 11):
            bx(f, center-1.62, center+1.62, 0, 1.01, 2.75, 2.91,
               FRAME, 'metal_panel', 'b')
            bx(f, center-1.51, center+1.51, 0, .89, -.01, .07,
               TRIM, 'concrete', 'b')
            for x in (center-.22, center+.22):
                bx(f, x-.12, x+.12, -.25, -.17, .99, 1.03, TRIM, 'metal')
        if length > 1.2:
            bx(f, .20, .29, .018, .12, .03, CEILING-.12, FRAME, 'metal', 'b')
    face(mesh, a, b, features)


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    wings = [_Wing(_rect_poly(bounds, (.19,)*4),
                   [_side(bounds, side, eave, slope)
                    for side, slope in enumerate(slopes)])
             for bounds, eave, slopes in HIPS]
    _emit(mesh, wings, ring, dict(z=CEILING), dict(
        to=lambda u, v, z: (u, v, z), slot='roof_asphalt', color=ROOF,
        wslot='clapboard', wcol=WALL, trim=TRIM, lod=lod))
    for side, a in enumerate(ring):
        elevation(mesh, a, ring[(side+1) % len(ring)], side, lod)


draw.angle = ANGLE
build = turned(draw)
