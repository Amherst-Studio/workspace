"""Russell Street west office. Long half-pitch gable with two lower shed ends.
Measured from the branch's 2024 3DEP cut in metres. Parcel context from
https://www.mass.gov/info-details/massgis-data-property-tax-parcels
See the matching research note. Wall openings, finishes and fittings invented.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh, W, bx, face, lamp, louvre, q, turned, wall

NAME = "cloud_ma-111342_900159"
IDS = ["ma-111342_900159"]
TRIM = "#e4dbca"
ROOF = "#595958"
ANGLE = 3.54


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


BRICK = "#995f4b"
SASH = "#344849"


def draw(m, b, lod, pieces):
    pitch(
        m,
        -13.06,
        10.86,
        [(-9.73, 3.54), (-0.53, 8.14), (9.68, 3.22)],
        BRICK,
        "brick",
        True,
    )
    pitch(m, -9.72, 9.67, [(10.85, 5.04), (15, 3.19)], "#b7ae97", "clapboard")
    pitch(m, -5.57, 5.95, [(-16.18, 3.66), (-13.05, 5.2)], "#b7ae97", "clapboard")
    ring = [
        (-9.73, -12.71),
        (-5.57, -12.71),
        (-5.57, -16.18),
        (5.95, -16.18),
        (5.95, -13.06),
        (9.68, -13.06),
        (9.68, 15),
        (-9.73, 15),
    ]
    # Numbers on each elevation run from the viewer's left.
    windows = {
        0: [2],
        1: [1.72],
        2: [1.68, 4.1, 9.9],
        3: [1.5],
        4: [1.82],
        5: [2.2, 4.95, 7.7, 11.6, 14.35, 17.1, 21.5, 24.25],
        6: [2.05, 4.6, 12.1, 15.1],
        7: [2.45, 5.6, 8.75, 17.9, 21.05, 24.2],
    }

    def elevation(f, L):
        ops = [
            W(
                x,
                1.86 if i in (5, 7) else 1.43,
                0.77,
                2.46,
                frame=SASH,
                glass="#364954",
                bars=(2, 1),
                head=None,
            )
            for x in windows[i]
        ]
        if i in (2, 6, 7):
            x = {2: 6.96, 6: 8.4, 7: 13.34}[i]
            ops.append(
                W(
                    x,
                    2.16 if i == 7 else 1.14,
                    0.035,
                    2.56,
                    door=True,
                    frame=SASH,
                    leaf="#486562",
                )
            )
            if i == 7:
                ops.extend(
                    W(
                        x + s * 1.56,
                        0.83,
                        0.16,
                        2.56,
                        bars=(0, 2),
                        frame=SASH,
                        head=None,
                    )
                    for s in (-1, 1)
                )
        wall(f, L, -1.18, 2.97, BRICK, ops, lod)
        bx(f, 0, L, 0, 0.085, 2.77, 2.95, TRIM, "stone")
        if i == 7:
            # Paired brick pedestals carry the standing seam entrance hood.
            bx(f, x - 2.85, x + 2.85, -0.024, 1.64, 2.68, 2.84, TRIM, "wood", "")
            f.extrude(
                [(-1.72, 2.84), (-1.72, 2.94), (0, 3.32), (0, 3.22)],
                x - 2.92,
                x + 2.92,
                "roof_seam",
                "#41605b",
            )
            for a in (x - 2.51, x + 2.51):
                bx(f, a - 0.24, a + 0.24, 1.02, 1.5, -0.4, 0.8, BRICK, "brick", "")
                bx(f, a - 0.28, a + 0.28, 0.98, 1.54, 0.8, 0.9, TRIM, "stone", "")
                bx(f, a - 0.14, a + 0.14, 1.12, 1.4, 0.9, 2.68, TRIM, "wood", "")
            f.extrude(
                [
                    (-2.32, -0.32),
                    (-2.32, -0.14),
                    (-0.72, 0.025),
                    (0.24, 0.025),
                    (0.24, -0.32),
                ],
                x - 2.26,
                x + 2.26,
                "concrete",
                "#afa99b",
            )
        if lod:
            return
        for o in ops:
            a, c = o["x0"], o["x1"]
            bx(f, a - 0.08, c + 0.08, 0, 0.08, o["z1"], o["z1"] + 0.14, TRIM)
            if o.get("door"):
                bx(
                    f,
                    a - 0.05,
                    c + 0.05,
                    -0.4,
                    0.25,
                    -0.25,
                    0.04,
                    "#adaba1",
                    "concrete",
                    "",
                )
                for h in (a - 1.16, c + 1.16) if i == 7 else (a - 0.36, c + 0.36):
                    lamp(f, h, 1.99)
                for h in (a, c):
                    bx(
                        f,
                        h - 0.048,
                        h + 0.048,
                        -0.39,
                        0.06,
                        0.04,
                        2.56,
                        "#887b64",
                        "metal",
                        "",
                    )
                bx(
                    f,
                    a + 0.13,
                    a + 0.48,
                    -0.355,
                    -0.31,
                    2.12,
                    2.24,
                    "#b4ac99",
                    "metal",
                    "",
                )
                if i == 7:
                    for h in (a + 0.16, c - 0.16):
                        bx(
                            f,
                            h - 0.02,
                            h + 0.02,
                            -0.35,
                            -0.27,
                            0.15,
                            2.12,
                            "#988755",
                            "metal",
                            "",
                        )
                    for t in range(-5, 6):
                        f.extrude(
                            [(-1.72, 2.94), (-1.72, 2.98), (0, 3.36), (0, 3.32)],
                            x + t * 0.5 - 0.018,
                            x + t * 0.5 + 0.018,
                            "metal",
                            "#405047",
                        )
        if i in (5, 7):
            for a in (0.57, L - 0.59):
                bx(f, a - 0.065, a + 0.065, 0, 0.15, -0.1, 3.08, SASH, "metal")
            for a in [9.6, 19.32] if i == 5 else [10.52, 16.2]:
                bx(f, a - 0.18, a + 0.18, 0, 0.16, -0.25, 2.76, "#884f40", "brick")
        if i == 6:
            louvre(f, 17.76, 1.42, 1.1, 2.44)
            bx(f, 5.88, 6.78, 0, 0.32, 0.65, 1.72, "#888b81", "metal")
        if i == 5:
            louvre(f, 26.56, 1.2, 1.3, 2.42)

    for i, p in enumerate(ring):
        face(m, p, ring[(i + 1) % 8], elevation)

    # Daylight above both lower wings.
    def loft(f, L):
        for a in (L / 2 - 1.25, L / 2, L / 2 + 1.25):
            bx(f, a - 0.54, a + 0.54, 0, 0.08, 5.39, 6.71, TRIM, "wood")
            q(f, a - 0.45, a + 0.45, 5.49, 6.61, 0.09, "#384750", "glass")
            if not lod:
                bx(f, a - 0.03, a + 0.03, 0.09, 0.13, 5.49, 6.61, TRIM, "wood")
                bx(f, a - 0.45, a + 0.45, 0.09, 0.14, 6.12, 6.18, TRIM, "wood")

    face(m, (-5, -13.06), (4, -13.06), loft)
    face(m, (4, 10.86), (-5, 10.86), loft)


draw.angle = ANGLE
build = turned(draw)
