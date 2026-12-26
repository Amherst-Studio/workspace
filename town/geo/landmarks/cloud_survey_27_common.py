"""Planar roof assembly for the batch's two multiwing hip-roof residences.

The caller supplies measured wing domains and planes. Each hip is the
lower envelope of its slopes. Where wings join, the higher roof wins.
"""
import math

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

from old_campus_common import bx, face, offset, q, uv, wall


def height(plane, x, y):
    a, b, c = plane
    return a * x + b * y + c


def difference(first, second):
    return tuple(a - b for a, b in zip(first, second))


def positive(geometry, plane):
    """Clip geometry to the half plane where the supplied height is nonnegative."""
    a, b, c = plane
    norm = math.hypot(a, b)
    if norm < 1e-9:
        return geometry if c >= 0 else Polygon()
    nx, ny = a / norm, b / norm
    x, y = -nx * c / norm, -ny * c / norm
    span = 2000
    boundary = Polygon([
        (x + span * ny, y - span * nx), (x - span * ny, y + span * nx),
        (x - span * ny + span * nx, y + span * nx + span * ny),
        (x + span * ny + span * nx, y - span * nx + span * ny),
    ])
    return geometry.intersection(boundary)


def polygons(geometry):
    if isinstance(geometry, Polygon):
        if geometry.area > .0001:
            yield orient(geometry, 1)
    elif hasattr(geometry, 'geoms'):
        for piece in geometry.geoms:
            yield from polygons(piece)


def roof_faces(outline, wings, low, flat_color, pitched_color):
    candidates = [(outline, (0, 0, low), 'roof_membrane', flat_color)]
    for bounds, coefficients in wings:
        a, b, c, d, e, f, g, h = coefficients
        planes = [(a, 0, b), (c, 0, d), (0, e, f), (0, g, h)]
        domain = outline.intersection(box(*bounds))
        for plane in planes:
            area = domain
            for other in planes:
                if other != plane:
                    area = positive(area, difference(other, plane))
            if area.area > .0001:
                candidates.append((area, plane, 'roof_asphalt', pitched_color))
    for area, plane, slot, color in candidates:
        visible = area
        for other_area, other, _, _ in candidates:
            if other == plane or not visible.intersects(other_area):
                continue
            above = positive(other_area, difference(other, plane))
            visible = visible.difference(above)
        for part in polygons(visible):
            yield part, plane, slot, color


def segments(ring, corners):
    for a, b in zip(ring, ring[1:]):
        line = LineString([a, b])
        cuts = {0.0, line.length}
        cuts.update(line.project(p) for p in corners if line.distance(p) < 1e-5)
        vertices = [line.interpolate(t).coords[0] for t in sorted(cuts)]
        for x, y in zip(vertices, vertices[1:]):
            if math.dist(x, y) > .007:
                yield x, y


def elevation(mesh, a, b, plane, settings, lod):
    z0, z1 = height(plane, *a), height(plane, *b)
    base = settings['grade'](a, b)
    eave = min(z0, z1) - .15
    finish, trim = settings['wall'], settings['trim']

    def draw(model, length):
        fx, fy = ((x + y) / 2 for x, y in zip(a, b))
        openings = settings['openings'](length, fx, fy, eave, base)
        model.poly([(0, 0, eave), (length, 0, eave),
                    (length, 0, z1), (0, 0, z0)], settings.get('gable_slot', 'metal_panel'), settings.get('gable_finish', trim))
        start = max(-.25, base)
        garage = next((item for item in openings if item.get('garage')), None)
        if garage:
            x, y = garage['x0'], garage['x1']
            lo, hi = garage['z0'], garage['z1']
            for u, v, bottom, top in [(0, x, start, eave), (y, length, start, eave),
                                      (x, y, start, lo), (x, y, hi, eave)]:
                q(model, u, v, bottom, top, 0, finish, 'wood')
            q(model, x, y, lo, hi, -.16, garage['leaf'], 'wood')
            for edge in (x, y):
                bx(model, edge - .045, edge + .045, -.17, .05,
                   lo, hi, trim, 'wood')
            bx(model, x - .045, y + .045, -.17, .05, hi, hi + .1, trim, 'wood')
            if not lod:
                for i in range(1, 5):
                    z = lo + i * (hi - lo) / 5
                    q(model, x + .06, y - .06, z, z + .016, -.155, trim, 'wood')
        else:
            wall(model, length, start, eave, finish, openings, lod, 'wood')
        q(model, 0, length, base - .17, max(-.25, base), 0, '#9c9487', 'concrete')
        if not lod and length > 3.0:
            bx(model, .18, .25, .014, .087, max(.05, base + .25), eave,
               trim, 'metal')
        if not lod:
            for item in openings:
                if not item.get('door'):
                    x, y, lo, hi = (item[k] for k in ('x0', 'x1', 'z0', 'z1'))
                    bx(model, x - .08, x, 0, .042, lo, hi, trim, 'wood')
                    bx(model, y, y + .08, 0, .042, lo, hi, trim, 'wood')
                    bx(model, x - .08, y + .08, 0, .042, hi, hi + .085, trim, 'wood')
                if not item.get('door') or item['x1'] - item['x0'] > 1.4:
                    continue
                x, y = item['x0'], item['x1']
                bottom = item['z0']
                if bottom >= -.28:
                    bx(model, x - .13, y + .13, 0, .31, bottom - .17, bottom,
                       '#a49d8a', 'concrete')
                bx(model, y + .12, y + .25, 0, .08, bottom + 1.67,
                   bottom + 1.92, '#574f43', 'metal')
                if eave > item['z1'] + .55:
                    z = item['z1'] + .29
                    bx(model, x - .15, y + .15, 0, .47, z, z + .12, trim, 'wood')
    face(mesh, a, b, draw)


def eave_strip(mesh, a, b, plane, plan, trim, slot, color):
    middle = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    start, _, outside = min(plan, key=lambda edge: edge[0].distance(middle))
    ax = outside.interpolate(start.project(Point(a)) / start.length, normalized=True).coords[0]
    bx_ = outside.interpolate(start.project(Point(b)) / start.length, normalized=True).coords[0]
    za, zb, zam, zbm = (height(plane, *p) for p in (a, b, ax, bx_))
    mesh.poly([(*a, za), (*ax, zam), (*bx_, zbm), (*b, zb)], slot, color)
    mesh.poly([(*ax, zam - .13), (*bx_, zbm - .13), (*bx_, zbm), (*ax, zam)],
              'wood', trim)
    mesh.poly([(*b, zb - .13), (*bx_, zbm - .13), (*ax, zam - .13), (*a, za - .13)],
              'wood', trim)


def house(record, lod, mesh, settings):
    ring = uv(record['ring'], settings['angle'])
    outline = Polygon(ring).buffer(0)
    overhang = .32
    outer_ring = offset(ring, overhang)
    plan = [
        (LineString([a, b]), b, LineString([x, y]))
        for (a, b), (x, y) in zip(zip(ring, ring[1:] + ring[:1]),
                                  zip(outer_ring, outer_ring[1:] + outer_ring[:1]))
    ]
    faces = list(roof_faces(outline, settings['wings'], settings['low'],
                            settings['flat'], settings['roof']))
    corners = [Point(p) for area, _, _, _ in faces for p in area.exterior.coords]
    for area, plane, slot, color in faces:
        for tri in constrained_delaunay_triangles(area).geoms:
            if tri.area > .000005:
                mesh.poly([(*p, height(plane, *p))
                           for p in list(orient(tri, 1).exterior.coords)[:-1]], slot, color)
        for ring in (area.exterior, *area.interiors):
            for a, b in segments(list(ring.coords), corners):
                length = math.dist(a, b)
                mx, my = ((x + y) / 2 for x, y in zip(a, b))
                nx, ny = (b[1] - a[1]) / length, (a[0] - b[0]) / length
                outer = Point(mx + nx * .012, my + ny * .012)
                inner = Point(mx - nx * .012, my - ny * .012)
                if not area.covers(inner):
                    continue
                if outline.boundary.distance(Point(mx, my)) < 1e-5:
                    elevation(mesh, a, b, plane, settings, lod)
                    eave_strip(mesh, a, b, plane, plan, settings['trim'], slot, color)
                    continue
                other = next((p for g, p, _, _ in faces if g.covers(outer)), None)
                if other is None or height(difference(plane, other), mx, my) < .025:
                    continue
                za, zb = height(plane, *a), height(plane, *b)
                ya, yb = min(za, height(other, *a)), min(zb, height(other, *b))
                top = [(*a, ya), (*b, yb)]
                if zb - yb > .0002:
                    top.append((*b, zb))
                if za - ya > .0002:
                    top.append((*a, za))
                mesh.poly(top, 'wood', settings['wall'])
