"""Two-wing ranch near Rocky Hill Road. LOOKS UNPROVEN.

MEASURED: gable pitches and driveway-side garage wing from scan and aerial.
FOUND: the 2025 orthophoto shows the two main ridges, terrace and drive.
INFERRED: garage access on the southwest and the entry at the inner return.
MADE UP: exterior cladding, windows, leaves and other fittings.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'engine')]
from old_campus_common import W, bx, face, turned, uv, wall
from roofs import _Wing, _emit, _rect_poly, _side

NAME = 'cloud_survey_29_ma_111127_901514'
IDS = ['ma-111127_901514']
ANGLE = -32.4
EAVE = 3.04
WALL = '#9eaa9e'
TRIM = '#ded8ca'
DOOR = '#78726b'
GLASS = '#455252'
ROOF = '#747573'

# Cover the surveyed outline, preserving the higher perpendicular end bay.
GABLES = (
    ((1.63, 11.54, -6.22, 15.64), 3.19, (0, 1), (.447, .526)),
    ((-11.13, 2.98, -11.20, -3.10), 3.00, (2, 3), (.633, .454)),
    ((-17.33, -10.52, -12.33, -.90), 4.99, (2, 3), (.938, .787)),
    ((-1.89, 2.95, 2.41, 7.00), 3.01, (2, 3), (.714, .419)),
    ((1.8, 8.14, 1.68, 7.55), 5.20, (2, 3), (.617, .458)),
)


def elevation(mesh, a, b, side, lod):
    def features(f, length):
        apertures = []
        if side in (8, 9):
            count = 1 if side == 8 else 2
            for i in range(count):
                center = length*(i+.5)/count
                apertures.append(W(center, 2.49, .06, 2.27,
                                   frame=TRIM, glass=DOOR, depth=.16,
                                   head=None, sill=False))
        elif side in (10, 1):
            apertures.append(W(length*.53, .99, .10, 2.20, frame=TRIM,
                               glass=GLASS, depth=.23, head=None, sill=False))
        elif length > 3.9:
            count = round(length/4.3)
            for i in range(count):
                apertures.append(W(length*(i+.5)/count, 1.18, 1.02, 2.32,
                                   frame=TRIM, glass=GLASS, bars=(0, 1),
                                   depth=.14, head=None))
        wall(f, length, -.55, EAVE, WALL, apertures, lod, 'clapboard')
        if lod:
            return
        if side in (8, 9):
            for o in apertures:
                x, y = o['x0'], o['x1']
                bx(f, x+.06, y-.06, -.15, -.10, .105, 2.22, DOOR, 'metal_panel', 'b')
                for z in (.53, .95, 1.37, 1.79):
                    bx(f, x+.08, y-.08, -.10, -.075, z, z+.018, '#67635f', 'metal_panel', 'b')
        if side in (10, 1):
            center = length*.53
            bx(f, center-.67, center+.67, 0, .72, -.04, .095, '#aaa69c', 'concrete', 'b')
            bx(f, center-.78, center+.78, 0, .52, 2.40, 2.54, TRIM, 'wood', 'b')
            bx(f, center+.23, center+.32, -.23, -.14, 1.03, 1.075, DOOR, 'metal')
            bx(f, center+.67, center+.87, .015, .135, 1.86, 2.12, DOOR, 'metal')
        if length > 3.1:
            bx(f, .22, .30, .01, .13, .08, EAVE-.08, TRIM, 'metal', 'b')
    face(mesh, a, b, features)


def roof_span(bounds):
    # The angled drive-side eave wraps past the line from which pitch is measured.
    if bounds[0] < -17:
        return (*bounds[:2], -11.26, -3.11)
    return bounds


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    wings = [_Wing(_rect_poly(bounds, (.33,)*4),
                   [_side(roof_span(bounds), side, z, slope) for side, slope in zip(sides, pitches)])
             for bounds, z, sides, pitches in GABLES]
    _emit(mesh, wings, ring, dict(z=EAVE), dict(
        to=lambda u, v, z: (u, v, z), slot='roof_asphalt', color=ROOF,
        wslot='clapboard', wcol=WALL, trim=TRIM, lod=lod))
    for side, a in enumerate(ring):
        elevation(mesh, a, ring[(side+1) % len(ring)], side, lod)
    mesh.box(5.46, 6.03, 3.30, 3.89, 5.57, 6.94, 'brick', '#8b766b', 'd')


draw.angle = ANGLE
build = turned(draw)
