"""L-shaped gabled building near Chmura Road, Hadley.

MEASURED: ten surveyed corners and three contiguous laser roof planes.
FOUND: 2025 MassGIS imagery shows a light roof, a south apron with vehicles,
       and a separate light-roofed building to the northeast.
       https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: south access and an outbuilding form despite residential land use.
MADE UP: wall finish, window placement, fittings and access hardware.
"""
import math
import os
import sys

import shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import bar, beam, done, door, lamp, wall

NAME = "cloud_survey_21_ma_111423_896743"
IDS = ["ma-111423_896743"]
COLOURS = dict(wall="#aaa497", trim="#cfcdc1", sash="#c9c5b8", door="#53594f")
ROOF = "#cbd0c8"

WEST = (.5758, -.0205, 8.4374)
EAST = (-.5278, .0284, 8.4565)
EXTENSION = (-.4192, .0415, 7.7980)


def height(plane, point):
    return plane[0] * point[0] + plane[1] * point[1] + plane[2]


def meeting_x(a, b, y):
    return ((b[1] - a[1]) * y + b[2] - a[2]) / (a[0] - b[0])


def region(a, b):
    """Strip from plane junction a to plane junction b."""
    return Polygon([(a(-20), -20), (b(-20), -20), (b(20), 20), (a(20), 20)])


def ridge(y):
    return meeting_x(WEST, EAST, y)


def crease(y):
    return meeting_x(EAST, EXTENSION, y)


def roof_height(p):
    x, y = p
    plane = WEST if x < ridge(y) else EAST if x < crease(y) else EXTENSION
    return height(plane, p)


def wall_profile(a, b):
    corners = [(0, roof_height(a)), (math.dist(a, b), roof_height(b))]
    for boundary in (ridge, crease):
        da, db = a[0] - boundary(a[1]), b[0] - boundary(b[1])
        if da * db < 0:
            f = da / (da - db)
            p = tuple(x + f * (y - x) for x, y in zip(a, b))
            corners.append((math.dist(a, p), roof_height(p)))
    return sorted(corners)


def vehicle_opening(frame, lod):
    if lod:
        bar(frame, 5.15, 8.85, -.12, 3.22, -.10, .014, "#666961", "metal_panel", "")
        return
    bar(frame, 5.15, 8.85, -.12, 3.22, -.22, -.16, "#666961", "metal_panel", "")
    for x in (5.15, 8.85):
        bar(frame, x - .07, x + .07, -.12, 3.25, -.16, .04, COLOURS["trim"], "metal")
    bar(frame, 5.07, 8.93, 3.22, 3.35, -.16, .07, COLOURS["trim"], "metal")
    for z in (.31, .72, 1.13, 1.54, 1.95, 2.36, 2.77):
        bar(frame, 5.23, 8.77, z, z + .022, -.16, -.138, "#50564e", "metal")
    bar(frame, 6.92, 7.08, .87, .925, -.16, -.065, "#373e36", "metal")
    bar(frame, 5.04, 8.96, -.36, -.12, 0, .4, "#8e8b81", "concrete", "")
    lamp(frame, 9.19, 3.02)
    for x in (4.98, 9.02):
        bar(frame, x - .065, x + .065, -.16, .58, .07, .22, "#696b62", "metal", "")


def build(b, lod, m, pieces):
    ring = [tuple(p) for p in b["ring"]]
    footprint = Polygon(ring)
    for plane, area in ((WEST, region(lambda _: -20, ridge)),
                        (EAST, region(ridge, crease)),
                        (EXTENSION, region(crease, lambda _: 20))):
        for triangle in shapely.constrained_delaunay_triangles(footprint.intersection(area)).geoms:
            if triangle.area > .0001:
                points = list(orient(triangle).exterior.coords)[:-1]
                m.poly([(*p, height(plane, p)) for p in points], "roof_seam", ROOF)

    windows = {1: [(6.7, 8.0, 4.5, 5.05)],
               2: [(6.5, 7.7, 1.85, 2.45), (18.2, 19.4, 1.85, 2.45)],
               3: [(10.8, 12.1, 4.45, 5.20)],
               6: [(2.5, 3.7, 2.1, 2.7), (9.7, 10.9, 2.1, 2.7)]}
    person_doors = {1: (11.55, .04), 3: (14.2, -.04), 4: (2.50, -.22)}
    for i, a in enumerate(ring):
        b = ring[(i + 1) % len(ring)]
        profile = wall_profile(a, b)
        holes = [(5.15, 8.85, -.12, 3.22)] if i == 3 else []
        if i in person_doors:
            x, z = person_doors[i]
            holes.append((x - .46, x + .46, z, z + 2.1))
        frame = wall(m, a, b, -1.12, profile, COLOURS, lod,
                     wins=windows.get(i, ()), holes=holes, slot="board_batten", k=i)
        if i == 3:
            vehicle_opening(frame, lod)
        if i in person_doors:
            door(frame, x, z, COLOURS, lod, storm=False)
            if not lod:
                bar(frame, x - .59, x + .59, z - .28, z - .035,
                    0, .3, "#918d83", "concrete", "")
        if not lod:
            for (s0, z0), (s1, z1) in zip(profile, profile[1:]):
                beam(frame, (s0, -.015, z0 - .10), (s1, -.015, z1 - .10),
                     .10, .13, COLOURS["trim"], "metal")
            if i in (2, 6):
                bar(frame, .16, .23, -.11, profile[0][1] - .13,
                    0, .09, COLOURS["trim"], "metal")
            if i == 5:
                bar(frame, .59, .66, .26, 1.05, 0, .055, "#787e75", "metal")
                bar(frame, .48, .8, 1.05, 1.42, 0, .13, "#787e75", "metal", "")
        done(m, frame)
