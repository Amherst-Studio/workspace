"""Roadside farmhouse with a narrower work ell, inferred from the nursery parcel.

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
from old_campus_common import W, wall, bx, q, lamp, downpipe, louvre, steps, chimney

NAME = "cloud_ma-110614_899706"
IDS = ["ma-110614_899706"]
TRIM, LEAF, SIDING, PAINT, ROOF = [
    "#eee5cf",
    "#395549",
    "clapboard",
    "#c6bc9e",
    "#adaeaa",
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
            "bdl" if start == (3.93, 0.92) and end[0] < 0 else "bd",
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

    def sash(x, z):
        return W(x, 1.02, z, z + 1.55, bars=(2, 3))

    # Three bays to Russell, off-centre hall, two full storeys.
    elevation(
        (-4.66, -11.31),
        (3.93, -11.31),
        6.12,
        [sash(x, 4.03) for x in (1.52, 4.3, 7.07)]
        + [sash(4.3, 1.45), sash(7.07, 1.45), W(1.52, 1.22, 0.64, 2.8, door=True)],
    )
    elevation(
        (3.93, -11.31),
        (3.93, 0.92),
        6.12,
        [sash(x, z) for x in (1.6, 4.34, 8.15, 10.65) for z in (1.38, 4.03)],
    )
    elevation(
        (-4.66, 0.92),
        (-4.66, -11.31),
        6.12,
        [sash(x, 4.03) for x in (1.4, 4.3, 7.7, 10.7)]
        + [sash(x, 1.23) for x in (1.4, 7.7, 10.7)]
        + [W(4.3, 1.1, 0.34, 2.46, door=True)],
    )
    elevation((3.93, 0.92), (-4.66, 0.92), 6.12, [W(7.72, 0.76, 3.75, 5.15)])
    elevation(
        (3.93, 0.92),
        (3.93, 12.58),
        4.76,
        [W(x, 1.8, 1.15, 2.56, bars=(2, 1)) for x in (2.4, 5.05, 9.71)],
        "#b3ad94",
    )
    elevation(
        (-3, 12.58),
        (-3, 0.92),
        4.76,
        [W(x, 1.36, 1.2, 2.55, bars=(1, 1)) for x in (1.75, 4.13, 9.9)]
        + [W(7.1, 1.95, 0.16, 2.35, door=True)],
        "#b3ad94",
    )
    elevation(
        (3.93, 12.58),
        (-3, 12.58),
        4.76,
        [W(1.63, 1.25, 1, 2.4), W(4.85, 1.85, 1.38, 2.4, bars=(2, 0))],
        "#b3ad94",
    )

    # Two longitudinal folds. Local roof coordinates run north and west.
    for start, end, left, peak, right, eave, ridge in [
        (-11.31, 0.92, -3.93, 0.27, 4.66, 6.12, 8.87),
        (0.92, 12.58, -3.93, -0.51, 3, 4.76, 6.66),
    ]:
        roof = Mesh()
        profile = [
            (left - 0.23, eave - 0.01),
            (peak, ridge),
            (right + 0.23, eave - 0.01),
        ]
        roof.extrude(
            profile + [(v, h - 0.17) for v, h in reversed(profile)],
            start - (0.23 if start < 0 else 0.02),
            end + 0.23,
            "roof_seam",
            ROOF,
        )
        for u, order in ((start, -1), (end, 1)):
            if start > 0 and u == start:
                continue
            roof.poly(
                [(u, left, eave), (u, right, eave), (u, peak, ridge - 0.14)][::order],
                SIDING,
                PAINT,
            )
        for v in (left, right):
            roof.box(
                start,
                end,
                v - 0.105,
                v + 0.105,
                eave - 0.21,
                eave - 0.035,
                "wood",
                TRIM,
                "lr",
            )
        house.add(roof, yaw=math.pi / 2)
    chimney(house, -0.62, -5.88, 8, 9.37, 0.85, 0.61, lod)
    port = Mesh()
    steps(port, 0.39, 2.65, 0.63)
    port.box(0.29, 2.75, -1.05, 0.02, 3.18, 3.34, "wood", TRIM)
    for x in (0.48, 2.56):
        port.box(x - 0.075, x + 0.075, -0.93, -0.78, 0.28, 3.18, "wood", TRIM)
    if not lod:
        lamp(port, 2.41, 2.28)
        bx(port, 0.25, 2.8, 0, 1.12, 3.34, 3.42, "#686c68", "metal")
        north = Mesh()
        louvre(north, 3.43, 0.83, 5, 5.68)
        house.add(north, (3.93, 12.58, 0), math.pi)
        louvre(port, 4.39, 0.78, 6.65, 7.42)
        for x in (4.3, 7.07):
            for dx in (-0.83, 0.83):
                for z in (1.45, 4.03):
                    bx(
                        port,
                        x + dx - 0.17,
                        x + dx + 0.17,
                        0,
                        0.055,
                        z,
                        z + 1.55,
                        LEAF,
                        "wood",
                    )
        side = Mesh()
        steps(side, 3.48, 5.12, 0.33)
        lamp(side, 5.13, 1.93)
        downpipe(side, 0.32, 5.86)
        house.add(side, (-4.66, 0.92, 0), -math.pi / 2)
    house.add(port, (-4.66, -11.31, 0))
    m.add(house, yaw=0.054)
