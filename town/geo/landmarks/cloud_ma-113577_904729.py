"""Road fork carriage barn. Scan sections and aerial roof finish, designed elevations.
See out/research/ma-113577_904729.md for evidence by side.
"""

NAME = "cloud_ma-113577_904729"
IDS = ["ma-113577_904729"]
CLAD = "board_batten"
ROOF_SLOT = "roof_seam"
BODY, TRIM, ACCENT, ROOF = ["#758074", "#e1dac4", "#414f48", "#e2e2da"]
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
            elif k in ("slide", "cross", "plank"):
                for side in (-1, 1):
                    hanger = u + side * w * 0.35
                    bar(hanger, z + h - 0.225, 0.092, 0.51, "#302e27", 0.18, "metal")
                    o.tube(
                        (hanger, -0.19, z + h + 0.26),
                        (hanger, -0.23, z + h + 0.26),
                        0.093,
                        n=10,
                        slot="metal",
                        color="#494a43",
                    )
                    for level in (0.28, h - 0.39):
                        bar(
                            u + side * (w / 2 - 0.22),
                            z + level,
                            0.37,
                            0.067,
                            "#302e27",
                            0.142,
                            "metal",
                        )
                bar(u, z + h + 0.21, w * 1.45, 0.089, "#373738", 0.16, "metal")
                bar(u, z, 0.075, h, TRIM, 0.065)
                for side in (-1, 1):
                    for j in range(1, int(w / 0.42)):
                        bar(
                            u + side * j * 0.21,
                            z + 0.08,
                            0.022,
                            h - 0.16,
                            "#473b33",
                            0.016,
                        )
                    bar(
                        u + side * 0.124,
                        z + 1.02,
                        0.051,
                        0.34,
                        "#222122",
                        0.16,
                        "metal",
                    )
                    if k != "plank":
                        for t in [1, -1] if k == "cross" else [1]:
                            o.tube(
                                (
                                    u + side * 0.05,
                                    -0.094,
                                    z + h / 2 - t * (h / 2 - 0.12),
                                ),
                                (
                                    u + side * (w / 2 - 0.08),
                                    -0.094,
                                    z + h / 2 + t * (h / 2 - 0.12),
                                ),
                                0.062,
                                n=4,
                                slot="wood",
                                color=TRIM,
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

    RIB = "#59655b"
    clear = {
        1: [(-5, 3.4), (1, 3.4), (6.6, 1.04)],
        -1: [(v, 1.42) for v in (-7, -2.4, 2.4, 7)],
    }
    wall(
        -5.23,
        -9.93,
        0,
        10.46,
        4.36,
        [
            (5.23, 0.11, 4.36, 3.84, "cross"),
            (1.54, 1.26, 1.1, 1.48, "sash"),
            (8.92, 1.26, 1.1, 1.48, "sash"),
        ],
    )
    wall(
        5.23,
        9.93,
        N,
        10.46,
        4.36,
        [
            (2.26, 2.35, 1.5, 1.05, "fixed"),
            (5.23, 0.12, 1.66, 2.35, "plank"),
            (8.2, 2.35, 1.5, 1.05, "fixed"),
        ],
    )
    wall(
        5.23,
        -9.93,
        E,
        19.86,
        4.36,
        [
            (4.93, 0.09, 3.4, 3.04, "garage"),
            (10.93, 0.09, 3.4, 3.04, "garage"),
            (16.53, 0.16, 1.04, 2.12, "door"),
        ],
    )
    wall(
        -5.23,
        9.93,
        W,
        19.86,
        4.36,
        [(9.93 - v, 1.64, 1.42, 1.46, "sash") for v, w in clear[-1]],
    )
    for side in (-1, 1):
        o = Mesh()
        rect(o, 0, -0.018, 4.84, 1.32, 1.31, "#293b41", "glass")
        for x in (-0.69, 0, 0.69):
            o.box(x - 0.042, x + 0.042, -0.103, 0.01, 4.78, 6.21, "wood", TRIM)
        for z in (4.76, 5.46, 6.15):
            o.box(-0.76, 0.76, -0.12, 0.02, z, z + 0.074, "wood", TRIM)
        shell.add(o, (0, side * 9.93, 0), 0 if side < 0 else N)

    # Long folded sheets run down both planes from the measured ridge.
    width, half, ridge, eave, axis = 5.23, 9.93, 7.96, 4.5, -0.13
    roof(
        0,
        -half - 0.18,
        E,
        2 * half + 0.36,
        [(-width - 0.17, eave), (-axis, ridge), (width + 0.17, eave)],
    )
    for a, b, t, apex in [
        (-width, -half, 0, width + axis),
        (width, half, N, width - axis),
    ]:
        peak(a, b, t, width * 2, eave - 0.14, apex, ridge - 0.04, eave + 0.08)
    if not lod:
        for j in range(1, int(half * 2 / 0.79)):
            y = -half + j * 0.79
            for side in (-1, 1):
                shell.tube(
                    (axis, y, ridge),
                    (side * (width + 0.17), y, eave),
                    0.024,
                    n=4,
                    slot="metal",
                    color="#989b99",
                )
        for side in (-1, 1):
            for j in range(1, int(2 * half / 0.48)):
                y = -half + j * 0.48
                if any(abs(y - c) < w / 2 + 0.13 for c, w in clear[side]):
                    continue
                x = side * (width + 0.024)
                shell.box(
                    x - 0.029,
                    x + 0.029,
                    y - 0.034,
                    y + 0.034,
                    0.14,
                    eave - 0.32,
                    "wood",
                    RIB,
                    "du",
                )

    m.add(shell, yaw=-0.18054)
