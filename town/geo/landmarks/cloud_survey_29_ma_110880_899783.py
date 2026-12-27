"""Hadley Post Office.

MEASURED: MassGIS aerial and survey scan show a clipped hip with a light
membrane deck, a brown sloping skirt, and a recessed northwest corner.
FOUND: the Hadley postal location is corroborated by the postal directory.
INFERRED: the visitor approach is from the east lot and south walkway.
MADE UP: masonry tone, fenestration, service fittings and door hardware.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cloud_common import flat
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_29_ma_110880_899783'
IDS = ['ma-110880_899783']
ANGLE = 2.62
DECK = 6.65
EAVE = 4.12
BRICK = '#946e5b'
TRIM = '#aea99a'
FRAME = '#655e55'
GLASS = '#414a49'

# Roof planes in building coordinates, as (u coefficient, v coefficient, intercept).
PLANES = (
    (0, 0, DECK, 'roof_membrane', '#e4e2d7'),
    (.50, 0, 8.78, 'roof_asphalt', '#756456'),
    (-.51, 0, 8.35, 'roof_asphalt', '#756456'),
    (0, .51, 11.75, 'roof_asphalt', '#756456'),
    (0, -.53, 13.84, 'roof_asphalt', '#756456'),
    (.49, 0, 5.94, 'roof_asphalt', '#756456'),
)


def clip(region, a, b, c):
    """Intersect the roof polygon with a*u + b*v + c <= 0."""
    size = math.hypot(a, b)
    if size < 1e-8:
        return region if c <= 0 else Polygon()
    nx, ny = a / size, b / size
    px, py = -c / size * nx, -c / size * ny
    depth = abs(c) / size + 200
    corners = [(px + s * 100 * ny - t * depth * nx,
                py - s * 100 * nx - t * depth * ny)
               for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
    return region.intersection(Polygon(corners))


RETURN_SOUTH = (0, -.51, 10.55, 'roof_asphalt', '#756456')


def roof(mesh, outline):
    # At the reentrant corner the larger of the two return planes wins,
    # forming a continuous valley instead of a step between roof sections.
    west = PLANES[-1]
    south = RETURN_SOUTH
    for winning, other in ((west, south), (south, west)):
        a, b, c = winning[:3]
        d, e, f = other[:3]
        region = clip(outline, d-a, e-b, f-c)
        planes = PLANES[:5] + (winning,)
        for a, b, c, slot, color in planes:
            patch = region
            for d, e, f, _, _ in planes:
                patch = clip(patch, a-d, b-e, c-f)
            flat(mesh, patch, lambda u, v: a*u + b*v + c, slot, color)


def glazing(center, width, low, high, bars=(1, 0)):
    return W(center, width, low, high, bars=bars, head=None,
             depth=.19, frame=FRAME, glass=GLASS, sill=False)


def fascia(mesh, a, b):
    # Carry the masonry to each sloping roof plane, especially at the return.
    def value(plane, u, v):
        x, y, z = plane[:3]
        return x*u + y*v + z

    planes = (*PLANES, RETURN_SOUTH, (0, 0, EAVE))
    samples = {0., 1.}
    for i, first in enumerate(planes):
        for second in planes[i+1:]:
            start = value(first, *a) - value(second, *a)
            end = value(first, *b) - value(second, *b)
            if start * end < 0:
                samples.add(start / (start-end))
    points = []
    for t in sorted(samples):
        u, v = (a[k] + t*(b[k]-a[k]) for k in range(2))
        heights = [value(plane, u, v) for plane in planes]
        z = min(*heights[:5], max(*heights[5:7]))
        points.append((u, v, max(EAVE, z)))
    for start, end in zip(points, points[1:]):
        if math.dist(start[:2], end[:2]) < .002:
            continue
        base_start, base_end = (*start[:2], EAVE), (*end[:2], EAVE)
        if end[2] > EAVE+.002:
            mesh.poly([base_start, base_end, end], 'brick', BRICK)
        if start[2] > EAVE+.002:
            mesh.poly([base_start, end, start], 'brick', BRICK)


def facade(mesh, a, b, lod, side):
    def build_wall(f, length):
        openings = []
        if side == 5:
            openings = [glazing(4.3, 2.35, .04, 2.14)]
            openings += [glazing(x, 1.7, 1.08, 2.34) for x in (9, 13, 17)]
            openings.append(W(28, 1.06, -.23, 1.87, door=True, frame=FRAME, head=None))
        elif side == 4:
            openings = [glazing(x, 1.52, 1.00, 2.27) for x in (4.3, 8.4, 12.5)]
        elif side == 3:
            openings = [glazing(x, 1.23, 1.5, 2.46) for x in (6.8, 12.1, 18.4)]
        elif side == 0:
            openings = [W(length*.53, 1.12, -.35, 1.75, door=True, frame=FRAME, head=None)]
        elif side == 2:
            openings = [W(length*.53, 2.55, -.28, 2.28, door=True, frame=FRAME, head=None)]
        wall(f, length, -.75, EAVE, BRICK, openings, lod)
        bx(f, 0, length, 0, .06, 3.99, EAVE, TRIM, 'metal', 'b')
        if lod:
            return
        if side == 5:
            bx(f, 2.73, 5.88, 0, 1.0, -.08, .035, '#96938b', 'concrete', 'b')
            bx(f, 2.84, 5.76, 0, .85, 2.61, 2.79, FRAME, 'metal_panel', 'b')
            bx(f, 3.80, 4.12, -.17, -.09, .99, 1.035, TRIM, 'metal')
            bx(f, 4.48, 4.80, -.17, -.09, .99, 1.035, TRIM, 'metal')
        if side in (0, 2):
            bx(f, length*.53-.24, length*.53+.24, 0, .17, 2.64, 2.81, FRAME, 'metal')
        for x in ([.28, length-.28] if side in (3, 5) else [.28]):
            bx(f, x-.045, x+.045, .018, .122, .15, 4.01, FRAME, 'metal', 'b')
    face(mesh, a, b, build_wall)


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    outline = orient(Polygon(ring))
    # The ring is the wall line. Small eaves cover the masonry-to-roof joint.
    roof(mesh, outline.buffer(.22, join_style=2))
    for side, a in enumerate(ring):
        b = ring[(side+1) % len(ring)]
        facade(mesh, a, b, lod, side)
        fascia(mesh, a, b)
    mesh.box(-1.7, -.8, 4.3, 5.3, DECK-.04, DECK+.34, 'metal_panel', '#827f71')


draw.angle = ANGLE
build = turned(draw)
