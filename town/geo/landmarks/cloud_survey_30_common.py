"""Measured Upper Orchard roof wings and shared joinery for survey-30 only."""
import math

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split

from old_campus_common import W, bx, face, wall

TRIM = "#d2cdc1"
FRAME = "#d0cec6"
GLASS = "#4d5e61"
ROOF = "#a5a49b"


def height(plane, point):
    a, b, c = plane
    return a * point[0] + b * point[1] + c


def fold(first, second):
    a, b, c = (x - y for x, y in zip(first, second))
    x, y = -a*c/(a*a+b*b), -b*c/(a*a+b*b)
    return LineString([(x-150*b, y+150*a), (x+150*b, y-150*a)])


def cut(line):
    (x, y), (u, v) = line
    return LineString([(x-10*(u-x), y-10*(v-y)), (u+10*(u-x), v+10*(v-y))])


def lower_envelope(wing, planes):
    """Clip each measured plane along the physical hips and ridge."""
    for plane in planes:
        polygons = [wing]
        for other in planes:
            if plane == other:
                continue
            polygons = [
                p for region in polygons for p in split(region, fold(plane, other)).geoms
                if height(plane, p.representative_point().coords[0])
                <= height(other, p.representative_point().coords[0])
            ]
        for polygon in polygons:
            if polygon.area > .001:
                border = []
                for x, y in orient(polygon).exterior.coords:
                    q = (round(x, 5), round(y, 5))
                    if not border or q != border[-1]:
                        border.append(q)
                yield border, plane


def build_condos(b, lod, m, joins, wings, entry_edges, chimneys, siding, cross_roofs=()):
    ring = b["ring"]
    outline = Polygon(ring)
    zones = [outline]
    panels = []
    for bounds, planes in cross_roofs:
        domain = box(*bounds)
        for zone in zones:
            upper = zone.intersection(domain)
            shapes = upper.geoms if hasattr(upper, "geoms") else [upper]
            for shape in shapes:
                if shape.geom_type == "Polygon" and shape.area > .001:
                    panels.extend(lower_envelope(shape, planes))
        remainder = [zone.difference(domain) for zone in zones]
        zones = [p for z in remainder for p in (z.geoms if hasattr(z, "geoms") else [z])
                 if p.geom_type == "Polygon" and p.area > .001]
    for line in joins:
        zones = [zone for p in zones for zone in split(p, cut(line)).geoms]
    for zone in zones:
        _, planes = min(wings, key=lambda wing: zone.distance(Point(wing[0])))
        panels.extend(lower_envelope(zone, planes))

    boundaries = [LineString(border) for border, _ in panels]
    edges = [LineString((a, c)) for a, c in zip(ring, ring[1:] + ring[:1])]
    for border, plane in panels:
        m.poly([(*p, height(plane, p)) for p in border[:-1]], "roof_asphalt", ROOF)
        for a, c in zip(border, border[1:]):
            mid = Point((a[0]+c[0])/2, (a[1]+c[1])/2)
            if math.dist(a, c) < .02:
                continue
            za, zc = height(plane, a), height(plane, c)
            if outline.boundary.distance(mid) > .003:
                segment = LineString([a, c])
                stops = {0.0, segment.length}
                for points, _ in panels:
                    stops.update(segment.project(Point(p)) for p in points
                                 if segment.distance(Point(p)) < .001)
                stops = sorted(stops)
                for u, v in zip(stops, stops[1:]):
                    if v-u < .003:
                        continue
                    point = segment.interpolate((u+v)/2)
                    neighbor = next((p for line, (_, p) in zip(boundaries, panels)
                                     if p != plane and line.distance(point) < .002), None)
                    if neighbor is None:
                        continue
                    start, end = [segment.interpolate(t).coords[0] for t in (u, v)]
                    lo_a, lo_c = height(neighbor, start), height(neighbor, end)
                    hi_a, hi_c = height(plane, start), height(plane, end)
                    da, dc = hi_a-lo_a, hi_c-lo_c
                    if max(da, dc) < .013:
                        continue
                    if min(da, dc) < 0:
                        fraction = da/(da-dc)
                        meet = tuple(x + fraction*(y-x) for x, y in zip(start, end))
                        joint = height(plane, meet)
                        if da <= 0:
                            start, lo_a, hi_a, da = meet, joint, joint, 0
                        else:
                            end, lo_c, hi_c, dc = meet, joint, joint, 0
                    vertices = [(*start, lo_a), (*end, lo_c)]
                    if dc > .001:
                        vertices.append((*end, hi_c))
                    if da > .001:
                        vertices.append((*start, hi_a))
                    if len(vertices) >= 3:
                        m.poly(vertices, "clapboard", siding)
                continue
            index = min(range(len(edges)), key=lambda i: edges[i].distance(mid))
            def draw(f, span):
                ceiling = min(za, zc) - .11
                openings = []
                if index in entry_edges and span > 3 and ceiling > 2.24:
                    openings.append(W(span*.29, 1.08, .04, 2.14, door=True,
                                      frame=FRAME, leaf="#535852", glass=GLASS, depth=.18))
                    if span > 4.4:
                        openings.append(W(span*.72, 1.53, .99, 2.22, frame=FRAME,
                                          glass=GLASS, bars=(1, 0), depth=.14))
                elif span > 2.5 and ceiling > 2.28:
                    count = max(1, round(span / 4.1))
                    openings.extend(W(span*(i+.5)/count, 1.45, .92, 2.18, frame=FRAME,
                                      glass=GLASS, bars=(1, 0), depth=.14) for i in range(count))
                if span > 3.5 and ceiling > 4.25:
                    openings.append(W(span*.5, 1.27, 3.04, 4.12,
                                      frame=FRAME, glass=GLASS, bars=(1, 0), depth=.14))
                wall(f, span, -.65, ceiling, siding, openings, lod, "clapboard")
                f.poly([(0, 0, ceiling), (span, 0, ceiling), (span, 0, zc), (0, 0, za)],
                       "clapboard", siding)
                if not lod and index in entry_edges and openings:
                    bx(f, span*.29-.68, span*.29+.68, -.16, .34, -.095, .022,
                       "#a6a49a", "concrete", "")
                    bx(f, span*.29+.77, span*.29+.91, .02, .14, 1.71, 2.04,
                       "#434744", "metal", "")
            face(m, a, c, draw)

    for x, y, base, top in chimneys:
        m.box(x-.32, x+.32, y-.29, y+.29, base, top, "brick", "#857963", "d")
        if not lod:
            m.box(x-.36, x+.36, y-.33, y+.33, top, top+.09, "concrete", TRIM, "d")
