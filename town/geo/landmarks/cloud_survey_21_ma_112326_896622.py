"""Low L-shaped house near Chmura Road.

MEASURED: laser survey shows a low, folded roof over an L-shaped footprint.
FOUND: 2025 MassGIS imagery shows a gray roof, narrow west access and a
       separate lower platform in the northwest recess.
       https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: approach from the west, an open northwest platform and a roof vent.
MADE UP: wall material, exact openings, deck rails and door fittings.
"""
import math
import os
import sys

import shapely
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import bar, beam, done, door, lamp, wall

NAME = "cloud_survey_21_ma_112326_896622"
IDS = ["ma-112326_896622"]
ANGLE = math.atan2(.0505, .9987)
C, S = math.cos(ANGLE), math.sin(ANGLE)
COLOURS = dict(wall="#a6a18f", trim="#c6c4b7", sash="#cecdc2", door="#555d55")
FOLDS = ((-12, 4.70), (-3.65, 3.22), (-.10, 3.65), (6.0, 3.30), (14, 2.29))
ROOF = ("#7c827d", "#7e837a", "#a3aba3", "#a0a7a0")


def world(u, v):
    return C * u + S * v, -S * u + C * v


def roof_height(v):
    for (a, z0), (b, z1) in zip(FOLDS, FOLDS[1:]):
        if v <= b:
            return z0 + (z1 - z0) * (v - a) / (b - a)
    return FOLDS[-1][1]


def profile(a, b):
    length = math.dist(a, b)
    result = [(0, roof_height(a[1])), (length, roof_height(b[1]))]
    for v, z in FOLDS:
        if min(a[1], b[1]) < v < max(a[1], b[1]):
            result.append((length * (v - a[1]) / (b[1] - a[1]), z))
    return sorted(result)


def add_wall(m, a, b, lod):
    length = math.dist(a, b)
    if length < .014:
        return
    u, v = ((x + y) / 2 for x, y in zip(a, b))
    west = a[0] < -5.80 and b[0] < -5.80 and length > 8
    patio = v > 12.5 and length > 5
    south = v < -10.5 and length > 10
    x = length * (.35 if west else .55)
    ground = .20 if west else -.14 if patio else .15
    holes = [(x - .46, x + .46, ground, ground + 2.10)] if west or patio or south else []
    lights = []
    if west:
        centres = (length*.13, length*.57, length*.79, length*.90)
    elif south:
        centres = (length*.18, length*.37, length*.73, length*.87)
    elif length > 5:
        centres = (length*.24, length*.73)
    elif length > 2.4:
        centres = (length*.54,)
    else:
        centres = ()
    for s in centres:
        if any(a - .63 < s < b + .63 for a, b, _, _ in holes):
            continue
        w = .63 if length > 5 else .48
        lights.append((s - w, s + w, 1.03, 1.97))
    heights = profile(a, b)
    F = wall(m, world(*a), world(*b), -1.1, heights, COLOURS, lod,
             wins=lights, holes=holes, slot="clapboard", k=round(v))
    if holes:
        door(F, x, ground, COLOURS, lod, storm=west or south)
        if not lod:
            lamp(F, x + .73, ground + 2.21)
            if west:
                for side in (-1, 1):
                    post = x + side * .78
                    bar(F, post - .04, post + .04, ground - .23, ground + .46,
                        .34, .43, COLOURS["trim"], "wood", "")
            bar(F, x - .68, x + .68, ground - .3, ground - .035,
                0., .45, "#999587", "concrete", "")
    if not lod:
        for (a0, z0), (a1, z1) in zip(heights, heights[1:]):
            beam(F, (a0, -.046, z0 - .09), (a1, -.046, z1 - .09),
                 .12, .13, COLOURS["trim"], "metal")
        if south:
            bar(F, length - .28, length - .20, .03, roof_height(v) - .18,
                .01, .09, COLOURS["trim"], "metal")
        if u > 8 and length > 3:
            bar(F, .65, .90, .95, 1.26, 0, .11, "#857f74", "metal", "")
    done(m, F)


def northwest_platform(m, lod):
    corners = [(-11.44, 9.06), (-6.65, 9.06), (-6.65, 12.12), (-11.44, 12.12)]
    m.poly([(*world(*p), .73) for p in corners], "wood", "#a8a08c")
    for a, b in ((corners[0], corners[1]), (corners[2], corners[3]), (corners[3], corners[0])):
        x, y = world(*a)
        u, v = world(*b)
        m.poly([(x, y, -.45), (u, v, -.45), (u, v, .73), (x, y, .73)],
               "wood", "#878374")
        if not lod:
            beam(m, (x, y, 1.49), (u, v, 1.49), .07, .085, COLOURS["trim"], "wood")
            beam(m, (x, y, 1.08), (u, v, 1.08), .06, .06, COLOURS["trim"], "wood")
            for fraction in (.06, .50, .94):
                px, py = x + (u-x)*fraction, y + (v-y)*fraction
                beam(m, (px, py, .74), (px, py, 1.52), .085, .085, COLOURS["trim"], "wood")


def build(record, lod, m, pieces):
    ring = [(C*x-S*y, S*x+C*y) for x, y in record["ring"]]
    shape = orient(Polygon(ring).intersection(box(-6.67, -12, 15, 14)))
    for index, ((a, _), (b, _)) in enumerate(zip(FOLDS, FOLDS[1:])):
        area = shape.intersection(box(-8, a, 15, b))
        for tri in shapely.constrained_delaunay_triangles(area).geoms:
            if tri.area > .0001:
                outline = list(orient(tri).exterior.coords)[:-1]
                m.poly([(*world(u, v), roof_height(v)) for u, v in outline],
                       "roof_seam", ROOF[index])
    outline = list(shape.exterior.coords)
    for a, b in zip(outline, outline[1:]):
        add_wall(m, a, b, lod)
    northwest_platform(m, lod)
    if not lod:
        x, y = world(8.28, -5.0)
        z = roof_height(-5.0)
        m.box(x-.34, x+.34, y-.29, y+.29, z-.15, z+.32, "metal", "#777d75", "d")
