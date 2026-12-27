"""Nursery yard carriage barn. Detached service use inferred, date unknown.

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

NAME = "cloud_ma-110623_899741"
IDS = ["ma-110623_899741"]
TRIM, LEAF, SIDING, PAINT, ROOF = [
    "#dfd6bf",
    "#494c43",
    "board_batten",
    "#90443a",
    "#949ca0",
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

    # Offset ridge above a fieldstone plinth.
    profile = [(-5.36, 3.79), (-0.29, 7.02), (5.34, 3.55)]
    house.extrude(
        profile + [(y, z - 0.15) for y, z in reversed(profile)],
        -6.41,
        6.42,
        "roof_seam",
        ROOF,
    )
    for x, k in ((-6.15, -1), (6.16, 1)):
        house.poly(
            [(x, -5.08, 3.84), (x, 5.06, 3.55), (x, -0.29, 6.9)][::k], SIDING, PAINT
        )
    elevation(
        (-6.15, -5.08),
        (6.16, -5.08),
        3.84,
        [W(1.41, 1.27, 0.18, 2.33, door=True)]
        + [W(x, 1.66, 1.25, 2.68, bars=(3, 1)) for x in (4, 6.22, 8.44, 10.66)],
    )
    elevation(
        (6.16, 5.06),
        (-6.15, 5.06),
        3.55,
        [W(x, 2.07, 1.91, 2.91, bars=(2, 0)) for x in (2.3, 6.2, 10.1)],
        "#823a32",
    )
    elevation(
        (6.16, -5.08),
        (6.16, 5.06),
        3.55,
        [W(2.34, 1.05, 0.32, 2.41, door=True), W(6.81, 2.72, 1.35, 2.6, bars=(4, 1))],
    )
    elevation(
        (-6.15, 5.06),
        (-6.15, -5.08),
        3.55,
        [W(x, 1.05, 1.13, 2.52, bars=(1, 2)) for x in (1.34, 8.92)],
    )
    for x, k in ((-6.15, -1), (6.16, 1)):
        house.poly(
            [(x, -5.08, 3.55), (x, 5.06, 3.55), (x, -5.08, 3.84)][::k], SIDING, PAINT
        )
    # West sliding doors hung on a continuous track, with hayloft shutters above.
    yard = Mesh()
    for c in (4.2, 6.34):
        bx(yard, c - 1.06, c + 1.06, 0.01, 0.1, 0.08, 3.14, LEAF, "board_batten")
        if not lod:
            for d in (-0.99, 0.99):
                bx(
                    yard,
                    c + d - 0.06,
                    c + d + 0.06,
                    0.1,
                    0.145,
                    0.08,
                    3.14,
                    TRIM,
                    "wood",
                )
            for z in (0.17, 1.59, 3.05):
                bx(
                    yard,
                    c - 0.93,
                    c + 0.93,
                    0.1,
                    0.145,
                    z - 0.06,
                    z + 0.06,
                    TRIM,
                    "wood",
                )
            yard.tube(
                (c - 0.93, -0.15, 0.28), (c + 0.93, -0.15, 1.5), 0.061, n=4, color=TRIM
            )
            yard.tube(
                (c + 0.93, -0.15, 0.28), (c - 0.93, -0.15, 1.5), 0.061, n=4, color=TRIM
            )
            bx(yard, c - 0.88, c + 0.88, 0.105, 0.135, 1.93, 2.78, "#344655", "glass")
            for d in (-0.44, 0, 0.44):
                bx(
                    yard,
                    c + d - 0.027,
                    c + d + 0.027,
                    0.14,
                    0.17,
                    1.9,
                    2.81,
                    TRIM,
                    "wood",
                )
    bx(yard, 1, 9.45, 0, 0.25, 3.21, 3.34, "#49403b", "metal")
    bx(yard, 4.33, 6.35, 0, 0.07, 4.01, 5.41, TRIM, "wood")
    for x in (4.89, 5.79):
        bx(yard, x - 0.43, x + 0.43, 0.07, 0.12, 4.13, 5.29, "#753831", "board_batten")
    if not lod:
        lamp(yard, 2.51, 2.65)
        for x in (4.53, 6.15):
            for z in (4.34, 5.06):
                bx(
                    yard,
                    x - 0.13,
                    x + 0.13,
                    0.12,
                    0.16,
                    z,
                    z + 0.07,
                    "#393734",
                    "metal",
                )
        for x in (5.12, 5.42):
            bx(yard, x - 0.03, x + 0.03, 0.12, 0.21, 1, 1.38, "#b29d78", "metal")
        front = Mesh()
        steps(front, 0.55, 2.27, 0.17)
        lamp(front, 2.43, 2.15)
        downpipe(front, 11.99, 3.53)
        for x in (0.49, 2.34):
            bx(front, x - 0.07, x + 0.07, 0, 0.14, 0.16, 2.78, TRIM, "wood")
        bx(front, 0.24, 2.62, 0, 0.68, 2.76, 2.89, "#555f5b", "metal")
        house.add(front, (-6.15, -5.08, 0))
        east = Mesh()
        louvre(east, 4.8, 1.3, 4.6, 5.61)
        house.add(east, (6.16, -5.08, 0), math.pi / 2)
    house.add(yard, (-6.15, 5.06, 0), -math.pi / 2)
    m.add(house, yaw=0.042)
