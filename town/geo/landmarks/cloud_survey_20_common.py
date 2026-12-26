"""Townehouse of Amherst, survey 20. Shared geometry for the three matching rows."""

import math

from shapely import box, constrained_delaunay_triangles, orient_polygons
from shapely.geometry import LineString, Polygon

from old_campus_common import Mesh, W, bx, face, q, uv, wall

BRICK = '#b57e60'
SIDING = '#dfdfd8'
TRIM = '#e2ded1'
SHUTTER = '#81494e'
ROOF = '#838775'
CONCRETE = '#aba497'


def facade(mesh, length, heights, count, street, recess, lod, bay_shift):
    """Brick ground floor, siding above, with framed openings and working depth."""
    base, belt = -.43, 2.64
    eave = min(heights)
    lower, upper = [], []
    shutters, steps = [], []
    for i in range(count):
        center = (i + .5) * length / count
        width = min(1.37, length / count * .34)
        if eave > 4.13:
            # The gallery shows a mix of paired sash and singles beside them.
            openings = [(center, width)]
            if street and length / count > 5.0:
                openings = [(center - .82, 1.34), (center + 1.08, .77)]
            for cx, opening_width in openings:
                top = min(eave - .16, 4.49)
                low = top - 1.20
                upper.append(W(cx, opening_width, low, top,
                               frame=TRIM, bars=(1, 2), depth=.12))
                shutters.append((cx, opening_width, low, top))
        if street:
            direction = -1 if i % 2 else 1
            shift = length / count * .23
            sill = .04
            lower.append(W(center + direction * shift, .92, sill, sill + 2.10,
                           door=True, frame=TRIM, leaf='#69554b', depth=.16))
            lower.append(W(center - direction * shift, width, .79, 2.02,
                           frame=TRIM, bars=(1, 2), depth=.16))
            steps.append(center + direction * shift)
        else:
            lower.append(W(center, width + .10, .82, 2.05, frame=TRIM, bars=(1, 2), depth=.16))
    brick = ('#b57e60', '#ac795c', '#b88262')[bay_shift % 3]
    wall(mesh, length, base, belt, brick, lower, lod)
    wall(mesh, length, belt, eave, SIDING, upper, lod, 'clapboard')
    if max(heights) - eave > .003:
        points = [(0, 0, eave), (length, 0, eave)]
        if heights[1] > eave + .003:
            points.append((length, 0, heights[1]))
        if heights[0] > eave + .003:
            points.append((0, 0, heights[0]))
        mesh.poly(points, 'clapboard', SIDING)
    if lod:
        return
    mesh.poly([(0, -.021, heights[0] - .14), (length, -.021, heights[1] - .14),
               (length, -.021, heights[1]), (0, -.021, heights[0])], 'wood', TRIM)
    if length > 4:
        x = length - .14
        bx(mesh, x - .041, x + .041, .02, .105, .22, heights[1] - .12, TRIM, 'metal')
    for center, width, low, high in shutters:
        for start in (center - width / 2 - .30, center + width / 2 + .05):
            bx(mesh, start, start + .245, .008, .043, low, high, SHUTTER, 'wood')
    for x in steps:
        for left in (x - .50, x + .455):
            q(mesh, left, left + .045, .04, 2.14, .039, TRIM, 'wood')
        q(mesh, x - .50, x + .50, 2.14, 2.19, .039, TRIM, 'wood')
        bx(mesh, x - .63, x + .63, 0, .55, -.18, .039, CONCRETE, 'concrete')
        bx(mesh, x - .58, x - .46, .03, .13, 1.61, 1.84, '#44413c', 'metal')
        q(mesh, x - .56, x - .48, 1.67, 1.80, .135, '#d1bd94', 'lit_glass')
    if recess and steps:
        a, b = .12, length - .12
        mesh.poly([(a, -1.05, 2.47), (b, -1.05, 2.47),
                   (b, 0, 2.83), (a, 0, 2.83)], 'roof_asphalt', ROOF)
        bx(mesh, a, b, .98, 1.05, 2.36, 2.47, TRIM, 'wood')
        bx(mesh, a, b, 0, .99, 2.34, 2.40, SIDING, 'wood')
        for x in (a + .15, (a + b) / 2, b - .15):
            bx(mesh, x - .055, x + .055, .83, .96, -.22, 2.38, TRIM, 'wood')


def row(record, lod, out, angle, breaks, profiles, end_sheds=None):
    """Clip the measured parallel gables to the surveyed wall line."""
    ring = orient_polygons(Polygon(uv(record['ring'], angle)))
    xmin, _, xmax, _ = ring.bounds
    edges = [xmin - .02, *breaks, xmax + .02]
    model = Mesh()
    def profile_z(index, x, y):
        if end_sheds and index in (0, len(profiles) - 1):
            outer, base, slope = end_sheds[index == len(profiles) - 1]
            return base + slope * abs(x - outer)
        ridge, height, pitch = profiles[index]
        return height - pitch * abs(y - ridge)

    for i, (left, right, (ridge, _, _)) in enumerate(zip(edges, edges[1:], profiles)):
        def roof(x, y):
            return profile_z(i, x, y)

        footprint = orient_polygons(ring.intersection(box(left, -30, right, 30)))
        if footprint.is_empty:
            continue
        for lo, hi in ((-30, ridge), (ridge, 30)):
            plane = footprint.intersection(box(left, lo, right, hi))
            for triangle in orient_polygons(constrained_delaunay_triangles(plane)).geoms:
                model.poly([(x, y, roof(x, y)) for x, y in list(triangle.exterior.coords)[:-1]],
                           'roof_asphalt', ROOF)
        boundary = list(footprint.exterior.coords)
        for p1, p2 in zip(boundary, boundary[1:]):
            x1, y1 = p1
            x2, y2 = p2
            if math.dist(p1, p2) < .025:
                continue
            if (y1 - ridge) * (y2 - ridge) < 0:
                x = x1 + (x2 - x1) * (ridge - y1) / (y2 - y1)
                parts = [(p1, (x, ridge)), ((x, ridge), p2)]
            else:
                parts = [(p1, p2)]
            along_row = abs(x2 - x1) > 3 and abs(y2 - y1) < .25
            if along_row:
                front = x2 > x1
                count = max(1, round(math.dist(p1, p2) / (5.8 if front else 3.4)))
                face(model, p1, p2, lambda f, length: facade(
                    f, length, (roof(x1, y1), roof(x2, y2)), count, front, ridge > 1, lod, i))
                continue
            at_join = abs(x1 - x2) < 1e-7 and (abs(x1 - left) < 1e-7 or abs(x1 - right) < 1e-7)
            if at_join:
                step = -1 if abs(x1 - left) < 1e-7 else 1
                neighbour = i + step
                if 0 <= neighbour < len(profiles):
                    other_ridge = profiles[neighbour][0]
                    test_x = x1 + step * .002
                    shared = ring.intersection(LineString([(test_x, -30), (test_x, 30)]))
                    if not shared.is_empty and shared.length > .01:
                        _, bottom, _, top = shared.bounds
                        points = [y1, y2]
                        points.extend(v for v in (bottom, top, ridge, other_ridge)
                                      if min(y1, y2) < v < max(y1, y2))
                        points.sort(reverse=y2 < y1)
                        def lower(v):
                            return profile_z(neighbour, x1, v)
                        parts = []
                        for a, b in zip(points, points[1:]):
                            if not bottom <= (a + b) / 2 <= top:
                                parts.append(((x1, a), (x1, b)))
                                continue
                            delta_a, delta_b = roof(x1, a) - lower(a), roof(x1, b) - lower(b)
                            if max(delta_a, delta_b) < .004:
                                continue
                            if delta_a * delta_b < 0:
                                cross = a + (b - a) * delta_a / (delta_a - delta_b)
                                a, b = (cross, b) if delta_a < 0 else (a, cross)
                            panel = [(x1, a, lower(a)), (x1, b, lower(b))]
                            if roof(x1, b) - lower(b) > .002:
                                panel.append((x1, b, roof(x1, b)))
                            if roof(x1, a) - lower(a) > .002:
                                panel.append((x1, a, roof(x1, a)))
                            if len(panel) >= 3:
                                model.poly(panel, 'clapboard', SIDING)
            # Gable ends and narrow exterior returns.
            for a, b in parts:
                model.poly([(a[0], a[1], -.43), (b[0], b[1], -.43),
                            (b[0], b[1], 2.64), (a[0], a[1], 2.64)], 'brick', BRICK)
                model.poly([(a[0], a[1], 2.64), (b[0], b[1], 2.64),
                            (b[0], b[1], roof(*b)), (a[0], a[1], roof(*a))],
                           'clapboard', SIDING)
    out.add(model, yaw=math.radians(angle))
