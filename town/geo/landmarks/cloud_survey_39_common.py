"""Roof and joint geometry for the stepped North East Street apartment blocks."""
import math
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon
from shapely.geometry.polygon import orient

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


def roof_facets(outline, cells):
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


def risers(mesh, p, end, plane, facets, siding):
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
                  'clapboard', siding)
            break


def shell(m, outline, cells, facade, roof, siding, lod):
    facets = list(roof_facets(outline, cells))
    for part, (a, b, c) in facets:
        points = list(part.exterior.coords[:-1])
        heights = [a * x + b * y + c for x, y in points]
        for triangle in polygons(constrained_delaunay_triangles(part)):
            corners = list(triangle.exterior.coords[:-1])
            if triangle.area > .0001:
                m.poly([(x, y, a*x + b*y + c) for x, y in corners], 'roof_asphalt', roof)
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
                risers(m, p, end, (a, b, c), facets, siding)
