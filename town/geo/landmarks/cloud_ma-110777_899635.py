"""Late nineteenth-century conversion with a low west appendage.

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
from old_campus_common import W, wall, bx, q, lamp, downpipe, steps, chimney

NAME = "cloud_ma-110777_899635"
IDS = ["ma-110777_899635"]
TRIM, LEAF, SIDING, PAINT, ROOF = [
    "#f0dfc5",
    "#344549",
    "clapboard",
    "#a14e3d",
    "#755244",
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

    # Eaves are low enough to put the loft lights in the two gables.
    fold = [(-5.8, 3.66), (0.04, 6.84), (6.53, 3.49)]
    house.extrude(
        fold + [(y, z - 0.18) for y, z in reversed(fold)],
        -4.33,
        5.9,
        "roof_asphalt",
        ROOF,
    )
    for x, k in ((-4.04, -1), (5.63, 1)):
        house.poly(
            [(x, -5.5, 3.53), (x, 6.23, 3.53), (x, 0.04, 6.7), (x, -5.5, 3.69)][::k],
            SIDING,
            PAINT,
        )
    elevation(
        (5.63, 6.23),
        (-4.04, 6.23),
        3.53,
        [W(x, 1.03, 0.91, 2.54, bars=(1, 3)) for x in (1.43, 3.03, 5.32)]
        + [W(7.53, 1.14, 0.35, 2.49, door=True)],
    )
    elevation(
        (-4.04, -5.5),
        (5.63, -5.5),
        3.69,
        [
            W(1.33, 0.98, 0.32, 2.43, door=True),
            W(4.14, 1.25, 1.41, 2.48),
            W(7.76, 1.83, 0.99, 2.54, bars=(3, 1)),
        ],
    )
    elevation(
        (5.63, -5.5),
        (5.63, 6.23),
        3.53,
        [W(x, 1.14, 1.02, 2.59, bars=(1, 3)) for x in (1.74, 3.24, 7.92, 9.42)],
    )
    elevation(
        (-4.04, 6.23),
        (-4.04, -5.5),
        3.53,
        [W(x, 1.07, 1, 2.55, bars=(1, 3)) for x in (1.53, 4.85)],
    )
    for start, angle, centre in [
        ((-4.04, 6.23, 0), -math.pi / 2, 6.19),
        ((5.63, -5.5, 0), math.pi / 2, 5.54),
    ]:
        loft = Mesh()
        for x in (centre - 0.78, centre + 0.78):
            bx(loft, x - 0.55, x + 0.55, 0, 0.095, 3.97, 5.44, TRIM, "wood")
            bx(loft, x - 0.44, x + 0.44, 0.095, 0.112, 4.1, 5.31, "#374955", "glass")
            if not lod:
                bx(loft, x - 0.025, x + 0.025, 0.112, 0.16, 4.1, 5.31, TRIM, "wood")
                bx(loft, x - 0.44, x + 0.44, 0.112, 0.17, 4.68, 4.74, TRIM, "wood")
        house.add(loft, start, angle)
    # Low garden annex. No full-height entrance beneath the short eaves.
    house.extrude(
        [
            (-4.61, 2.01),
            (-3.37, 2.55),
            (-1.23, 1.91),
            (-1.23, 1.79),
            (-3.37, 2.43),
            (-4.61, 1.89),
        ],
        -8.73,
        -4.02,
        "roof_seam",
        "#895748",
    )
    house.poly(
        [(-8.59, -1.36, 1.86), (-8.59, -4.47, 1.93), (-8.59, -3.37, 2.46)],
        SIDING,
        PAINT,
    )
    elevation(
        (-8.59, -1.36), (-8.59, -4.47), 1.86, [W(1.58, 1.56, 0.73, 1.54, bars=(2, 0))]
    )
    for y, lo, hi in [(-4.47, -8.59, -4.04), (-1.36, -4.04, -8.59)]:
        elevation(
            (lo, y),
            (hi, y),
            1.93 if y < -3 else 1.86,
            [W(x, 1.53, 0.8, 1.58, bars=(2, 0)) for x in (1.18, 3.32)],
        )
    entry = Mesh()
    steps(entry, 6.29, 8.83, 0.34)
    bx(entry, 6.06, 9.07, 0, 1.19, 2.86, 3.01, TRIM, "wood")
    for x in (6.45, 8.68):
        entry.box(x - 0.08, x + 0.08, -1.06, -0.9, -0.14, 2.75, "wood", TRIM)
        if not lod:
            entry.box(x - 0.13, x + 0.13, -1.11, -0.85, -0.17, 0.72, "wood", "#ded1b7")
            entry.box(x - 0.15, x + 0.15, -1.13, -0.83, 2.64, 2.85, "wood", "#ded1b7")
    if not lod:
        lamp(entry, 6.76, 2.09)
        bx(entry, 6, 9.13, 0, 1.27, 3.01, 3.1, "#634b41", "metal")
        back = Mesh()
        steps(back, 0.57, 2.09, 0.31)
        lamp(back, 2.15, 1.87)
        house.add(back, (-4.04, -5.5, 0))
        downpipe(entry, 0.26, 3.27)
        for x in (0.59, 3.88, 4.48, 6.16):
            bx(entry, x - 0.18, x + 0.18, 0, 0.09, 0.91, 2.54, LEAF, "wood")
    house.add(entry, (5.63, 6.23, 0), math.pi)
    chimney(house, -1.47, 1.45, 5.68, 7.12, 0.65, 0.52, lod)
    m.add(house, yaw=0.062)
