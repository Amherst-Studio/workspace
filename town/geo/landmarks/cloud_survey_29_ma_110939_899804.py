"""Russell Street dental office, Hadley. LOOKS UNPROVEN.

MEASURED: clipped square hip, pale central deck and nine skylights.
FOUND: the 2025 MassGIS roof and public GIS dental-office pin agree.
INFERRED: west entry from parking and sidewalk; office masonry.
MADE UP: side and rear window pattern, fittings and entrance details.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import flat, square
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_29_ma_110939_899804'
IDS = ['ma-110939_899804']
ANGLE = 26.65
PLATE = 11.06
WALL = '#a48b78'
TRIM = '#aaa494'
FRAME = '#565650'
GLASS = '#435253'
ROOF = '#b9a084'
PLANES = (
    (.558, 0, 13.40),
    (-.568, 0, 12.67),
    (0, .558, 13.13),
    (0, -.593, 13.16),
    (0, 0, PLATE),
)


def clip(poly, a, b, c):
    size = math.hypot(a, b)
    if size < 1e-8:
        return poly if c <= 0 else Polygon()
    nx, ny = a/size, b/size
    px, py = -c/size*nx, -c/size*ny
    depth = abs(c)/size + 150
    return poly.intersection(Polygon([
        (px + s*90*ny - t*depth*nx, py - s*90*nx - t*depth*ny)
        for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))
    ]))


def roofing(mesh, outline, lod):
    for a, b, c in PLANES:
        patch = outline
        for d, e, f in PLANES:
            patch = clip(patch, a-d, b-e, c-f)
        if a == b == 0:
            flat(mesh, patch, PLATE, 'roof_membrane', '#dedbd1')
        else:
            flat(mesh, patch, lambda u, v: a*u+b*v+c, 'roof_asphalt', ROOF)

    for u in (-2.0, -.35, 1.30):
        for v in (-1.75, -.02, 1.71):
            mesh.box(u-.43, u+.43, v-.39, v+.39, PLATE-.02, PLATE+.13,
                     'metal', TRIM, 'bd')
            mesh.box(u-.34, u+.34, v-.30, v+.30, PLATE+.13, PLATE+.18,
                     'glass', GLASS, 'bd')
    if not lod:
        mesh.tube((7.6, 2.7, 8.24), (7.6, 2.7, 8.71), .11,
                  n=8, slot='metal', color=TRIM)


def window(center, width=1.45):
    return W(center, width, .92, 2.55, frame=FRAME, glass=GLASS,
             bars=(1, 0), depth=.19, head=None)


def elevation(mesh, a, b, side, lod):
    def features(f, length):
        if side == 1:
            apertures = [window(x) for x in (4, 9.4, 21.5, 26)]
            apertures.append(W(15.3, 2.75, .035, 2.135, frame=FRAME,
                               glass=GLASS, bars=(1, 0), head=None,
                               depth=.32, sill=False))
        elif side == 0:
            apertures = [window(x) for x in (4.0, 8.5, 13.2, 20.1)]
            apertures.append(W(27, 1.12, -.05, 2.05, door=True,
                               frame=FRAME, depth=.18, head=None))
        elif side == 2:
            apertures = [window(x, 1.62) for x in (4.0, 8.4, 13.1, 18.7, 23.5, 27)]
        else:
            apertures = [window(x, 1.10) for x in (5.2, 10.5, 19.2, 25.6)]
        wall(f, length, -.60, 4.04, WALL, apertures, lod)
        if not lod:
            if side == 1:
                bx(f, 13.45, 17.15, 0, .95, -.07, .03, TRIM, 'concrete', 'b')
                bx(f, 13.38, 17.22, 0, 1.02, 2.73, 2.89, FRAME, 'metal_panel', 'b')
                for x in (15.05, 15.53):
                    bx(f, x-.14, x+.14, -.31, -.24, .98, 1.02, TRIM, 'metal')
            for x in (.37, length-.37):
                bx(f, x-.044, x+.044, .025, .12, .13, 3.98, FRAME, 'metal', 'b')
    face(mesh, a, b, features)

    def heights(p):
        return [x*p[0]+y*p[1]+z for x, y, z in PLANES]

    aa, bb = heights(a), heights(b)
    samples = {0., 1.}
    for i in range(len(PLANES)):
        for j in range(i):
            first, last = aa[i]-aa[j], bb[i]-bb[j]
            if first*last < 0:
                samples.add(first/(first-last))
    points = []
    for t in sorted(samples):
        p = tuple(x+(y-x)*t for x, y in zip(a, b))
        points.append((*p, max(4.04, min(heights(p)))))
    for p, q in zip(points, points[1:]):
        if math.dist(p[:2], q[:2]) < .01:
            continue
        bottom_p, bottom_q = (*p[:2], 4.04), (*q[:2], 4.04)
        if q[2] > 4.046:
            mesh.poly([bottom_p, bottom_q, q], 'metal_panel', TRIM)
        if p[2] > 4.046:
            mesh.poly([bottom_p, q, p], 'metal_panel', TRIM)


def draw(mesh, record, lod, pieces):
    ring = square(uv(record['ring'], ANGLE))
    roofing(mesh, Polygon(ring).buffer(.19, join_style=2), lod)
    for i, a in enumerate(ring):
        elevation(mesh, a, ring[(i+1) % len(ring)], i, lod)


draw.angle = ANGLE
build = turned(draw)
