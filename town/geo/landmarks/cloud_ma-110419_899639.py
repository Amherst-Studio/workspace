"""Conventional interwar house with a cross ridge and rear lean-to.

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

NAME = "cloud_ma-110419_899639"
IDS = ["ma-110419_899639"]
TRIM, LEAF, SIDING, PAINT, ROOF = [
    "#eee6d5",
    "#6a382a",
    "clapboard",
    "#82918a",
    "#484849",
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
            "bdlr"
            if end == (4.29, -3.26) and start[1] == -3.26
            else "bdl"
            if start == (4.29, 2.88) and end[0] == 1.91
            else "bd",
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

    # The north gable intersects the wider transverse roof above the stair.
    roof = Mesh()
    roof.extrude(
        [(-2.12, 6.36), (1, 8.55), (4.1, 6.36), (4.1, 6.18), (1, 8.37), (-2.12, 6.18)],
        -0.79,
        7.69,
        "roof_asphalt",
        ROOF,
    )
    house.add(roof, yaw=math.pi / 2)
    house.poly(
        [(1.91, 7.46, 6.39), (-3.87, 7.46, 6.39), (-1, 7.46, 8.41)], SIDING, PAINT
    )
    house.extrude(
        [
            (-3.48, 6.51),
            (-0.79, 8.49),
            (3.1, 6.39),
            (3.1, 6.2),
            (-0.79, 8.31),
            (-3.48, 6.33),
        ],
        -4.11,
        4.52,
        "roof_asphalt",
        "#504d4c",
    )
    for x, k in ((-3.87, -1), (4.29, 1)):
        house.poly(
            [(x, -3.26, 6.4), (x, 2.88, 6.4), (x, -0.79, 8.33)][::k], SIDING, PAINT
        )
    # Small roof tucked inside the northeast setback and a full-width shed to the south.
    house.extrude(
        [(2.86, 4.48), (4.35, 3.96), (4.35, 3.8), (2.86, 4.32)],
        1.88,
        4.42,
        "roof_seam",
        "#626567",
    )
    house.extrude(
        [(-6.88, 3.03), (-3.23, 4.61), (-3.23, 4.44), (-6.88, 2.86)],
        -4.05,
        4.5,
        "roof_asphalt",
        "#5a5751",
    )

    def sash(x, z):
        return W(x, 0.95, z, z + 1.48, bars=(2, 1))

    elevation(
        (1.91, 7.46),
        (-3.87, 7.46),
        6.39,
        [
            W(1.36, 1.16, 0.63, 2.81, door=True),
            sash(3.31, 1.42),
            sash(4.59, 1.42),
            sash(1.36, 4.17),
            sash(3.95, 4.17),
        ],
    )
    elevation(
        (-3.87, 7.46),
        (-3.87, -3.26),
        6.4,
        [sash(x, z) for x in (1.6, 4.27, 8.16, 9.46) for z in (1.32, 4.09)],
    )
    elevation((1.91, 2.88), (1.91, 7.46), 6.4, [sash(3.22, 1.34), sash(3.22, 4.11)])
    elevation(
        (4.29, -3.26),
        (4.29, 2.88),
        6.4,
        [sash(x, z) for x in (1.48, 4.73) for z in (1.14, 4.01)],
    )
    elevation((4.29, 2.88), (1.91, 2.88), 6.4, [W(1.16, 0.77, 4.8, 5.87)])
    elevation(
        (4.29, 4.18), (1.91, 4.18), 3.91, [W(1.19, 1.45, 1.24, 2.83, bars=(2, 2))]
    )
    elevation((4.29, 2.88), (4.29, 4.18), 3.91, [W(0.65, 0.68, 1.53, 2.79)])
    elevation(
        (-3.87, -3.26),
        (4.29, -3.26),
        6.4,
        [W(x, 1.23, 4.8, 5.94, bars=(1, 1)) for x in (1.91, 6.23)],
    )
    elevation(
        (-3.87, -6.65),
        (4.29, -6.65),
        3,
        [W(x, 1.16, 0.86, 2.32, bars=(1, 1)) for x in (1.28, 2.73, 4.18)]
        + [W(6.78, 1.06, 0.08, 2.19, door=True)],
        "#78877d",
    )
    for x, k in ((-3.87, -1), (4.29, 1)):
        house.poly([(x, -6.65, 3), (x, -3.26, 3), (x, -3.26, 4.47)][::k], SIDING, PAINT)
        elevation(
            (x, -6.65 if k == 1 else -3.26),
            (x, -3.26 if k == 1 else -6.65),
            3,
            [W(1.66, 1.68, 1.16, 2.37, bars=(2, 1))],
        )
    house.poly(
        [(4.29, 2.88, 3.91), (4.29, 4.18, 3.91), (4.29, 2.88, 4.36)], SIDING, PAINT
    )
    chimney(house, 0.54, -0.47, 7.74, 9.06, 0.71, 0.61, lod)
    entry = Mesh()
    steps(entry, 0.29, 2.43, 0.62)
    entry.extrude(
        [(-1.31, 3.14), (0, 3.49), (0, 3.34), (-1.31, 2.99)],
        0.11,
        2.61,
        "roof_seam",
        "#526260",
    )
    if not lod:
        for x in (0.43, 2.29):
            entry.tube((x, -0.045, 2.48), (x, -1.17, 3.05), 0.075, n=4, color=TRIM)
        lamp(entry, 2.17, 2.16)
        back = Mesh()
        lamp(back, 5.84, 1.81)
        downpipe(back, 0.26, 2.73)
        bx(back, 5.81, 7.76, 0, 0.88, -0.85, 0.065, "#91887e", "concrete", "bd")
        for j in range(3):
            bx(
                back,
                5.81,
                7.76,
                0.88 + j * 0.31,
                1.19 + j * 0.31,
                -0.84,
                -0.08 - j * 0.15,
                "#89827b",
                "concrete",
                "bd",
            )
        house.add(back, (-3.87, -6.65, 0))
        for x in (1.36, 3.95):
            bx(entry, x - 0.61, x + 0.61, 0, 0.16, 5.77, 5.85, TRIM, "wood")
        louvre(entry, 2.87, 0.93, 6.81, 7.46)
        downpipe(entry, 5.49, 6.1)
    house.add(entry, (1.91, 7.46, 0), math.pi)
    m.add(house, yaw=0.036)
