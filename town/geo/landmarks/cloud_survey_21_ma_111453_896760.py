"""Long gabled outbuilding beside Chmura Road, Hadley.

MEASURED: surveyed corners, laser roof slopes and ridge, and ground profile.
FOUND: the 2025 MassGIS aerial shows the roof, the detached small structure
       to its south, and drive access at the west end.
       https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: agricultural or storage use and a light sheet roof.
MADE UP: siding, openings, door hardware, drainage and service fittings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import bar, beam, done, door, lamp, slab, wall

NAME = "cloud_survey_21_ma_111453_896760"
IDS = ["ma-111453_896760"]
PALETTE = dict(wall="#b4b2a5", trim="#d3d1c6", sash="#c6c6bc", door="#6f7470")
ROOF_SOUTH = "#eeeae2"
ROOF_NORTH = "#898e88"
PLINTH = "#8d8980"


def cross_roof(point):
    return point[1] + 0.026 * point[0]


def roof_height(point):
    across = cross_roof(point)
    return min(8.91 + 0.65 * across, 7.89 - 0.65 * across)


def on_ridge(a, b):
    ridge = (7.89 - 8.91) / 1.30
    f = (ridge - cross_roof(a)) / (cross_roof(b) - cross_roof(a))
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def equipment_door(frame, center, threshold, lod):
    left, right = center - 1.8, center + 1.8
    top = threshold + 3.75
    bar(frame, left, right, threshold, top, -.19, -.12 if not lod else .015,
        "#777870", "metal_panel", "")
    if lod:
        return
    for edge in (left, right):
        bar(frame, edge - .075, edge + .075, threshold, top, -.12, .045,
            PALETTE["trim"], "metal")
    bar(frame, left - .09, right + .09, top, top + .13, -.12, .10,
        PALETTE["trim"], "metal")
    for panel in range(1, 10):
        z = threshold + panel * .375
        bar(frame, left + .08, right - .08, z, z + .024, -.12, -.10,
            "#62665f", "metal")
    bar(frame, center - .095, center + .095, threshold + 1, threshold + 1.05,
        -.12, -.025, "#343a34", "metal")


def build(b, lod, m, pieces):
    corners = [tuple(p) for p in b["ring"]]
    west_ridge = on_ridge(corners[0], corners[1])
    east_ridge = on_ridge(corners[2], corners[3])
    planes = ((ROOF_SOUTH, (corners[1], corners[2], east_ridge, west_ridge)),
              (ROOF_NORTH, (west_ridge, east_ridge, corners[3], corners[0])))
    for colour, plane in planes:
        slab(m, [(*p, roof_height(p)) for p in plane], colour, lod, t=.09,
             slot="roof_seam", hide=lambda a, b: abs(a[2] - b[2]) < .01 and a[2] > 8)
    windows = {1: [(9.9, 11.1, 2.8, 3.35), (23.0, 24.2, 2.8, 3.35)],
               2: [(4.15, 5.35, 2.65, 3.20)],
               3: [(7.4, 8.6, 2.65, 3.2), (19.3, 20.5, 2.65, 3.2)]}
    for edge, a in enumerate(corners):
        c = corners[(edge + 1) % 4]
        length = math.dist(a, c)
        heights = [(0, roof_height(a) - .08), (length, roof_height(c) - .08)]
        if edge in (0, 2):
            ridge = west_ridge if edge == 0 else east_ridge
            heights.insert(1, (math.dist(a, ridge), roof_height(ridge) - .08))
        holes = []
        if edge == 0:
            holes = [(3.15, 6.75, .12, 3.87)]
        if edge in (1, 3):
            position, threshold = (16.7, .06) if edge == 1 else (27.15, .02)
            holes = [(position - .46, position + .46, threshold, threshold + 2.10)]
        frame = wall(m, a, c, -1.10, heights, PALETTE, lod, wins=windows.get(edge, ()),
                     holes=holes, slot="metal_panel", k=edge)
        if edge == 0:
            equipment_door(frame, 4.95, .12, lod)
            if not lod:
                bar(frame, 3.02, 6.88, -.16, .12, 0, .38, PLINTH, "concrete", "")
                lamp(frame, 7.2, 3.4)
                bar(frame, 4.51, 5.39, 5.75, 6.30, 0, .06, "#545c55", "metal")
                for height in (5.80, 5.91, 6.02, 6.13, 6.24):
                    bar(frame, 4.56, 5.34, height, height + .035,
                        .06, .09, PALETTE["trim"], "metal")
        if edge in (1, 3):
            door(frame, position, threshold, PALETTE, lod, storm=False)
            if not lod:
                lamp(frame, position + .75, threshold + 2.33)
                bar(frame, position - .62, position + .62, -.25, threshold - .04,
                    0, .38, PLINTH, "concrete", "")
        if not lod:
            for x in (.14, length - .14):
                bar(frame, x - .06, x + .06, -.1, min(z for _, z in heights) - .11,
                    0, .045, PALETTE["trim"], "metal")
            if edge == 3:
                bar(frame, 29.6, 29.92, 1.03, 1.42, 0, .12, "#777b74", "metal", "")
        done(m, frame)
        if edge in (1, 3) and not lod:
            beam(m, (*a, roof_height(a) - .14), (*c, roof_height(c) - .14),
                 .13, .11, PALETTE["trim"], "metal")
