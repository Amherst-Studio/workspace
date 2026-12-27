"""Divided-array Colonial. Scan sections and aerial roof finish, designed elevations.
See out/research/ma-113609_904815.md for evidence by side.
"""

NAME = "cloud_ma-113609_904815"
IDS = ["ma-113609_904815"]
CLAD = "clapboard"
ROOF_SLOT = "roof_asphalt"
BODY, TRIM, ACCENT, ROOF = ["#c5cfd0", "#f4efdd", "#395670", "#656769"]
import math
from mesh import Mesh


def build(b, lod, m, pieces):
    shell = Mesh()

    def rect(o, x, y, z, w, h, c, mat="paint"):
        o.poly(
            [
                (x - w / 2, y, z),
                (x + w / 2, y, z),
                (x + w / 2, y, z + h),
                (x - w / 2, y, z + h),
            ],
            mat,
            c,
        )

    def wall(x, y, angle, length, height, openings, colour=BODY, material=CLAD):
        """Distance along edge, sill, width, height, joinery. Local exterior is -Y."""
        o = Mesh()

        def bar(u, z, w, h, c=TRIM, d=0.075, mat="wood"):
            o.box(u - w / 2, u + w / 2, -d, 0.012, z, z + h, mat, c, "b")

        cuts = sorted(
            {
                0,
                length,
                *[u + side * w / 2 for u, z, w, h, k in openings for side in (-1, 1)],
            }
        )
        for l, r in zip(cuts, cuts[1:]):
            assert l >= 0 and r <= length
            base = -1.2
            for u, z, w, h, k in sorted(openings, key=lambda t: t[1]):
                if abs((l + r) / 2 - u) < w / 2:
                    assert z >= base and z + h <= height, (u, z, height)
                    rect(o, (l + r) / 2, 0, base, r - l, z - base, colour, material)
                    base = z + h
            rect(o, (l + r) / 2, 0, base, r - l, height - base, colour, material)
        for u, z, w, h, k in openings:
            glass = k in ("sash", "fixed", "fan")
            c = "#344954" if glass else ACCENT if k != "vent" else "#28282a"
            rect(o, u, 0.09, z, w, h, c, "glass" if glass else "wood")
            if lod:
                rect(o, u, -0.02, z + h, w + 0.15, 0.105, TRIM)
                continue
            for side in (-1, 1):
                a = u + side * (w / 2 + 0.036)
                o.box(
                    a - 0.047,
                    a + 0.047,
                    -0.076,
                    0.11,
                    z - 0.035,
                    z + h + 0.03,
                    "wood",
                    TRIM,
                )
            for level in (z, z + h):
                o.box(
                    u - w / 2 - 0.12,
                    u + w / 2 + 0.12,
                    -0.12,
                    0.12,
                    level - 0.052,
                    level + 0.052,
                    "wood",
                    TRIM,
                )
            if glass:
                bar(u, z + h * 0.48, w, 0.055, TRIM, 0.038)
                for j in range(1, math.ceil(w / 0.51)):
                    bar(
                        u - w / 2 + j * w / math.ceil(w / 0.51),
                        z + 0.05,
                        0.025,
                        h - 0.1,
                        TRIM,
                        0.026,
                    )
                if k == "sash":
                    for level in (0.25, 0.75):
                        bar(u, z + h * level, w, 0.023, TRIM, 0.022)
            elif k == "door":
                rect(o, u, 0.064, z + h * 0.54, w * 0.73, h * 0.38, "#354751", "glass")
                for t in (0.54, 0.73, 0.92):
                    bar(u, z + h * t, w * 0.8, 0.042, TRIM, 0.026)
                for side in (-1, 1):
                    bar(
                        u + side * w * 0.37,
                        z + h * 0.54 + 0.046,
                        0.04,
                        h * 0.38 - 0.05,
                        TRIM,
                        0.03,
                    )
                    bar(u + side * w * 0.21, z + 0.16, w * 0.31, 0.73, ACCENT, 0.033)
                bar(u + w * 0.38, z + 0.99, 0.075, 0.17, "#d0a964", 0.14, "metal")
                bar(
                    u + w / 2 + (0.91 if y == -5.42 else 0.29),
                    z + 1.52,
                    0.18,
                    0.32,
                    "#343435",
                    0.2,
                    "metal",
                )
                bar(
                    u + w / 2 + (0.91 if y == -5.42 else 0.29),
                    z + 1.58,
                    0.13,
                    0.2,
                    "#ffdfab",
                    0.215,
                    "lit_glass",
                )
                if z > 0.14 and y != -5.42:
                    for j in range(math.ceil(z / 0.18)):
                        o.box(
                            u - w / 2 - 0.32,
                            u + w / 2 + 0.32,
                            -0.59 - j * 0.29,
                            -0.01 if j == 0 else -0.59 - (j - 1) * 0.29,
                            -0.35,
                            z - 0.06 - j * 0.16,
                            "stone",
                            "#928c83",
                            "bd",
                        )
            elif k == "garage":
                for j in range(1, 6):
                    bar(u, z + h * j / 6, w, 0.038, "#8b8780", 0.033)
                for j in range(4):
                    rect(
                        o,
                        u + w * (j - 1.5) / 4,
                        0.046,
                        z + h * 0.7,
                        w * 0.19,
                        0.23,
                        "#3c4b52",
                        "glass",
                    )
        if not lod:
            for a in (0.058, length - 0.058):
                bar(a, 0.02, 0.116, height - 0.16)
            bar(length / 2, height - 0.14, length, 0.134, TRIM, 0.085)
        shell.add(o, (x, y, 0), angle)

    def roof(x, y, angle, span, profile, colour=ROOF, slot=ROOF_SLOT):
        """Section in metres, from one drip edge to the other."""
        o = Mesh()
        o.extrude(
            profile + [(v, z - 0.15) for v, z in reversed(profile)],
            0,
            span,
            slot,
            colour,
        )
        if not lod:
            for end in (0, span):
                o.extrude(
                    [(v * 1.002, z - 0.025) for v, z in profile]
                    + [(v * 1.002, z - 0.2) for v, z in reversed(profile)],
                    end - 0.035,
                    end + 0.035,
                    "wood",
                    TRIM,
                )
        shell.add(o, (x, y, 0), angle)

    def peak(x, y, angle, width, h, left, ridge, right, colour=BODY):
        o = Mesh()
        o.poly(
            [
                (0, 0, h),
                (width, 0, h),
                (width, 0, right),
                (left, 0, ridge),
                (0, 0, right),
            ],
            CLAD,
            colour,
        )
        shell.add(o, (x, y, 0), angle)

    E = math.pi / 2
    N = math.pi
    W = -E

    def bank(x, y, z, count, pitch):
        for j in range(count):
            a = x + j * 1.026
            for step in range(2):
                b = y + step * 0.98
                h = z + pitch * step * 0.98
                shell.extrude(
                    [
                        (b, h),
                        (b + 0.95, h + pitch * 0.95),
                        (b + 0.95, h + pitch * 0.95 - 0.056),
                        (b, h - 0.056),
                    ],
                    a,
                    a + 1,
                    "glass",
                    "#273b50",
                )
                if not lod:
                    for edge in (a + 0.013, a + 0.987):
                        shell.tube(
                            (edge, b, h),
                            (edge, b + 0.95, h + pitch * 0.95),
                            0.014,
                            n=4,
                            slot="metal",
                            color="#94a3ab",
                        )

    # High rear wall and a shallow street gallery below the two solar fields.
    roof(-5.79, 0, 0, 15.41, [(-5.63, 6.21), (-0.63, 8.43), (4.54, 6.14)])
    bank(-4.88, -5.07, 6.58, 2, 0.444)
    bank(-1.54, -5.07, 6.58, 10, 0.444)
    bays = [1.49, 4.39, 7.52, 10.65, 13.6]
    wall(
        -5.59,
        -5.42,
        0,
        14.99,
        6.18,
        [(u, 4.16, 1.06, 1.46, "sash") for u in bays]
        + [(u, 0.96, 1.11, 1.63, "sash") for u in bays if u != 7.52]
        + [
            (7.52, 0.36, 1.08, 2.24, "door"),
            (6.66, 0.6, 0.32, 1.85, "fixed"),
            (8.38, 0.6, 0.32, 1.85, "fixed"),
        ],
    )
    for x, a, y in [(9.4, E, -5.42), (-5.59, W, 4.35)]:
        wall(
            x,
            y,
            a,
            9.77,
            6.18,
            [(u, 3.86, 0.94, 1.44, "sash") for u in (2.13, 7.58)]
            + (
                [(1.72, 1.12, 1.24, 1.38, "fixed"), (6.75, 1.17, 1.58, 1.27, "fixed")]
                if a == E
                else []
            ),
        )
        peak(x, y, a, 9.77, 6.18, 4.85, 8.39, 6.27)
    wall(
        9.4,
        4.35,
        N,
        14.99,
        6.18,
        [(u, 3.94, 1.17, 1.29, "sash") for u in (1.92, 5.75, 9.47, 12.84)]
        + [
            (7.3, 0.4, 2.4, 2.15, "fixed"),
            (10.24, 1.1, 1.52, 1.3, "fixed"),
            (12.63, 0.34, 0.95, 2.1, "door"),
        ],
    )
    roof(-5.73, 0, 0, 15.3, [(-7, 3.32), (-5.37, 4.07)])
    shell.box(-5.56, 9.38, -6.88, -5.43, -0.46, 0.31, "wood", "#908272")
    for x in (-5.36, -2.66, 0.37, 3.48, 6.55, 9.16):
        shell.box(x - 0.09, x + 0.09, -6.86, -6.68, 0.31, 3.32, "wood", TRIM)
        if not lod:
            for z in (0.33, 2.98):
                shell.box(x - 0.134, x + 0.134, -6.9, -6.64, z, z + 0.21, "wood", TRIM)
    for j in range(2):
        shell.box(
            0.72,
            3.12,
            -7.27 - j * 0.34,
            -6.89 - j * 0.38,
            -0.42,
            0.21 - j * 0.12,
            "stone",
            "#999590",
        )
    # Two-car wing, separate solar strip and low pool-room gable.
    roof(-12.9, 0, 0, 7.32, [(-4.23, 3.06), (-0.83, 4.71), (3.73, 2.67)])
    bank(-12.35, -3.6, 3.46, 6, 0.485)
    wall(
        -12.7,
        -4,
        0,
        7.11,
        3,
        [(1.85, 0.09, 2.8, 2.34, "garage"), (5.27, 0.09, 2.8, 2.34, "garage")],
    )
    wall(
        -5.59,
        3.51,
        N,
        7.11,
        2.62,
        [(1.41, 0.18, 0.95, 2.12, "door"), (4.86, 1.28, 1.78, 0.91, "fixed")],
    )
    wall(-12.7, 3.51, W, 7.51, 2.6, [(u, 1.22, 1.14, 1, "fixed") for u in (2, 5.45)])
    peak(-12.7, 3.51, W, 7.51, 2.6, 4.34, 4.68, 2.77)
    roof(0, 4.32, E, 5.28, [(-9.58, 3.05), (-6.81, 4.53), (-3.96, 3.03)])
    wall(
        9.38,
        9.38,
        N,
        5.23,
        3,
        [(1.16, 0.78, 1.29, 1.69, "fixed"), (3.69, 0.31, 1.8, 2.2, "fixed")],
    )
    peak(9.38, 9.38, N, 5.23, 3, 2.57, 4.5, 3.1)
    for x, y, a in [(9.38, 4.35, E), (4.15, 9.38, W)]:
        wall(
            x,
            y,
            a,
            5.03,
            3,
            [(1.29, 0.83, 1.53, 1.59, "fixed"), (3.66, 0.83, 1.53, 1.59, "fixed")],
        )
    shell.box(8.59, 9.17, -0.13, 0.65, 7.72, 8.89, "brick", "#8d5540")

    if not lod:
        for a, b in [(-5.36, -2.66), (-2.66, 0.37), (3.48, 6.55), (6.55, 9.16)]:
            for z in (0.46, 1.22):
                shell.box(a + 0.08, b - 0.08, -6.82, -6.71, z, z + 0.079, "wood", TRIM)
            for j in range(1, 15):
                x = a + (b - a) * j / 15
                shell.box(x - 0.023, x + 0.023, -6.79, -6.74, 0.53, 1.23, "wood", TRIM)
    m.add(shell, yaw=-0.25463)
