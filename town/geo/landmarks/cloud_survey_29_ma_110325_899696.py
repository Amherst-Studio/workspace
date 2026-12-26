"""Older Russell Street building with a raised entrance roof. LOOKS UNPROVEN.

MEASURED: gable, cross wing, entrance projection and high street-side mass.
FOUND: 2025 MassGIS shows the footprint and bright octagonal roof feature.
INFERRED: the south walk serves the main entry; period wood siding and trim.
MADE UP: cladding colour, sash pattern, porch details and service fittings.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'engine')]
from old_campus_common import W, bx, face, q, turned, uv, wall
from roofs import _Wing, _emit, _rect_poly, _side

NAME = 'cloud_survey_29_ma_110325_899696'
IDS = ['ma-110325_899696']
ANGLE = 2.4
EAVE = 3.62
WALL = '#b7b3a3'
TRIM = '#e0dacb'
DOOR = '#665952'
GLASS = '#455652'
ROOF = '#b9af8f'
HIPPED = (
    ((-6.60, 5.97, -11.73, 8.10), (.619, .649, None, None), 5.84),
    ((-9.44, 10.42, 2.64, 10.75), (.314, 1.047, .635, 1.44), 4.263),
    ((-2.52, 2.34, -15.51, -10.96), (.398, .458, .64, None), 3.72),
)


def window(center, width=1.07):
    return W(center, width, 1.03, 2.64, frame=TRIM, glass=GLASS,
             bars=(0, 1), depth=.17, head=None)


def upstairs(f, x, lod):
    q(f, x-.43, x+.43, 3.85, 5.32, .014, GLASS, 'glass')
    if lod:
        return
    for u in (x-.47, x+.47):
        bx(f, u-.06, u+.06, .005, .082, 3.80, 5.38, TRIM, 'wood', 'b')
    for z in (3.80, 4.56, 5.34):
        bx(f, x-.49, x+.49, .005, .085, z-.036, z+.045, TRIM, 'wood', 'b')


def elevation(mesh, a, b, side, lod):
    def features(f, width):
        if side == 7:
            apertures = [W(width*.51, 1.49, .16, 2.26, frame=TRIM,
                           glass=GLASS, bars=(1, 0), depth=.32,
                           head=None, sill=False)]
        elif side == 1:
            apertures = [window(x, 1.22) for x in (2.9, 6.5, 11.9, 16.2)]
            apertures.append(W(18.5, .93, -.02, 2.08, frame=TRIM,
                               door=True, depth=.13, head=None))
        elif width > 3.15:
            n = max(1, round(width/3.25))
            apertures = [window(width*(i+.5)/n) for i in range(n)]
        else:
            apertures = []
        wall(f, width, -.63, EAVE, WALL, apertures, lod, 'clapboard')
        if side in (4, 10):
            n = max(1, round(width/3.35))
            for i in range(n):
                upstairs(f, width*(i+.5)/n, lod)
        if lod:
            return
        if side == 7:
            center = width*.51
            bx(f, center-1.38, center+1.38, 0, .86, -.11, .03, TRIM, 'stone', 'b')
            bx(f, center-1.20, center+1.20, 0, .62, .02, .16, TRIM, 'stone', 'b')
            bx(f, center-1.45, center+1.45, 0, .62, 2.86, 3.04, TRIM, 'wood', 'b')
            bx(f, center+.18, center+.34, -.31, -.23, 1.09, 1.13, DOOR, 'metal')
            for x in (center-1.22, center+1.22):
                bx(f, x-.08, x+.08, .43, .58, .15, 2.86, TRIM, 'wood', 'b')
        if width > 2.1:
            bx(f, .13, .23, .005, .064, .04, EAVE-.015, TRIM, 'wood', 'b')
    face(mesh, a, b, features)


def tower(mesh, lod):
    """The roof return has a bright chamfered drum with a low cap."""
    center = (.10, -11.14)
    n = 8
    def rim(radius, z):
        return [(center[0] + radius*math.cos((i+.5)*math.tau/n),
                 center[1] + radius*math.sin((i+.5)*math.tau/n), z)
                for i in range(n)]
    courses = [(2.41, 4.13, WALL), (2.41, 10.81, WALL),
               (2.52, 10.99, TRIM), (2.50, 11.05, TRIM),
               (1.76, 11.10, TRIM), (1.76, 14.44, WALL),
               (1.93, 14.58, TRIM)]
    for (lower, z0, _), (upper, z1, tone) in zip(courses, courses[1:]):
        a, b = rim(lower, z0), rim(upper, z1)
        for i in range(n):
            j = (i+1) % n
            mesh.poly([a[i], a[j], b[j], b[i]], 'clapboard', tone)
    if not lod:
        upper = rim(1.76, 14.44)
        for k in (0, 2, 4, 6):
            a, b = upper[k][:2], upper[(k+1) % n][:2]
            def louver(f, length):
                x = length/2
                for u in (x-.27, x+.27):
                    bx(f, u-.035, u+.035, 0, .081, 12.28, 13.53, TRIM, 'wood', 'b')
                for z in (12.28, 13.46):
                    bx(f, x-.235, x+.235, 0, .081, z, z+.07, TRIM, 'wood', 'b')
                q(f, x-.235, x+.235, 12.35, 13.46, .028, '#797c71', 'metal_panel')
                for i in range(7):
                    z = 12.40 + .151*i
                    bx(f, x-.224, x+.224, .045, .077, z, z+.032, TRIM, 'wood', 'b')
            face(mesh, a, b, louver)
    edge = rim(1.93, 14.58)
    for i in range(n):
        mesh.poly([edge[i], edge[(i+1) % n], (*center, 15.20)],
                  'roof_seam', '#d1cec3')


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    wings = [_Wing(_rect_poly(bounds, (.32,)*4),
                   [_side(bounds, i, eave, pitch) for i, pitch in enumerate(pitches)
                    if pitch is not None])
             for bounds, pitches, eave in HIPPED]
    _emit(mesh, wings, ring, dict(z=EAVE), dict(
        to=lambda u, v, z: (u, v, z), slot='roof_asphalt', color=ROOF,
        wslot='clapboard', wcol=WALL, trim=TRIM, lod=lod))
    for side, a in enumerate(ring):
        elevation(mesh, a, ring[(side+1) % len(ring)], side, lod)
    tower(mesh, lod)


draw.angle = ANGLE
build = turned(draw)
