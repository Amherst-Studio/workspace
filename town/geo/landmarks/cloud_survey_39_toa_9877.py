"""North East Street apartments.

MEASURED: survey footprint, ground profile and stepped roof planes.
FOUND: MassGIS 2025 aerial shows the south parking approach, entry paths,
gray roofs, and rear paved areas.
INFERRED: individual entry bays beneath the south roof.
MADE UP: wall finish, window placement and lower wall details.
"""
import math
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_39_toa_9877'
IDS = ['toa-9877']
ANGLE = -9.07
ROOF = '#747878'
TRIM = '#d6d1c5'
SIDING = '#b6afa1'
BASE = '#8a8073'
# Walk center lines read from the north-up 2025 aerial, in local u.
APPROACHES = (-17.25, -10.8, -3.2, 2.4, 7.0)

# Each patch is bounded by its wing and the intersection lines of its
# roof planes. A plane is (slope along the block, slope across it, height).
WEST = [(0, .69, 7.92), (0, -.64, 7.65), (0, 0, 5.77)]
END_WEST = [(.67, 0, 15.83), (-.65, 0, -1.83), (0, 0, 5.77)]
JOIN = [(.76, 0, 9.04), (-.44, 0, 5.81), (0, -.25, 7.14)]
MAIN = [(0, .32, 8.28), (0, -.32, 7.36),
        (.52, 0, 6.51), (-.5, 0, 12.06)]
EAST = [(0, .68, 6.98), (0, -.65, 9.25)]
REAR_WEST = [(0, -.54, 5.25), (0, .12, 3.65)]
REAR_EAST = [(0, -.45, 6.64)]


def keep_below(area, a, b, c):
    """Intersect with ax + by + c <= 0."""
    length = math.hypot(a, b)
    if length < 1e-8:
        return area if c <= 0 else Polygon()
    nx, ny = a / length, b / length
    x, y = -c / length * nx, -c / length * ny
    tangent = (-ny * 100, nx * 100)
    ends = [(x + tangent[0], y + tangent[1]), (x - tangent[0], y - tangent[1])]
    return area.intersection(Polygon(ends + [(u - nx * 200, v - ny * 200)
                                               for u, v in reversed(ends)]))


def polygons(shape):
    if shape.geom_type == 'Polygon':
        if shape.area > 1e-6:
            yield orient(shape, sign=1)
    elif hasattr(shape, 'geoms'):
        for part in shape.geoms:
            yield from polygons(part)


def roof_facets(outline):
    cells = [
        (box(-30, -15, -13.8, 15), END_WEST),
        (box(-13.8, -15, -4.8, 15), WEST),
        (box(-4.8, -15, -.5, 1.55), JOIN),
        (box(-4.8, 1.55, -.5, 15), REAR_WEST),
        (box(-.5, -15, 11.82, 2.95), MAIN),
        (box(-.5, 2.95, 11.82, 15), REAR_EAST),
        (box(11.82, -15, 30, 15), EAST),
    ]
    for bounds, planes in cells:
        wing = outline.intersection(bounds)
        for a, b, c in planes:
            facet = wing
            for aa, bb, cc in planes:
                facet = keep_below(facet, a - aa, b - bb, c - cc)
            for part in polygons(facet):
                yield part, (a, b, c)


def panel(mesh, points, slot, color):
    """Draw a strip with a triangular end when its edges meet."""
    unique = []
    for point in points:
        if all(math.dist(point, prior) > .002 for prior in unique):
            unique.append(point)
    if len(unique) >= 3:
        mesh.poly(unique, slot, color)


def facade(m, p0, p1, h0, h1, lod):
    height = min(h0, h1)
    south = p1[0] > p0[0] + abs(p1[1] - p0[1])
    def draw(f, length):
        if length < .003:
            return
        ops = []
        # Keep the openings away from the corners of each roof section.
        if length > 1.6:
            entries = []
            if south and height > 2.5:
                for u in APPROACHES:
                    x = (u - p0[0]) / (p1[0] - p0[0]) * length
                    if .55 < x < length - .55:
                        entries.append(x)
                        ops.append(W(x, .96, .04, 2.17, door=True, depth=.22,
                                     leaf='#45403a', frame=TRIM))
            count = max(1, round(length / 2.65))
            for i in range(count):
                x = (i + .5) * length / count
                if height > 2.65 and all(abs(x - entry) > 1.15 for entry in entries):
                    ops.append(W(x, 1.05, 1.03, 2.22, bars=(1, 0), head=None, frame=TRIM))
                if height > 4.85:
                    ops.append(W(x, 1.12, 3.44, 4.58, bars=(1, 0), head=None, frame=TRIM))
        wall(f, length, -.47, -.01, BASE, lod=lod, slot='block')
        wall(f, length, -.01, height, SIDING, ops, lod, 'clapboard')
        if not lod:
            for o in ops:
                if o.get('door'):
                    bx(f, o['x0'] - .12, o['x1'] + .12, 0, .23, -.16, .045, BASE, 'stone', '')
                    x = o['x1'] + .17
                    bx(f, x, x + .09, 0, .07, 1.85, 2.02, '#6b6559', 'metal', '')
        if abs(h0 - h1) > .003:
            panel(f, [(0, 0, height), (length, 0, height),
                      (length, 0, h1), (0, 0, h0)], 'clapboard', SIDING)
        f.poly([(0, -.018, h0 - .13), (length, -.018, h1 - .13),
                (length, -.018, h1), (0, -.018, h0)], 'wood', TRIM)
    face(m, p0, p1, draw)


def risers(mesh, p, end, plane, facets):
    """Close exposed steps along a wing joint, split at the other roof's seams."""
    x, y = p
    dx, dy = end[0] - x, end[1] - y
    length2 = dx*dx + dy*dy
    length = math.sqrt(length2)
    a, b, c = plane
    breaks = {0., 1.}
    for neighbor, _ in facets:
        for u, v in neighbor.exterior.coords:
            t = ((u - x)*dx + (v - y)*dy) / length2
            if 0 < t < 1 and abs((u - x)*dy - (v - y)*dx) < .001*length:
                breaks.add(t)
    times = sorted(breaks)
    for start, stop in zip(times, times[1:]):
        if (stop - start)*length < .003:
            continue
        mid = (start + stop)/2
        probe = Point(x + mid*dx + .003*dy/length,
                      y + mid*dy - .003*dx/length)
        for neighbor, (aa, bb, cc) in facets:
            if not neighbor.covers(probe):
                continue
            left = (x + start*dx, y + start*dy)
            right = (x + stop*dx, y + stop*dy)
            diffs = [(a-aa)*u + (b-bb)*v + c-cc for u, v in (left, right)]
            if max(diffs) <= .008:
                break
            if diffs[0]*diffs[1] < 0:
                t = diffs[0]/(diffs[0] - diffs[1])
                cross = tuple(u + t*(v-u) for u, v in zip(left, right))
                if diffs[0] < 0:
                    left = cross
                else:
                    right = cross
            u, v = left
            w, z = right
            panel(mesh, [(u, v, aa*u + bb*v + cc), (w, z, aa*w + bb*z + cc),
                         (w, z, a*w + b*z + c), (u, v, a*u + b*v + c)],
                  'clapboard', SIDING)
            break


def draw(m, record, lod, pieces):
    outline = orient(Polygon(uv(record['ring'], ANGLE)), sign=1)
    facets = list(roof_facets(outline))
    for part, (a, b, c) in facets:
        points = list(part.exterior.coords[:-1])
        heights = [a * x + b * y + c for x, y in points]
        for triangle in polygons(constrained_delaunay_triangles(part)):
            corners = list(triangle.exterior.coords[:-1])
            if triangle.area > .0001:
                m.poly([(x, y, a*x + b*y + c) for x, y in corners], 'roof_asphalt', ROOF)
        for i, p in enumerate(points):
            j = (i + 1) % len(points)
            end = points[j]
            dx, dy = end[0] - p[0], end[1] - p[1]
            length = math.hypot(dx, dy)
            if length < .004:
                continue
            probe = Point((p[0] + end[0]) / 2 + .003 * dy / length,
                          (p[1] + end[1]) / 2 - .003 * dx / length)
            if not outline.covers(probe):
                facade(m, p, end, heights[i], heights[j], lod)
            else:
                risers(m, p, end, (a, b, c), facets)


draw.angle = ANGLE
build = turned(draw)
