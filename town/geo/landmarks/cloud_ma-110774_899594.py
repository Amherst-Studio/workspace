"""Field-edge Cape parcel, low domestic wing with inferred garage.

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

NAME = "cloud_ma-110774_899594"
IDS = ["ma-110774_899594"]
TRIM, LEAF, SIDING, PAINT, ROOF = [
    "#e1d7bb",
    "#805039",
    "wall_shingle",
    "#a8a592",
    "#ab9471",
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
        bx(
            f,
            0,
            length,
            0,
            0.025,
            -1.19,
            0.19,
            "#898378",
            "concrete",
            "bdr" if end == (-1.29, -3.88) and start[0] == -1.29 else "bd",
        )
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

    # Ridge jog and change of pitch at the shoulder of the garage.
    high = [(-4.12, 3.24), (-0.62, 5.07), (4.7, 2.74)]
    low = [(-4.08, 2.66), (-0.86, 3.48), (3.23, 2.35)]
    for profile, a, c in [(high, -1.48, 9.02), (low, -9.9, -1.26)]:
        house.extrude(
            profile + [(y, z - 0.14) for y, z in reversed(profile)],
            a,
            c,
            "roof_asphalt",
            ROOF,
        )
    house.poly(
        [(-9.67, 3.01, 2.31), (-9.67, -3.88, 2.59), (-9.67, -0.86, 3.38)],
        "clapboard",
        "#877e65",
    )
    for x, k in ((-1.29, -1), (8.81, 1)):
        house.poly(
            [(x, -3.88, 2.74), (x, 4.46, 2.74), (x, -0.62, 4.96), (x, -3.88, 3.26)][
                ::k
            ],
            SIDING,
            PAINT,
        )
    # Trackside entrance with a three-light picture window.
    elevation(
        (-1.29, -3.88),
        (8.81, -3.88),
        3.26,
        [
            W(1.32, 1.03, 0.98, 2.29, bars=(0, 1)),
            W(3.29, 1.03, 0.17, 2.27, door=True),
            W(5.4, 0.82, 0.74, 2.33, bars=(0, 1)),
            W(6.93, 1.94, 0.74, 2.33, bars=(0, 0)),
            W(8.46, 0.82, 0.74, 2.33, bars=(0, 1)),
        ],
    )
    elevation(
        (8.81, -3.88),
        (8.81, 4.46),
        2.74,
        [
            W(1.92, 1.22, 0.99, 2.29, bars=(0, 1)),
            W(4.01, 1.22, 0.99, 2.29, bars=(0, 1)),
            W(6.84, 0.79, 1.46, 2.27, bars=(0, 0)),
        ],
    )
    elevation(
        (8.81, 4.46),
        (-1.29, 4.46),
        2.74,
        [
            W(1.82, 1.78, 1.23, 2.36, bars=(1, 0)),
            W(5.21, 1.01, 0.16, 2.23, door=True),
            W(7.93, 1.44, 0.94, 2.28, bars=(1, 1)),
        ],
    )
    elevation((-1.29, 4.46), (-1.29, -3.88), 2.74, [])
    elevation(
        (-9.67, -3.88),
        (-1.29, -3.88),
        2.59,
        [W(6.98, 1.33, 1.13, 2.15, bars=(1, 1))],
        "#91917f",
    )
    elevation(
        (-1.29, 3.01),
        (-9.67, 3.01),
        2.31,
        [W(x, 1.48, 1.18, 2.01, bars=(2, 0)) for x in (2.47, 6.1)],
        "#91917f",
    )
    elevation(
        (-9.67, 3.01),
        (-9.67, -3.88),
        2.31,
        [W(3.83, 1.84, 1.03, 2.07, bars=(2, 1))],
        "#91917f",
    )
    house.poly(
        [(-9.67, 3.01, 2.31), (-9.67, -3.88, 2.31), (-9.67, -3.88, 2.59)],
        SIDING,
        "#91917f",
    )
    garage = Mesh()
    bx(garage, 0.54, 5.7, 0.04, 0.1, 0.05, 2.34, TRIM, "wood")
    bx(garage, 0.68, 5.56, 0.1, 0.14, 0.09, 2.19, "#62665a", "metal_panel")
    if not lod:
        for z in (0.59, 1.11, 1.63):
            bx(garage, 0.68, 5.56, 0.14, 0.17, z, z + 0.035, "#414739", "metal")
        for x in (1.3, 2.51, 3.72, 4.93):
            bx(garage, x - 0.44, x + 0.44, 0.14, 0.18, 1.72, 2.08, "#324043", "glass")
        lamp(garage, 5.95, 1.78)
        bx(garage, 2.95, 3.31, 0.14, 0.23, 0.34, 0.4, "#303433", "metal")
        back = Mesh()
        steps(back, 4.53, 5.89, 0.15, tread=0.77)
        lamp(back, 6.1, 1.84)
        downpipe(back, 0.3, 2.33)
        house.add(back, (8.81, 4.46, 0), math.pi)
    house.add(garage, (-9.67, -3.88, 0))
    door = Mesh()
    bx(door, 2.26, 4.36, 0, 0.95, 2.59, 2.72, LEAF, "wood")
    if not lod:
        steps(door, 2.51, 4.09, 0.16, tread=0.86)
        lamp(door, 4.13, 1.97)
        for x in (2.43, 4.19):
            door.tube((x, -0.07, 2.3), (x, -0.83, 2.6), 0.045, n=4, color=TRIM)
        downpipe(door, 9.81, 2.84)
        attic = Mesh()
        louvre(attic, 3.28, 1.11, 3.45, 4.08)
        house.add(attic, (8.81, -3.88, 0), math.pi / 2)
    house.add(door, (-1.29, -3.88, 0))
    m.add(house, yaw=0.088)
