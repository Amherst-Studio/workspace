"""Builder for the two staggered gable blocks at Presidential Apartments."""
import math

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

from old_campus_common import W, bx, face, uv, wall

BRICK = '#d2c6bb'
TRIM = '#e2dfd3'
ROOF = '#696f72'
GLASS = '#59666e'


def apartment(mesh, record, lod, angle, split, wings, solar):
    plan = Polygon(uv(record['ring'], angle))
    parts = []
    for (left, right), (ridge, peak, slope, drift) in zip(
            ((-40, split), (split, 40)), wings):
        def height(u, v, ridge=ridge, peak=peak, slope=slope, drift=drift):
            return peak - slope * abs(v - ridge) + drift * u

        for south, north in ((-20, ridge), (ridge, 20)):
            part = plan.intersection(box(left, south, right, north))
            ring = list(orient(part, sign=1).exterior.coords)[:-1]
            parts.append((part, ring, height))
            mesh.poly([(u, v, height(u, v)) for u, v in ring], 'roof_asphalt', ROOF)
        if solar:
            panels(mesh, plan, left, right, ridge, height, lod)

    for part, ring, height in parts:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            mid = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if plan.boundary.distance(mid) < .005:
                facade(mesh, a, b, height, lod, b[0] < a[0] - 6)
                continue
            if abs(mid.x - split) > .005:
                continue
            for adjacent, _, lower in parts:
                if adjacent is part:
                    continue
                shared = adjacent.boundary.intersection(part.boundary)
                if shared.geom_type != 'LineString' or shared.length < .005:
                    continue
                c, d = sorted((shared.coords[0], shared.coords[-1]), key=lambda q: math.dist(a, q))
                if Point(c).distance(mid) > math.dist(a, b) + .01:
                    continue
                dc = height(*c) - lower(*c)
                dd = height(*d) - lower(*d)
                if max(dc, dd) < .008:
                    continue
                if min(dc, dd) < 0:
                    q = dc / (dc - dd)
                    cross = tuple(x + q * (y - x) for x, y in zip(c, d))
                    if dc < 0:
                        c = cross
                    else:
                        d = cross
                step = [(*c, lower(*c)), (*d, lower(*d))]
                if height(*d) - lower(*d) > .003:
                    step.append((*d, height(*d)))
                if height(*c) - lower(*c) > .003:
                    step.append((*c, height(*c)))
                if len(step) > 2:
                    mesh.poly(step, 'brick', BRICK)


def panels(mesh, plan, left, right, ridge, height, lod):
    min_x, _, max_x, _ = plan.bounds
    lo, hi = max(left, min_x) + 1, min(right, max_x) - 1
    count = 1 if lod else max(1, round((hi - lo) / 1.05))
    for i in range(count):
        a = lo + (hi - lo) * i / count + .035
        b = lo + (hi - lo) * (i + 1) / count - .035
        if b - a < .15:
            continue
        for v in (ridge + 3.35, ridge + 4.65):
            shape = [(a, v), (b, v), (b, v + 1.21), (a, v + 1.21)]
            if all(plan.covers(Point(p)) for p in shape):
                mesh.poly([(x, y, height(x, y) + .055) for x, y in shape],
                          'metal_panel', '#434f62' if i % 3 else '#475365')


def facade(mesh, a, b, height, lod, front):
    def finish(frame, length):
        za, zb = height(*a), height(*b)
        floor = -.16 if front else -.27
        lower = min(za, zb) - .07
        cuts = []
        if length > 7.5 and abs(b[0] - a[0]) > length * .75:
            count = max(2, round(length / 3.15))
            for i in range(count):
                x = length * (i + .5) / count
                if front and i in (1, count - 2):
                    cuts.append(W(x, 1.04, floor, floor + 2.1, door=True,
                                  head=None, sill=False, frame=TRIM, leaf='#6e7067'))
                else:
                    cuts.append(W(x, 1.35, .63, 2.02, bars=(0, 1), depth=.13,
                                  frame=TRIM, glass=GLASS, head=None, sill=False))
                for z in (3.17, 5.76):
                    if z + 1.24 < lower:
                        cuts.append(W(x, 1.27, z, z + 1.24, bars=(0, 1), depth=.13,
                                      frame=TRIM, glass=GLASS, head=None, sill=False))
        wall(frame, length, -.98, lower, BRICK, cuts, lod, 'brick')
        frame.poly([(0, 0, lower), (length, 0, lower),
                    (length, 0, zb), (0, 0, za)], 'brick', BRICK)
        if lod:
            return
        frame.poly([(0, -.055, za - .16), (length, -.055, zb - .16),
                    (length, -.055, zb), (0, -.055, za)], 'metal', TRIM)
        for opening in cuts:
            if not opening.get('door'):
                continue
            x = (opening['x0'] + opening['x1']) / 2
            bx(frame, x - .77, x + .77, 0, .54, -.36, floor + .02, '#aaa79d', 'concrete', 'b')
            bx(frame, x - .12, x + .12, 0, .16, floor + 2.26, floor + 2.48,
               '#656962', 'metal', 'b')
            if front:
                entry_hood(frame, x, floor)
    face(mesh, a, b, finish)

def entry_hood(frame, x, floor):
    left, right = x - .92, x + .92
    eave, peak = floor + 2.25, floor + 2.80
    for a, b, za, zb in ((left, x, eave, peak), (x, right, peak, eave)):
        frame.poly([(a, -.79, za), (b, -.79, zb),
                    (b, 0, zb), (a, 0, za)], 'roof_asphalt', ROOF)
        frame.poly([(a, -.80, eave - .10), (b, -.80, eave - .10),
                    (b, -.80, zb), (a, -.80, za)], 'paint', TRIM)
    bx(frame, left, right, 0, .80, eave - .11, eave - .07, TRIM, 'wood', 'fub')
    for a in (left + .12, right - .12):
        bx(frame, a - .05, a + .05, .64, .75, floor, eave - .065, TRIM, 'wood', 'b')
