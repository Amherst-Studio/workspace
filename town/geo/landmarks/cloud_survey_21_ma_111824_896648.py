"""Stepped contemporary house near Chmura Road.

MEASURED: four distinct laser roof sections, survey outline and terrain.
FOUND: the 2025 MassGIS aerial shows a tan roof, west pavement, a light
       railing or screen to the south, and a panel grid inside the rear court.
       https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: garage and pedestrian approach at the south, deck and tilted
          solar array at the north. The panel grid's construction is unclear.
MADE UP: façade colours and materials, exact openings and entrance fittings.
"""
import math
import os
import sys

import shapely
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import bar, beam, done, door, lamp, wall

NAME = "cloud_survey_21_ma_111824_896648"
IDS = ["ma-111824_896648"]
ANGLE = math.atan2(.362, .932)
C, S = math.cos(ANGLE), math.sin(ANGLE)
COLOURS = dict(wall="#a49b86", trim="#d0cabc", sash="#d4cfc2", door="#655747")
ROOF = "#b7a58c"


def frame(x, y):
    return C * x - S * y, S * x + C * y


def world(u, v):
    return C * u + S * v, -S * u + C * v


def gable(ridge, height, south, north, along=0):
    return lambda u, v: height + along * u + min(south * (v - ridge), -north * (v - ridge))


WING = gable(-2.65, 5.23, .40, .39, .028)
LINK = gable(-.75, 4.75, .29, .35)
CENTRE = gable(-.25, 6.14, .423, .42, -.018)
MAIN = gable(-2.4, 6.75, .73, .415, -.017)
BANDS = ((-18, -7.3, -2.65, WING), (-7.3, -3.38, -.75, LINK),
         (-3.38, 4.5, -.25, CENTRE), (4.5, 15, -2.4, MAIN))


def roof_at(u):
    return next((r for a, b, _, r in BANDS if a <= u <= b), MAIN)


def roof_polygon(m, area, z):
    shapes = getattr(area, "geoms", (area,))
    for shape in shapes:
        if shape.geom_type != "Polygon" or shape.area < .0001:
            continue
        for tri in shapely.constrained_delaunay_triangles(shape).geoms:
            ring = list(orient(tri).exterior.coords)[:-1]
            m.poly([(*world(u, v), z(u, v)) for u, v in ring], "roof_asphalt", ROOF)


def edge_profile(a, b, roof, ridge):
    profile = [(0., roof(*a)), (math.dist(a, b), roof(*b))]
    if (a[1] - ridge) * (b[1] - ridge) < 0:
        f = (ridge - a[1]) / (b[1] - a[1])
        profile.append((math.dist(a, b) * f, roof(a[0] + f * (b[0] - a[0]), ridge)))
    return sorted(profile)


def garage(frame, x, lod):
    bar(frame, x - 2.20, x + 2.20, -.12, 2.40,
        -.15, -.10 if not lod else .012, "#817764", "wood", "")
    if not lod:
        for a in (x - 2.19, x + 2.19):
            bar(frame, a - .065, a + .065, -.12, 2.45, -.10, .035, COLOURS["trim"])
        bar(frame, x - 2.27, x + 2.27, 2.40, 2.51, -.10, .04, COLOURS["trim"])
        for z in (.30, .72, 1.14, 1.56, 1.98):
            bar(frame, x - 2.12, x + 2.12, z, z + .02, -.10, -.08, "#665b4e", "wood")


def shell_wall(m, a, b, roof, ridge, lod):
    length = math.dist(a, b)
    if length < .005:
        return
    midpoint = tuple((x + y) / 2 for x, y in zip(a, b))
    is_front = midpoint[1] < -5.5
    is_rear = midpoint[1] > 2.6
    x = length / 2
    threshold = .28 if midpoint[0] > 0 else .14
    entry = is_front and roof is CENTRE and length > 2.4
    service = is_rear and roof is MAIN and length > 3.6
    vehicle = is_front and roof is WING and length > 5.1
    holes, wins = [], []
    if vehicle:
        holes.append((x - 2.20, x + 2.20, -.12, 2.40))
    if entry or service:
        holes.append((x - .46, x + .46, threshold, threshold + 2.10))
    if length > 2.2 and not vehicle:
        positions = (length * .23, length * .77) if length > 6 else (x,)
        if not (entry or service) or len(positions) > 1:
            width = .68 if length < 4 else .95
            wins = [(p - width, p + width, 1.12, 2.44) for p in positions]
    F = wall(m, world(*a), world(*b), -1.05, edge_profile(a, b, roof, ridge),
             COLOURS, lod, wins=wins, holes=holes, slot="clapboard", k=round(x))
    if vehicle:
        garage(F, x, lod)
    if entry or service:
        door(F, x, threshold, COLOURS, lod)
        if not lod:
            lamp(F, x + .76, threshold + 2.24)
            bar(F, x - .66, x + .66, threshold - .48, threshold - .04,
                .01, .55, "#938c7a", "concrete", "")
    if not lod and entry:
        # Leave a gap in the screen at the front walk.
        for start, end in ((.28, x - .91), (x + .91, length - .28)):
            bar(F, start, end, .88, .96, .62, .71, COLOURS["trim"], "wood", "")
            for post in (start + .05, end - .05):
                bar(F, post - .045, post + .045, .03, .88,
                    .62, .71, COLOURS["trim"], "wood", "")
    if not lod and (is_front or is_rear):
        profile = edge_profile(a, b, roof, ridge)
        for (s0, h0), (s1, h1) in zip(profile, profile[1:]):
            beam(F, (s0, -.045, h0 - .12), (s1, -.045, h1 - .12),
                 .11, .11, COLOURS["trim"], "metal")
    done(m, F)


def polygon_parts(area):
    return [g for g in getattr(area, "geoms", (area,)) if g.geom_type == "Polygon"]


def roof_steps(m, body, boundary, left, right):
    from shapely.geometry import LineString
    cut = body.intersection(LineString([(boundary, -12), (boundary, 12)]))
    for segment in getattr(cut, "geoms", (cut,)):
        if segment.geom_type != "LineString" or segment.length < .01:
            continue
        depths = [p[1] for p in segment.coords]
        v0, v1 = min(depths), max(depths)
        cuts = sorted({v0, v1, *(r for r in (-2.65, -.75, -.25, -2.4) if v0 < r < v1)})
        for low, high in zip(cuts, cuts[1:]):
            if (left(boundary, low) - right(boundary, low)) * (left(boundary, high) - right(boundary, high)) < 0:
                delta = left(boundary, low) - right(boundary, low)
                change = (left(boundary, high) - right(boundary, high)) - delta
                mid = low - delta / change * (high - low)
                ranges = ((low, mid), (mid, high))
            else:
                ranges = ((low, high),)
            for start, end in ranges:
                p, q = world(boundary, start), world(boundary, end)
                faces = [(*p, left(boundary, start)), (*q, left(boundary, end)),
                         (*q, right(boundary, end)), (*p, right(boundary, start))]
                faces.reverse()
                unique = []
                for vertex in faces:
                    if all(math.dist(vertex, other) > 1e-5 for other in unique):
                        unique.append(vertex)
                if len(unique) >= 3:
                    m.poly(unique, "clapboard", COLOURS["wall"])


def rear_court(m, lod):
    # The aerial distinguishes an open rectangular enclosure from the roof.
    corners = [(.0, 6.3), (4.42, 6.3), (4.42, 10.02), (.0, 10.02)]
    m.poly([(*world(*p), .06) for p in corners], "concrete", "#a09b85")
    if lod:
        return
    posts = set()
    for a, b in zip(corners[1:], corners[2:] + corners[:1]):
        if a == corners[0] or b == corners[1]:
            continue
        beam(m, (*world(*a), .95), (*world(*b), .95), .08, .08, COLOURS["trim"])
        for f in (0., .5, 1.):
            p = tuple(x + (y - x) * f for x, y in zip(a, b))
            posts.add(p)
    for p in sorted(posts):
        x, y = world(*p)
        beam(m, (x, y, .08), (x, y, .96), .085, .085, COLOURS["trim"])
    for i in range(4):
        for j in range(3):
            u, v = .55 + i * .70, 6.86 + j * .61
            m.poly([(*world(x, y), 1.73 + .34 * (y - 6.86))
                    for x, y in ((u, v), (u+.65, v), (u+.65, v+.56), (u, v+.56))],
                   "glass", "#354d5a")
    for u in (.64, 3.13):
        for v in (7., 8.48):
            x, y = world(u, v)
            beam(m, (x, y, .06), (x, y, 1.725 + .34 * (v - 6.86)), .065, .065, "#626656", "metal")


def build(b, lod, m, pieces):
    footprint = Polygon([frame(*p) for p in b["ring"]])
    body = footprint.intersection(box(-18, -10, 16, 6.37))
    for low, high, ridge, roof in BANDS:
        part = body.intersection(box(low, -10, high, 10))
        roof_polygon(m, part.intersection(box(low, -10, high, ridge)), roof)
        roof_polygon(m, part.intersection(box(low, ridge, high, 10)), roof)
    for a, b in zip(BANDS, BANDS[1:]):
        roof_steps(m, body, a[1], a[3], b[3])
    for polygon in polygon_parts(body):
        outline = list(orient(polygon).exterior.coords)
        for a, b in zip(outline, outline[1:]):
            ts = [0., 1.]
            if abs(b[0] - a[0]) > .00001:
                ts += [f for _, high, _, _ in BANDS
                       if 0 < (f := (high - a[0]) / (b[0] - a[0])) < 1]
            ts.sort()
            for t0, t1 in zip(ts, ts[1:]):
                ends = [tuple(x + (y - x) * t for x, y in zip(a, b)) for t in (t0, t1)]
                u = (ends[0][0] + ends[1][0]) / 2
                roof = roof_at(u)
                ridge = next(r for _, _, r, func in BANDS if func is roof)
                shell_wall(m, *ends, roof, ridge, lod)
    rear_court(m, lod)
