"""Warehouse building by River Drive, North Hadley.

MEASURED: record outline and laser scan show a ridge at 7.55 m, a break in
the low south pitch, and two lower annex roofs with their own ridges.
FOUND: MassGIS 2025 aerial confirms the green main roof, two roof
penetrations, gray annex roofs, and the yard that wraps around the building.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: the west end is the road approach, with overhead access from the
wider south yard. Assessor use is storage and warehousing.
MADE UP: wall metal and color, openings, trim, bollards and service fixtures.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_north_amherst_homes_common import O, bx, roof, wall
from mesh import Mesh

NAME = "cloud_survey_06_ma_112082_906299"
IDS = ["ma-112082_906299"]
GREEN = "#9eb49c"
GRAY = "#89918b"
WALL = "#a9ada5"
TRIM = "#747d75"
LEAF = "#8a9189"


def person(x):
    return O(x, .94, .00, 2.10, "door", trim=TRIM, leaf="#57635d")


def cargo(x, width, height):
    return O(x, width, .00, height, "garage", trim=TRIM, leaf=LEAF)


def build(record, lod, m, pieces):
    building = Mesh()
    west, east = -10.92, 8.17
    south, north = -9.31, 8.68
    south_eave, knee, ridge, north_eave = 2.87, 4.17, 7.52, 4.28
    cross = [(south, south_eave), (-5.10, knee), (1.98, ridge), (north, north_eave)]
    for index, ((a, za), (b, zb)) in enumerate(zip(cross, cross[1:])):
        fascia = (0, 1, 3) if index == 0 else (1, 2, 3) if index == 2 else (1, 3)
        roof(building, [(west, a, za), (east, a, za), (east, b, zb), (west, b, zb)],
             GREEN, fascia, lod, t=.15, trim=TRIM, slot="roof_seam")

    def facade(a, b, head, openings=(), color=WALL, bumpers=(), corners=(True, True)):
        wall(building, a, b, -.39, head, color, openings, lod, "metal_panel",
             corners=corners, trim=TRIM)
        if not lod and bumpers:
            detail = Mesh()
            for x in bumpers:
                bx(detail, x - .09, x + .09, .13, .31, -.13, .92,
                   "#a58d52", "metal")
            building.add(detail, at=(*a, 0), yaw=math.atan2(b[1] - a[1], b[0] - a[0]))

    facade((west, south), (east, south), south_eave - .14,
           [cargo(5.0, 3.05, 2.53), cargo(11.0, 3.05, 2.53), person(15.8)],
           bumpers=(3.15, 6.85, 9.15, 12.85), corners=(True, False))
    facade((east, south), (east, north), [(v - south, z - .14) for v, z in cross],
           [cargo(10.4, 3.0, 2.72), person(14.1)], corners=(False, True))
    facade((east, north), (west, north), north_eave - .14,
           [O(x, 1.23, 1.65, 2.56, trim=TRIM, cols=2) for x in (9.3, 13.0, 16.8)],
           "#9a9f97")
    facade((west, north), (west, south), [(north - v, z - .14) for v, z in reversed(cross)],
           [person(5.2), cargo(10.6, 3.3, 3.1)], bumpers=(8.7, 12.5))

    # The northeast annex projects north of the higher main eave.
    # The southeast annex fits along the edge of the low south pitch.
    annexes = (
        (3.85, 10.15, 8.67, 10.68, 12.96, 2.77, 3.53, 2.68, True),
        (8.17, 12.79, -9.31, -6.45, -3.27, 3.03, 3.77, 2.89, False),
    )
    for x0, x1, y0, yr, y1, za, zh, zb, north_annex in annexes:
        roof(building, [(x0, y0, za), (x1, y0, za), (x1, yr, zh), (x0, yr, zh)],
             GRAY, (0, 1, 3), lod, trim=TRIM, slot="roof_seam")
        roof(building, [(x0, yr, zh), (x1, yr, zh), (x1, y1, zb), (x0, y1, zb)],
             GRAY, (1, 2, 3), lod, trim=TRIM, slot="roof_seam")
        if north_annex:
            facade((east, y0), (x1, y0), za - .14, color="#91978f")
        else:
            facade((x0, y0), (x1, y0), za - .14, [person(2.4)], "#91978f", corners=(False, True))
        facade((x1, y0), (x1, y1), [(0, za - .14), (yr - y0, zh - .14), (y1 - y0, zb - .14)],
               [person(2.0)] if north_annex else [cargo(2.8, 2.75, 2.65)], "#91978f")
        facade((x1, y1), (x0, y1), zb - .14, color="#91978f")
        if north_annex:
            facade((x0, y1), (x0, y0), [(0, zb - .14), (y1 - yr, zh - .14), (y1 - y0, za - .14)],
                   color="#91978f")

    if not lod:
        for u, v, z in ((-6.95, 3.7, 6.68), (-.6, -5.5, 4.04)):
            building.tube((u, v, z - .2), (u, v, z + .24), .11,
                          n=8, slot="metal", color="#546054")
    m.add(building, yaw=math.atan2(-5.9, 22.96))
