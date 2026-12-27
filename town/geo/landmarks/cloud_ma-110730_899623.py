"""Detached equipment hall by the gravel drive. Workshop function inferred.

Measured from the spring 2024 cut. Dimensions in the rotated survey frame.
Found via https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
and Hadley FY2026 parcel data. See the site research note for limitations.
All openings, finishes, grade transitions and fixtures are designed.
"""

import math
import sys
from pathlib import Path

from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, wall, bx, q, lamp, downpipe, louvre, steps

NAME = "cloud_ma-110730_899623"
IDS = ["ma-110730_899623"]
TRIM, LEAF, SIDING, PAINT, ROOF = [
    "#cfc5ad",
    "#345357",
    "metal_panel",
    "#ac9e86",
    "#815f4b",
]


def build(b, lod, m, pieces):
    house = Mesh()

    def elevation(start, end, height, openings, finish=PAINT):
        # Work left to right as viewed from outside. Keep short windows in LOD1.
        f = Mesh()
        length = math.dist(start, end)
        for o in openings:
            o.update(head=None, frame=TRIM, depth=0.16, leaf=LEAF)
        wall(f, length, -1.2, height, finish, openings, lod, SIDING)
        bx(f, 0, length, 0, 0.025, -1.19, 0.19, "#898378", "concrete", "bd")
        for o in openings:
            a, c, z, t = (o[k] for k in ("x0", "x1", "z0", "z1"))
            if lod:
                if t - z < 1.3 or c - a < 0.6:
                    q(f, a, c, z, t, 0.03, "#31454b", "glass")
                continue
            for x in (a - 0.045, c + 0.045):
                bx(f, x - 0.045, x + 0.045, 0, 0.065, z, t, TRIM, "wood")
            bx(f, a - 0.12, c + 0.12, 0, 0.09, t, t + 0.115, TRIM, "wood")
            if o.get("door"):
                bx(f, a - 0.06, c + 0.06, 0, 0.17, z - 0.055, z, TRIM, "metal")
        house.add(
            f, at=(*start, 0), yaw=math.atan2(end[1] - start[1], end[0] - start[0])
        )

    # East-west hall. Ridge sits north of centre with a longer south slope.
    fold = [(-4.51, 5.19), (0.44, 7.99), (4.54, 5.61)]
    house.extrude(
        fold + [(v, z - 0.21) for v, z in reversed(fold)],
        -7.29,
        7.65,
        "roof_seam",
        ROOF,
    )
    for x, k in ((-7.01, -1), (7.37, 1)):
        house.poly(
            [(x, -4.22, 5.21), (x, 4.2, 5.21), (x, 4.2, 5.64), (x, 0.44, 7.83)][::k],
            SIDING,
            PAINT,
        )
    elevation(
        (-7.01, -4.22),
        (7.37, -4.22),
        5.21,
        [W(x, 2.65, 3.17, 4.46, bars=(3, 1)) for x in (2.35, 7.18, 12.03)],
        "#978d7a",
    )
    elevation(
        (7.37, 4.2),
        (-7.01, 4.2),
        5.64,
        [W(1.7, 1.13, 0.14, 2.28, door=True), W(3.85, 1.78, 1.06, 2.35, bars=(1, 0))]
        + [W(x, 2.52, 3.71, 4.84, bars=(2, 0)) for x in (2.99, 7.21, 11.37)],
    )
    elevation(
        (7.37, -4.22),
        (7.37, 4.2),
        5.21,
        [W(x, 1.64, 3.18, 4.39, bars=(1, 1)) for x in (2, 6.42)]
        + [W(4.21, 1.09, 0.2, 2.32, door=True)],
    )
    elevation((-7.01, 4.2), (-7.01, -4.22), 5.21, [])
    dock = Mesh()
    for x in (2.19, 6.23):
        bx(dock, x - 1.77, x + 1.77, 0, 0.16, 0.06, 4.47, "#483e35", "metal")
        bx(dock, x - 1.62, x + 1.62, 0.16, 0.19, 0.08, 4.32, "#677875", "metal_panel")
        if not lod:
            for i in range(1, 8):
                bx(
                    dock,
                    x - 1.62,
                    x + 1.62,
                    0.19,
                    0.214,
                    0.53 * i,
                    0.53 * i + 0.036,
                    "#384440",
                    "metal",
                )
            for dx in (-1.13, -0.38, 0.38, 1.13):
                bx(
                    dock,
                    x + dx - 0.33,
                    x + dx + 0.33,
                    0.19,
                    0.23,
                    2.22,
                    2.59,
                    "#293b44",
                    "glass",
                )
            for dx in (-1.83, 1.83):
                dock.tube(
                    (x + dx, -0.46, -0.3),
                    (x + dx, -0.46, 0.96),
                    0.085,
                    n=8,
                    slot="metal",
                    color="#d9a438",
                )
    if not lod:
        louvre(dock, 3.79, 2.3, 5.91, 6.68)
        lamp(dock, 4.21, 4.77)
    house.add(dock, (-7.01, 4.2, 0), -math.pi / 2)
    office = Mesh()
    bx(office, 0.58, 4.99, 0, 1.22, 2.81, 2.98, "#3b5050", "metal", "b")
    for x in (0.65, 5.25, 9.2, 13.61):
        bx(office, x - 0.09, x + 0.09, 0, 0.12, 0.18, 5.55, "#67584b", "metal")
    if not lod:
        lamp(office, 2.61, 2.1)
        steps(office, 0.93, 2.47, 0.13)
        bx(office, 1.26, 2.14, -0.13, -0.08, 0.25, 0.42, "#adaba4", "metal")
        for x in (0.74, 4.85):
            office.tube(
                (x, -0.09, 2.34), (x, -1.15, 2.82), 0.037, n=6, slot="metal", color=LEAF
            )
        downpipe(office, 14, 5.36)
        for x in (6.53, 7.1):
            bx(office, x - 0.22, x + 0.22, 0, 0.23, 0.91, 1.68, "#737976", "metal")
            office.tube(
                (x, -0.1, 0.03), (x, -0.1, 0.93), 0.032, n=6, slot="metal", color=TRIM
            )
        for x in (-6.62, -2.22, 2.51, 6.97):
            house.box(x - 0.075, x + 0.075, -4.35, -4.2, 0.18, 5.14, "metal", "#625549")
    house.add(office, (7.37, 4.2, 0), math.pi)
    m.add(house, yaw=0.109)
