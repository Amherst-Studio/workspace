"""Offset Cape with paired dormers. Scan sections and aerial roof finish, designed elevations.
See out/research/ma-113559_904836.md for evidence by side.
"""

NAME = "cloud_ma-113559_904836"
IDS = ["ma-113559_904836"]
CLAD = "wall_shingle"
ROOF_SLOT = "roof_asphalt"
BODY, TRIM, ACCENT, ROOF = ["#b6a891", "#eae2d1", "#733832", "#636365"]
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

    def wall(
        x, y, angle, length, height, openings, colour=BODY, material=CLAD, bottom=-1.2
    ):
        """Distance along edge, sill, width, height, joinery. Local exterior is -Y."""
        o = Mesh()

        def bar(u, z, w, h, c=TRIM, d=0.075, mat="wood"):
            o.box(u - w / 2, u + w / 2, -d, 0.012, z, z + h, mat, c, "bd")

        cuts = sorted(
            {
                0,
                length,
                *[u + side * w / 2 for u, z, w, h, k in openings for side in (-1, 1)],
            }
        )
        for l, r in zip(cuts, cuts[1:]):
            assert l >= 0 and r <= length
            base = bottom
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
                bar(u + w / 2 + 0.29, z + 1.52, 0.18, 0.32, "#343435", 0.2, "metal")
                bar(
                    u + w / 2 + 0.29, z + 1.58, 0.13, 0.2, "#ffdfab", 0.215, "lit_glass"
                )
                if z > 0.14:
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
                bar(
                    a,
                    max(bottom, 0),
                    0.116,
                    height - max(bottom, 0) - 0.16,
                    TRIM,
                    0.075,
                )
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

    # The garage loft sits slightly higher than the long house ridge.
    roof(-12.24, 0, 0, 7.77, [(-3.82, 4.31), (-0.55, 7.77), (4.58, 5.57)])
    # Recess between ridges has a shorter shed on the garden side.
    roof(-4.49, 0, 0, 4.31, [(-4.84, 3.34), (-0.76, 7.32), (2.98, 5.64), (4.6, 4.04)])
    for x in (-4.445, -0.206):
        q = [(x, -4.56, 3.44), (x, 4.35, 3.44), (x, 4.35, 5.46), (x, -0.62, 7.54)]
        shell.poly(q if x < -1 else q[::-1], CLAD, BODY)
    roof(-0.21, 0, 0, 11.71, [(-4.91, 3.28), (-0.69, 7.57), (4.6, 5.39)])
    # Broad central dormer between the loft and array.
    wall(
        -3.83,
        -3.91,
        0,
        3.26,
        5.83,
        [(0.94, 4.55, 0.9, 1.04, "sash"), (2.32, 4.55, 0.9, 1.04, "sash")],
        bottom=4.25,
    )
    roof(-3.93, 0, 0, 3.46, [(-4.08, 5.89), (-1, 7.18)])
    for a in (-3.83, -0.57):
        q = [(a, -3.91, 4.24), (a, -1, 7.12), (a, -3.91, 5.88)]
        shell.poly(q if a > -1 else q[::-1], CLAD, BODY)
    bank(0.12, -3.72, 4.59, 9, 1.0166)
    wall(
        -12.03,
        -3.54,
        0,
        7.57,
        4.39,
        [(1.94, 0.11, 2.86, 2.54, "garage"), (5.47, 0.11, 2.86, 2.54, "garage")],
    )
    wall(
        -12.03,
        4.35,
        W,
        7.89,
        4.37,
        [
            (1.34, 1.42, 1.13, 1.17, "fixed"),
            (5.23, 1.42, 1.13, 1.17, "fixed"),
            (3.07, 2.99, 0.91, 0.93, "sash"),
        ],
    )
    shell.poly(
        [
            (-12.03, 4.35, 4.37),
            (-12.03, -3.54, 4.37),
            (-12.03, -0.55, 7.69),
            (-12.03, 4.35, 5.58),
        ],
        CLAD,
        BODY,
    )
    wall(
        -4.46,
        4.35,
        N,
        7.57,
        5.53,
        [
            (1.44, 0.29, 1, 2.11, "door"),
            (4.65, 1.14, 1.55, 1.14, "fixed"),
            (2.12, 3.47, 1.17, 1.52, "sash"),
            (5.46, 3.47, 1.17, 1.52, "sash"),
        ],
    )
    for cx in (-10, -6.63):
        wall(
            cx - 0.78,
            -3.48,
            0,
            1.56,
            6.03,
            [(0.78, 4.74, 0.89, 1.08, "sash")],
            TRIM,
            "clapboard",
            bottom=4.41,
        )
        roof(0, -3.67, E, 2.11, [(-cx - 0.9, 5.97), (-cx, 6.68), (-cx + 0.9, 5.97)])
        peak(cx - 0.78, -3.48, 0, 1.56, 6.03, 0.78, 6.65, 6.06)
        for side in (-1, 1):
            x = cx + side * 0.78
            p = [(x, -3.48, 4.47), (x, -1.94, 6.07), (x, -3.48, 6.07)]
            shell.poly(p if side > 0 else p[::-1], CLAD, BODY)
    # Street vestibule projects beyond the main eave.
    wall(
        -4.46,
        -4.56,
        0,
        9.61,
        3.44,
        [
            (1.16, 0.87, 1.14, 1.56, "sash"),
            (4.25, 0.77, 2.08, 1.75, "fixed"),
            (7.31, 0.87, 1.14, 1.56, "sash"),
        ],
    )
    wall(7.71, -4.56, 0, 3.56, 3.44, [(1.78, 0.87, 1.45, 1.56, "sash")])
    wall(
        5.15,
        -5.79,
        0,
        2.56,
        3.46,
        [(1.28, 0.41, 1.02, 2.22, "door")],
        TRIM,
        "clapboard",
    )
    for x, y, a in [(5.15, -4.56, W), (7.71, -5.79, E)]:
        wall(x, y, a, 1.23, 3.46, [(0.62, 1.15, 0.53, 1.11, "fixed")])
    roof(0, -5.96, E, 2.5, [(-7.91, 3.41), (-6.43, 4.43), (-4.95, 3.41)])
    peak(5.15, -5.79, 0, 2.56, 3.46, 1.28, 4.41, 3.53)
    wall(-4.46, -3.54, W, 1.02, 3.36, [])
    wall(
        11.27,
        -4.56,
        E,
        8.91,
        3.41,
        [(u, 0.96, 1.12, 1.51, "sash") for u in (1.68, 4.09, 7.15)],
    )
    shell.poly(
        [
            (11.27, -4.56, 3.41),
            (11.27, 4.35, 3.41),
            (11.27, 4.35, 5.43),
            (11.27, -0.69, 7.52),
        ],
        CLAD,
        BODY,
    )
    for u in (-1.58, 0.43):
        o = Mesh()
        rect(o, 0, -0.02, 4.08, 1, 1.58, "#324453", "glass")
        for v in (-0.53, 0, 0.53):
            o.box(v - 0.035, v + 0.035, -0.09, 0.01, 4, 5.71, "wood", TRIM)
        for z in (3.98, 4.81, 5.65):
            o.box(-0.62, 0.62, -0.12, 0.02, z, z + 0.087, "wood", TRIM)
        shell.add(o, (11.27, u, 0), E)
    wall(
        11.27,
        4.35,
        N,
        11.46,
        5.37,
        [(u, 3.39, 1.12, 1.41, "sash") for u in (1.68, 4.71, 8.25, 10.46)]
        + [
            (2, 0.81, 1.61, 1.71, "fixed"),
            (5.77, 0.36, 2.65, 2.12, "fixed"),
            (9.42, 1.12, 1.48, 1.32, "fixed"),
        ],
    )

    wall(
        -0.19,
        4.35,
        N,
        4.27,
        4.24,
        [(1.24, 0.31, 1, 2.12, "door"), (3.1, 1.32, 1.16, 1.16, "fixed")],
    )
    # Moulded entry casing below the little projecting gable.
    for x in (5.73, 7.13):
        shell.box(x - 0.08, x + 0.08, -5.93, -5.81, 0.36, 2.84, "wood", TRIM)
    shell.box(5.51, 7.35, -6, -5.81, 2.83, 2.98, "wood", TRIM)
    m.add(shell, yaw=-0.59811)
