"""Hadley Meadows court end. Wide shingled gable behind the access aisle.
Measured from the branch's 2024 3DEP cut in metres. Parcel context from
https://www.mass.gov/info-details/massgis-data-property-tax-parcels
See the matching research note. Wall openings, finishes and fittings invented.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh, W, bx, face, lamp, louvre, q, turned, wall

NAME = "cloud_ma-111086_899799"
IDS = ["ma-111086_899799"]
TRIM = "#eee6d4"
ROOF = "#5d6061"
ANGLE = 14.13


def pitch(m, start, end, profile, color, slot, across=False):
    """Section in (north, height), or (east, height) for north-running ridges."""
    f = Mesh()
    if across:
        start, end = -end, -start
    f.extrude(
        [
            (profile[0][0], 2.97),
            *[(u, z - 0.16) for u, z in profile],
            (profile[-1][0], 2.97),
        ],
        start,
        end,
        slot,
        color,
    )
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


SIDING = "#b9bcb6"
GABLE = "#70828b"
INK = "#293e4b"
AWNING = "#365765"


def draw(m, b, lod, pieces):
    pitch(
        m,
        -9.73,
        9.73,
        [(-10.74, 3.5), (-0.36, 10.39), (10.74, 3.17)],
        GABLE,
        "wall_shingle",
    )
    ring = [(9.73, 10.74), (-9.73, 10.74), (-9.73, -10.74), (9.73, -10.74)]

    def elevation(f, L):
        if i == 1:
            ops = [
                W(x, 3.31, 0.48, 2.69, frame=INK, bars=(2, 0), head=None, depth=0.24)
                for x in (2.57, 6.52, 15.68, 19.34)
            ]
            # Narrow southern display beside the corner board.
            ops[-1] = W(19.36, 2.53, 0.48, 2.69, frame=INK, bars=(1, 0), head=None)
            ops.append(W(11.1, 2.28, 0.11, 2.72, frame=INK, door=True, leaf=INK))
            ops.extend(
                W(x, 0.99, 0.22, 2.72, frame=INK, bars=(0, 0), head=None, sill=False)
                for x in (9.27, 12.93)
            )
        if i == 0:
            ops = [
                W(x, w, 0.83, 2.52, frame=INK, bars=(n, 1), head=None)
                for x, w, n in [
                    (1.93, 1.3, 1),
                    (4.36, 1.3, 1),
                    (8.02, 2.35, 2),
                    (11.45, 2.35, 2),
                    (15.03, 1.32, 1),
                    (17.54, 1.32, 1),
                ]
            ]
        if i == 2:
            ops = [
                W(x, 1.42, 1.27, 2.46, frame=INK, bars=(1, 0), head=None)
                for x in (2.4, 5.2, 12.18, 14.78)
            ]
            ops.append(W(8.47, 1.16, 0.025, 2.27, door=True, leaf=AWNING))
        if i == 3:
            ops = [
                W(x, 1.85, 0.91, 2.51, frame=INK, bars=(1, 1), head=None)
                for x in (2.34, 5.4, 16.31, 19.17)
            ]
            ops.append(W(10.38, 2.12, -0.055, 2.32, door=True, leaf="#646d6f"))
        wall(f, L, -1.16, 2.97, SIDING, ops, lod, "clapboard")
        bx(f, 0.2, L - 0.2, 0, 0.092, 2.79, 2.97, TRIM, "wood", "bud")
        for a in (0, L - 0.2):
            bx(f, a, a + 0.2, 0, 0.117, -0.27, 2.97, TRIM, "wood", "bud")
        if i in (1, 3):
            # Pair of attic suites set under the measured pitches.
            center = 11.1 if i == 1 else 10.38
            for a in (center - 4.1, center - 2.53, center + 2.53, center + 4.1):
                bx(f, a - 0.69, a + 0.69, 0, 0.095, 4.02, 5.89, TRIM, "wood")
                q(f, a - 0.57, a + 0.57, 4.14, 5.76, 0.104, "#2c424f", "glass")
                if not lod:
                    bx(f, a - 0.57, a + 0.57, 0.105, 0.15, 4.9, 4.98, TRIM, "wood")
                    bx(f, a - 0.03, a + 0.03, 0.105, 0.143, 4.14, 5.76, TRIM, "wood")
                    bx(f, a - 0.76, a + 0.76, 0, 0.18, 3.95, 4.03, TRIM, "wood")
            louvre(f, center, 1.91, 7.32, 8.42)
        if i == 1:
            bx(f, 9.28, 12.92, 0, 0.18, 3.63, 5.17, TRIM, "wood")
            bx(f, 9.42, 12.78, 0.18, 0.218, 3.77, 5.03, INK, "paint")
            # Seamed metal hood over the door, canvas shades over the shop windows.
            f.extrude(
                [(-1.53, 2.86), (-1.53, 3.0), (0, 3.55), (0, 3.41)],
                8.46,
                13.74,
                "roof_seam",
                INK,
            )
            for a, c in ((0.69, 4.44), (4.64, 8.34), (13.87, 17.48), (17.71, 20.88)):
                f.extrude(
                    [
                        (-0.88, 2.43),
                        (-0.88, 2.65),
                        (0, 3.14),
                        (0, 3.06),
                        (-0.8, 2.59),
                        (-0.8, 2.43),
                    ],
                    a,
                    c,
                    "paint",
                    AWNING,
                )
                bx(f, a, c, 0.88, 0.902, 2.45, 2.5, TRIM, "paint")
        if lod:
            return
        for o in ops:
            a, c = o["x0"], o["x1"]
            for x in (a - 0.089, c):
                bx(f, x, x + 0.089, 0, 0.09, o["z0"], o["z1"], TRIM, "wood")
            bx(f, a - 0.09, c + 0.09, 0, 0.115, o["z1"], o["z1"] + 0.065, TRIM, "wood")
            if o.get("door"):
                bx(
                    f,
                    a - 0.07,
                    c + 0.07,
                    -0.4,
                    0.48,
                    -0.34,
                    o["z0"] - 0.006,
                    "#a8a69f",
                    "concrete",
                    "",
                )
                if i != 1:
                    lamp(f, a - 0.24, 1.94)
            if i == 1 and not o.get("door"):
                bx(f, a, c, -0.18, 0.051, 2.09, 2.16, INK, "metal", "")
        if i == 1:
            for a in (8.49, 13.71):
                bx(f, a - 0.12, a + 0.12, 0, 0.24, -0.17, 2.81, TRIM, "wood")
                bx(f, a - 0.17, a + 0.17, 0, 0.29, -0.18, 0.56, "#918f86", "stone")
                f.tube(
                    (a, -0.17, 2.17),
                    (a, -1.42, 2.94),
                    0.065,
                    n=8,
                    slot="metal",
                    color=INK,
                )
            for a in (10.57, 11.63):
                bx(
                    f,
                    a - 0.39,
                    a + 0.39,
                    -0.35,
                    -0.3,
                    0.165,
                    0.32,
                    "#88795b",
                    "metal",
                    "",
                )
                bx(
                    f,
                    a - 0.24,
                    a + 0.24,
                    -0.35,
                    -0.29,
                    2.15,
                    2.23,
                    "#888883",
                    "metal",
                    "",
                )
            for a in (8.49, 13.71):
                bx(f, a - 0.084, a + 0.084, 0.24, 0.43, 1.64, 2.01, INK, "metal")
                bx(
                    f,
                    a - 0.106,
                    a + 0.106,
                    0.43,
                    0.59,
                    1.67,
                    1.94,
                    "#f4d69b",
                    "lit_glass",
                    "",
                )
                bx(f, a - 0.14, a + 0.14, 0.4, 0.62, 1.94, 2.01, INK, "metal", "")
            for a in (10.57, 11.63):
                bx(f, a - 0.39, a + 0.39, -0.35, -0.294, 2.23, 2.3, INK, "metal", "")
                bx(
                    f,
                    a - 0.41,
                    a + 0.41,
                    -0.35,
                    -0.298,
                    0.92,
                    0.998,
                    "#886e48",
                    "metal",
                    "",
                )
            f.extrude(
                [
                    (-2.07, -0.28),
                    (-2.07, -0.043),
                    (-0.65, 0.097),
                    (0.39, 0.097),
                    (0.39, -0.28),
                ],
                8.78,
                13.42,
                "concrete",
                "#afa99e",
            )
            for k in range(11):
                a = 8.6 + k * 0.5
                f.extrude(
                    [(-1.53, 3), (-1.53, 3.042), (0, 3.592), (0, 3.55)],
                    a,
                    a + 0.028,
                    "metal",
                    AWNING,
                )
        if i in (0, 2):
            for a in (0.48, L - 0.48):
                bx(f, a - 0.065, a + 0.065, 0, 0.148, -0.18, 3.21, INK, "metal")
        if i == 2:
            louvre(f, 17.29, 1.52, 1.1, 2.47)
            bx(f, 9.91, 10.49, 0, 0.28, 0.57, 1.52, "#898e8b", "metal")
        if i == 3:
            for a in (8.74, 12.03):
                bx(f, a - 0.14, a + 0.14, 0, 0.28, 0.02, 0.86, INK, "metal")
                f.tube(
                    (a, -0.68, -0.32),
                    (a, -0.68, 1.0),
                    0.092,
                    n=10,
                    slot="metal",
                    color="#b39b51",
                )
            louvre(f, 13.86, 1.58, 1.27, 2.48)

    for i, p in enumerate(ring):
        face(m, p, ring[(i + 1) % 4], elevation)


draw.angle = ANGLE
build = turned(draw)
