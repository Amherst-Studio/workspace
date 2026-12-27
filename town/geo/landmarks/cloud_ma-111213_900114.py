"""East end condominium. Offset saltbox section over the deep garden wing.
Measured from the branch's 2024 3DEP cut in metres. Parcel context from
https://www.mass.gov/info-details/massgis-data-property-tax-parcels
See the matching research note. Wall openings, finishes and fittings invented.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh, W, bx, face, lamp, louvre, q, turned, wall

NAME = "cloud_ma-111213_900114"
IDS = ["ma-111213_900114"]
TRIM = "#f5ead5"
ROOF = "#615b55"
ANGLE = 2.8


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
    # Exclude concealed floors at intersecting pitches.
    f.f = [face for face in f.f if not all(f.v[k][2] == 2.97 for k in face[0])]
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


BLUE = "#718897"
SHALE = "#455966"
OAK = "#965e38"


def draw(m, b, lod, pieces):
    pitch(
        m,
        -7.86,
        7.86,
        [(-7.51, 3.46), (-3.22, 7.67), (0.1, 4.43)],
        BLUE,
        "wall_shingle",
    )
    pitch(
        m, 7.85, 11.21, [(-7.5, 3.41), (-4.29, 6.62), (-0.74, 3.18)], SHALE, "clapboard"
    )
    pitch(
        m,
        -3.14,
        9.06,
        [(-7.73, 3.24), (-6.82, 3.76), (-2.72, 7.08), (6.82, 3.91)],
        BLUE,
        "clapboard",
        True,
    )
    pitch(m, -7.51, 0.1, [(-10.06, 3.38), (-7.87, 4.23)], SHALE, "board_batten", True)
    ring = [
        (-7.73, 0.1),
        (-10.06, 0.1),
        (-10.06, -7.51),
        (11.21, -7.51),
        (11.21, -0.74),
        (6.82, -0.74),
        (6.82, 9.06),
        (-7.73, 9.06),
    ]
    # West picture window, kitchen lights, corner suite and garden doors.
    lights = {
        0: [(1.16, 1.02, 1.15)],
        1: [(1.84, 2.32, 0.67), (6.53, 1.03, 0.82)],
        2: [
            (2.1, 1.45, 0.84),
            (5.72, 2.31, 0.84),
            (9.61, 1.58, 1.33),
            (14.28, 0.92, 0.77),
            (15.57, 0.92, 0.77),
            (18.82, 1.86, 0.77),
        ],
        3: [(1.61, 1.62, 0.91), (4.98, 1.62, 0.91)],
        4: [(2.2, 2.63, 0.77)],
        5: [(1.62, 1.18, 0.8), (6.7, 1.55, 0.8), (8.57, 0.86, 1.32)],
        6: [
            (2.02, 2.15, 0.77),
            (5.08, 1.45, 0.77),
            (10.78, 1.24, 1.42),
            (12.73, 1.24, 1.42),
        ],
        7: [(7.85, 0.86, 1.29)],
    }

    def elevation(f, L):
        ops = [
            W(
                x,
                w,
                z,
                2.39,
                frame=TRIM,
                depth=0.176,
                head=None,
                sill=False,
                bars=(2 if w > 2 else 0, 1),
                glass="#354751",
            )
            for x, w, z in lights[i]
        ]
        if i == 1:
            ops.extend(
                [
                    W(4.46, 1.09, 0.055, 2.33, door=True, depth=0.25, leaf=OAK),
                    W(3.55, 0.45, 0.31, 2.33, bars=(0, 3), head=None, sill=False),
                ]
            )
        if i == 5:
            ops.append(W(4.02, 2.19, 0.09, 2.4, door=True, leaf=TRIM))
        wall(
            f, L, -1.17, 2.97, SHALE if i in (0, 3, 4) else BLUE, ops, lod, "clapboard"
        )
        bx(f, 0.15, L - 0.15, 0, 0.048, 2.75, 2.92, TRIM, "wood", "bud")
        for a in (0, L - 0.15):
            bx(f, a, a + 0.15, 0, 0.082, -0.22, 2.93, TRIM, "wood", "bud")
        if i == 7:
            # A single broad door with a row of divided lights.
            bx(f, 0.66, 6.57, 0, 0.105, -0.22, 2.59, TRIM, "wood")
            bx(f, 0.82, 6.41, 0.105, 0.14, -0.18, 2.44, SHALE, "wood")
            if not lod:
                for j in range(8):
                    x = 1.24 + 0.68 * j
                    q(f, x - 0.27, x + 0.27, 1.83, 2.28, 0.154, "#243641", "glass")
                    bx(f, x - 0.018, x + 0.018, 0.15, 0.175, 1.83, 2.28, TRIM, "wood")
                    for z in (0.1, 0.66, 1.22):
                        bx(
                            f,
                            x - 0.29,
                            x + 0.29,
                            0.14,
                            0.175,
                            z,
                            z + 0.46,
                            "#59717d",
                            "wood",
                        )
                for a in (0.43, 6.87):
                    lamp(f, a, 1.87)
        if i == 1:
            bx(f, 2.91, 5.92, -0.26, 1.39, -0.45, 0.05, "#aba293", "stone", "")
            bx(f, 2.71, 6.12, 1.39, 1.76, -0.47, -0.105, "#aba293", "stone", "")
            # Little triangular portico with open timber truss.
            for a, c, h, k in [(2.83, 4.42, 2.63, 3.45), (4.42, 6.01, 3.45, 2.63)]:
                g = Mesh()
                g.extrude(
                    [(a, h), (c, k), (c, k + 0.13), (a, h + 0.13)],
                    -0.04,
                    1.58,
                    "roof_asphalt",
                    ROOF,
                )
                g.extrude(
                    [(a, h - 0.145), (c, k - 0.145), (c, k), (a, h)],
                    1.41,
                    1.59,
                    "wood",
                    TRIM,
                )
                f.add(g, yaw=-math.pi / 2)
            bx(f, 2.85, 5.99, 1.24, 1.56, 2.44, 2.61, TRIM, "wood", "")
            for a in (3.1, 5.71):
                bx(f, a - 0.105, a + 0.105, 1.12, 1.33, 0.78, 2.54, TRIM, "wood", "")
                bx(
                    f,
                    a - 0.155,
                    a + 0.155,
                    1.07,
                    1.38,
                    0.05,
                    0.68,
                    "#897e6d",
                    "stone",
                    "",
                )
                bx(f, a - 0.18, a + 0.18, 1.045, 1.405, 0.68, 0.78, TRIM, "wood", "")
        if lod:
            return
        for o in ops:
            a, c, z = o["x0"], o["x1"], o["z0"]
            bx(f, a - 0.11, c + 0.11, 0, 0.11, o["z1"], o["z1"] + 0.12, TRIM, "wood")
            for h in (a - 0.08, c):
                bx(f, h, h + 0.08, 0, 0.09, z, o["z1"], TRIM, "wood")
            if o.get("door"):
                continue
            bx(f, a - 0.095, c + 0.095, 0, 0.13, z - 0.097, z, TRIM, "wood")
            if i in (2, 3, 6) and c - a > 1.3:
                for t in (a - 0.43, c + 0.13):
                    bx(f, t, t + 0.3, 0, 0.069, z, 2.39, "#33454a", "wood")
                    for h in (z + 0.14, 2.16):
                        bx(f, t, t + 0.3, 0.07, 0.103, h, h + 0.09, SHALE, "wood")
        if i == 1:
            lamp(f, 5.31, 1.81)
            for a in (3.1, 5.71):
                bx(f, a - 0.17, a + 0.17, 1.04, 1.41, 2.31, 2.44, TRIM, "wood", "")
            for a in (4.29, 4.63):
                bx(
                    f,
                    a - 0.143,
                    a + 0.143,
                    -0.22,
                    -0.195,
                    0.19,
                    0.77,
                    "#70402b",
                    "wood",
                    "",
                )
                q(f, a - 0.112, a + 0.112, 0.24, 0.72, -0.184, "#af764a", "wood")
            bx(f, 4.09, 4.83, -0.215, -0.17, 0.065, 0.17, "#ad905f", "metal", "")
            bx(f, 4.04, 4.88, -0.22, -0.18, 2.17, 2.28, OAK, "wood", "")
            bx(f, 3.89, 5.02, -0.22, 0.13, 0.05, 0.063, "#8b806d", "metal", "")
            bx(f, 5.18, 5.28, 0, 0.043, 1.16, 1.34, SHALE, "metal")
            bx(f, 5.21, 5.25, 0.043, 0.062, 1.21, 1.27, TRIM, "paint")
            bx(f, 4.35, 4.49, 1.37, 1.53, 2.61, 3.38, TRIM, "wood", "")
            for h in (1.37, 1.73):
                bx(f, 4.07, 4.85, -0.21, -0.18, h, h + 0.04, OAK, "wood", "")
        if i == 5:
            bx(f, 2.55, 5.48, -0.42, 1.05, -0.46, 0.08, "#acaa9e", "concrete", "")
            lamp(f, 5.52, 1.84)
        if i == 6:
            louvre(f, 7.4, 1.52, 1.36, 2.22)
            bx(f, 8.87, 9.53, 0, 0.17, 0.58, 1.41, "#858b88", "metal")
        if i in (2, 5, 7):
            bx(f, 0.21, 0.31, 0, 0.145, -0.23, 3.19, TRIM, "metal")

    for i, p in enumerate(ring):
        face(m, p, ring[(i + 1) % 8], elevation)

    def bullseye(f, L):
        for r, d, c in [(0.68, 0.055, TRIM), (0.534, 0.073, "#293942")]:
            f.tube(
                (3.32, -(d - 0.014), 5.4),
                (3.32, -d, 5.4),
                r,
                n=24,
                slot="wood",
                color=c,
            )
        bx(f, 2.8, 3.84, 0.075, 0.112, 5.36, 5.44, TRIM, "wood")
        bx(f, 3.28, 3.36, 0.075, 0.13, 4.88, 5.92, TRIM, "wood")

    face(m, (-7.86, 0.1), (-7.86, -7.51), bullseye)
    face(m, (6.82, 9.06), (-7.73, 9.06), lambda f, L: louvre(f, 9.52, 1.06, 4.64, 5.91))
    face(
        m, (11.21, -7.51), (11.21, -0.74), lambda f, L: louvre(f, 3.21, 0.85, 4.6, 5.43)
    )


draw.angle = ANGLE
build = turned(draw)
