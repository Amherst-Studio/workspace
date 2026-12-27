"""East Commons diagonal condominium. Steep central span and short lower east ridge.
Measured from the branch's 2024 3DEP cut in metres. Parcel context from
https://www.mass.gov/info-details/massgis-data-property-tax-parcels
See the matching research note. Wall openings, finishes and fittings invented.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh, W, bx, face, lamp, louvre, q, turned, wall

NAME = "cloud_ma-111210_900137"
IDS = ["ma-111210_900137"]
TRIM = "#f1e9d9"
ROOF = "#675f57"
ANGLE = 31.64


def pitch(m, start, end, profile, color, slot, across=False):
    """Section in (north, height), or (east, height) for north-running ridges."""
    f = Mesh()
    if across:
        start, end = -end, -start
    base = 2.97
    f.extrude(
        [
            (profile[0][0], base),
            *[(u, z - 0.16) for u, z in profile],
            (profile[-1][0], base),
        ],
        start,
        end,
        slot,
        color,
    )
    # Omit the interior horizontal floor where the two roof volumes intersect.
    f.f = [face for face in f.f if not all(f.v[k][2] == base for k in face[0])]
    for (a, h), (b, k) in zip(profile, profile[1:]):
        f.extrude(
            [(a, h - 0.17), (b, k - 0.17), (b, k - 0.035), (a, h - 0.035)],
            start - 0.21,
            end + 0.21,
            "wood",
            TRIM,
        )
        f.extrude(
            [(a, h - 0.04), (b, k - 0.04), (b, k), (a, h)],
            start - 0.24,
            end + 0.24,
            "roof_asphalt",
            ROOF,
        )
    m.add(f, yaw=-math.pi / 2 if across else 0)


SAGE = "#93a292"
MOSS = "#465b50"


def draw(m, b, lod, pieces):
    pitch(m, -9.1, 5.83, [(-7.08, 4.1), (-3.63, 7.54), (0.85, 3.19)], SAGE, "clapboard")
    pitch(
        m,
        5.82,
        11.41,
        [(-7.07, 4.13), (-4.52, 6.65), (-0.87, 3.17)],
        MOSS,
        "wall_shingle",
    )
    pitch(
        m,
        -3.54,
        12.06,
        [(-3.76, 4.04), (-0.63, 6.63), (3.1, 3.55), (3.85, 3.31)],
        SAGE,
        "clapboard",
        True,
    )
    pitch(m, -7.08, 0.83, [(-10.59, 3.73), (-9.11, 4.19)], MOSS, "board_batten", True)
    ring = [
        (-3.76, 0.83),
        (-10.59, 0.83),
        (-10.59, -7.08),
        (11.41, -7.08),
        (11.41, -0.87),
        (7.42, -0.87),
        (6.81, -2.71),
        (5.8, 1.01),
        (3.85, 1.01),
        (3.85, 12.06),
        (-3.76, 12.06),
    ]
    # Tall pairs face the lawn. Short awnings light the passage and garage.
    bays = {
        0: [(1.8, 1.28), (4.55, 1.28)],
        1: [(1.72, 1.45), (6.13, 1.47)],
        2: [(2.4, 1.95), (6.45, 1.15), (8.04, 1.15), (13.1, 1.63), (18.62, 2.55)],
        3: [(1.67, 1.28), (4.03, 1.28)],
        4: [(1.94, 2.12)],
        5: [(0.96, 0.72)],
        6: [(1.88, 1.72)],
        7: [(0.97, 0.81)],
        8: [(2.1, 1.66), (5.36, 1.32), (9, 1.32)],
        9: [(1.67, 1.29), (5.9, 1.29)],
        10: [(9.77, 1.04)],
    }

    def elevation(f, L):
        ops = [
            W(
                x,
                w,
                1.37 if i in (5, 7, 9, 10) else 0.75,
                2.38,
                depth=0.16,
                head=None,
                bars=(2 if w > 1.9 else 1, 1),
                frame=TRIM,
                sill=False,
            )
            for x, w in bays[i]
        ]
        if i == 1:
            ops.append(W(4.03, 1.14, 0.08, 2.32, door=True, depth=0.21, leaf="#894331"))
        if i == 2:
            ops.append(W(10.68, 1.93, 0.12, 2.36, door=True, leaf=MOSS))
        wall(f, L, -1.16, 2.97, SAGE if i != 3 else MOSS, ops, lod, "clapboard")
        bx(f, 0.001, L - 0.001, 0, 0.035, -1.18, 0.035, "#99948b", "concrete")
        for a in (0.13, L - 0.264) if i in (0, 5, 7) else (0, L - 0.134):
            bx(f, a, a + 0.134, 0, 0.074, 0.035, 2.97, TRIM, "wood", "bud")
        if i == 10:
            # Two separately framed carriage doors along the diagonal drive.
            for x in (2.42, 5.86):
                bx(f, x - 1.5, x + 1.5, 0, 0.085, -0.21, 2.51, MOSS, "wood")
                bx(f, x - 1.39, x + 1.39, 0.085, 0.109, -0.14, 2.38, TRIM, "wood")
                if lod:
                    continue
                for a in (x - 1, x - 0.34, x + 0.34, x + 1):
                    q(f, a - 0.28, a + 0.28, 1.84, 2.23, 0.129, "#334546", "glass")
                    for z in (0.04, 0.64, 1.24):
                        bx(
                            f,
                            a - 0.27,
                            a + 0.27,
                            0.11,
                            0.137,
                            z,
                            z + 0.45,
                            "#ccc8b7",
                            "wood",
                        )
                        q(f, a - 0.22, a + 0.22, z + 0.05, z + 0.4, 0.145, TRIM, "wood")
                lamp(f, x + 1.71, 1.86)
        if i == 1:
            bx(f, 2.35, 5.74, -0.23, 1.48, -0.52, 0.074, "#b0a99b", "concrete", "")
            bx(f, 2.17, 5.9, 1.48, 1.86, -0.53, -0.092, "#a59f95", "concrete", "")
            f.extrude(
                [(-1.62, 2.61), (-1.62, 2.75), (0, 3.3), (0, 3.17)],
                2.26,
                5.8,
                "roof_seam",
                MOSS,
            )
            for a in (2.63, 5.42):
                bx(f, a - 0.1, a + 0.1, 1.16, 1.36, 0.1, 2.75, TRIM, "wood", "")
                bx(f, a - 0.16, a + 0.16, 1.1, 1.42, 0.074, 0.57, MOSS, "wood", "")
                bx(f, a - 0.19, a + 0.19, 1.07, 1.45, 0.57, 0.65, TRIM, "wood", "")
        if lod:
            return
        for o in ops:
            a, c, z = o["x0"], o["x1"], o["z0"]
            for t in (a - 0.09, c):
                bx(f, t, t + 0.09, 0, 0.08, z, o["z1"], TRIM, "wood")
            bx(f, a - 0.13, c + 0.13, 0, 0.11, o["z1"], o["z1"] + 0.135, TRIM, "wood")
            if not o.get("door"):
                bx(f, a - 0.11, c + 0.11, 0, 0.135, z - 0.08, z, TRIM, "wood")
        if i == 1:
            lamp(f, 3.12, 1.79)
            for a in (3.83, 4.23):
                bx(
                    f,
                    a - 0.16,
                    a + 0.16,
                    -0.18,
                    -0.152,
                    0.23,
                    0.8,
                    "#613329",
                    "wood",
                    "",
                )
                q(f, a - 0.125, a + 0.125, 0.28, 0.75, -0.139, "#9c523a", "wood")
            bx(f, 3.67, 4.39, -0.177, -0.131, 1.74, 1.78, TRIM, "wood", "")
            for a in (2.63, 5.42):
                bx(f, a - 0.165, a + 0.165, 1.11, 1.41, 2.48, 2.61, TRIM, "wood", "")
            for a in (2.56, 5.5):
                bx(f, a - 0.04, a + 0.04, 1.62, 1.7, -0.1, 0.86, MOSS, "metal", "")
                f.tube(
                    (a, -1.78, 0.84),
                    (a, -1.25, 1.03),
                    0.044,
                    n=8,
                    slot="metal",
                    color=MOSS,
                )
            for h in (3.74, 4.03, 4.32):
                bx(f, h - 0.02, h + 0.02, -0.175, -0.14, 0.98, 2.12, TRIM, "wood", "")
        if i == 2:
            bx(f, 9.23, 12.12, -0.4, 1.08, -0.5, 0.114, "#a89e90", "concrete", "")
            lamp(f, 11.93, 1.75)
        if i in (2, 8, 10):
            bx(f, 0.26, 0.36, 0, 0.13, -0.14, 3.4, TRIM, "metal")
        if i == 9:
            louvre(f, 3.8, 1.26, 1.42, 2.2)
            bx(f, 4.73, 5.02, 0, 0.2, 0.72, 1.32, "#828679", "metal")

    for i, p in enumerate(ring):
        face(m, p, ring[(i + 1) % 11], elevation)
    face(m, (-9.1, 0.83), (-9.1, -7.08), lambda f, L: louvre(f, 4.46, 1.1, 4.91, 5.97))
    face(
        m,
        (11.41, -7.08),
        (11.41, -0.87),
        lambda f, L: louvre(f, 2.56, 0.78, 4.31, 5.24),
    )
    face(
        m, (3.85, 12.06), (-3.76, 12.06), lambda f, L: louvre(f, 4.48, 0.86, 4.46, 5.48)
    )


draw.angle = ANGLE
build = turned(draw)
