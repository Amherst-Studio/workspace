"""Joint geometry for stepped apartment roofs and trim for the Salem Place pair."""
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


def risers(mesh, p, end, plane, facets, siding, joint_probe=.003):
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
        probe = Point(x + mid*dx + joint_probe*dy/length,
                      y + mid*dy - joint_probe*dx/length)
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


def perimeter_walls(m, outline, facets, facade, lod):
    """Draw each exterior interval once, even where several gables meet it."""
    ring = list(outline.exterior.coords)
    for (x, y), (u, v) in zip(ring, ring[1:]):
        dx, dy = u-x, v-y
        length = math.hypot(dx, dy)
        if length < .004:
            continue
        stops = {0., 1.}
        for region, _ in facets:
            for px, py in region.exterior.coords:
                t = ((px-x)*dx+(py-y)*dy)/length**2
                if 0 < t < 1 and abs((px-x)*dy-(py-y)*dx) < .00002*length:
                    stops.add(t)
        stops = sorted(stops)
        for start, stop in zip(stops, stops[1:]):
            if (stop-start)*length < .004:
                continue
            p = (x+start*dx, y+start*dy)
            q = (x+stop*dx, y+stop*dy)
            mid = Point((p[0]+q[0])/2-.00001*dy/length,
                        (p[1]+q[1])/2+.00001*dx/length)
            candidates = [plane for region, plane in facets if region.distance(mid) < .00002]
            if candidates:
                a,b,c = max(candidates,key=lambda r:r[0]*mid.x+r[1]*mid.y+r[2])
                facade(m, p, q, a*p[0]+b*p[1]+c, a*q[0]+b*q[1]+c, lod)


def shell(m, outline, cells, facade, roof, siding, lod, exact_walls=False, joint_probe=.003):
    facets = list(roof_facets(outline, cells))
    for part, (a, b, c) in facets:
        points = list(part.exterior.coords[:-1])
        heights = [a * x + b * y + c for x, y in points]
        sample = part.representative_point()
        slot, color = roof(sample.x, sample.y, a, b, c) if callable(roof) else ('roof_asphalt', roof)
        for triangle in polygons(constrained_delaunay_triangles(part)):
            corners = list(triangle.exterior.coords[:-1])
            if triangle.area > .0001:
                m.poly([(x, y, a*x + b*y + c) for x, y in corners], slot, color)
        for i, p in enumerate(points):
            j = (i + 1) % len(points)
            end = points[j]
            dx, dy = end[0] - p[0], end[1] - p[1]
            length = math.hypot(dx, dy)
            if length < .004:
                continue
            probe = Point((p[0] + end[0]) / 2 + joint_probe * dy / length,
                          (p[1] + end[1]) / 2 - joint_probe * dx / length)
            if not outline.covers(probe):
                if not exact_walls:
                    facade(m, p, end, heights[i], heights[j], lod)
            else:
                risers(m, p, end, (a, b, c), facets, siding, joint_probe)
    if exact_walls:
        perimeter_walls(m, outline, facets, facade, lod)


def salem_facade(entries, patios):
    """Wall treatment for the two adjacent Salem Place townhouse blocks."""
    from old_campus_common import W, bx, face, wall

    siding = '#c3b9a6'
    trim = '#e2ddce'
    base = '#908276'

    def draw_face(m, p0, p1, h0, h1, lod):
        high = min(h0, h1)
        along = p1[0] - p0[0]
        across = p1[1] - p0[1]
        north = -along > 2 * abs(across)
        south = along > 2 * abs(across)

        def draw_wall(f, length):
            doors = []
            ops = []
            if high > 2.58 and (south or north):
                for u in entries if north else patios:
                    x = length * (u - p0[0]) / along
                    width = 1.01 if north else 1.66
                    if width/2+.15 < x < length-width/2-.15:
                        doors.append((x, width))
                        ops.append(W(x, width, .08, 2.23, door=True, frame=trim,
                                     leaf='#5d5144', depth=.25))
            if length > 1.55:
                count = max(1, round(length/2.55))
                for i in range(count):
                    x = (i + .5) * length/count
                    if high > 2.55 and all(abs(x-d) > w/2+.70 for d, w in doors):
                        ops.append(W(x, 1.00, .96, 2.25, frame=trim, bars=(1, 1), head=None))
                    if high > 4.90:
                        ops.append(W(x, 1.05, 3.40, 4.66, frame=trim, bars=(1, 1), head=None))
            wall(f, length, -.92, .025, base, lod=lod, slot='block')
            wall(f, length, .025, high, siding, ops, lod, 'clapboard')
            if not lod:
                for x, width in doors:
                    bx(f, x-width/2-.12, x+width/2+.12, 0, .41, -.18, .08,
                       base, 'concrete', '')
                    if north and x+width/2+.20 < length:
                        bx(f, x+width/2+.05, x+width/2+.13, 0, .08, 1.80,
                           2.01, '#575651', 'metal', '')
            if abs(h0-h1) > .003:
                panel(f, [(0, 0, high), (length, 0, high), (length, 0, h1),
                          (0, 0, h0)], 'clapboard', siding)
            f.poly([(0, -.02, h0-.14), (length, -.02, h1-.14),
                    (length, -.02, h1), (0, -.02, h0)], 'wood', trim)
        face(m, p0, p1, draw_wall)

    return draw_face, siding
