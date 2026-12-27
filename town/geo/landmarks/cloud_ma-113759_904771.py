"""Ridge-and-ell farmhouse. Scan sections and aerial roof finish, designed elevations.
See out/research/ma-113759_904771.md for evidence by side.
"""

NAME = "cloud_ma-113759_904771"
IDS = ["ma-113759_904771"]
CLAD = "clapboard"
ROOF_SLOT = "roof_asphalt"
BODY, TRIM, ACCENT, ROOF = ["#e0d8c2", "#f7f1de", "#345049", "#606366"]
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
        if not lod:
            for a in (0.058, length - 0.058):
                if length == 8.56:
                    continue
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

    # Front ridge crosses the upper ell. Low sheds flank its back pitch.
    roof(-7, 0, 0, 12.59, [(1.95, 3.19), (6.17, 6.73), (9.73, 3.81)])
    roof(0, -2.41, E, 8.62, [(-5.56, 5.14), (-0.48, 6.68), (3.42, 4.64)])
    roof(0, -11.49, E, 9.18, [(-5.58, 2.76), (-0.6, 5.09), (3.42, 2.86)])
    roof(0, -1.21, E, 4.16, [(3.21, 3.86), (7.01, 2.91)])
    wall(
        5.35,
        9.53,
        N,
        12.16,
        3.85,
        [(u, 0.89, 1.04, 1.76, "sash") for u in (1.25, 3.5, 8.65, 10.9)]
        + [(6.08, 0.42, 1.12, 2.22, "door")],
    )
    # Broad pilasters and a transom under the road cornice.
    for x in (-1.49, 0.03):
        shell.box(x - 0.11, x + 0.11, 9.54, 9.74, 0.37, 2.97, "wood", TRIM)
    shell.box(-1.37, -0.09, 9.55, 9.6, 2.72, 3.01, "glass", "#36484c")
    for j in range(5):
        x = -1.356 + 0.315 * j
        shell.box(x - 0.016, x + 0.016, 9.59, 9.65, 2.7, 3.03, "wood", TRIM)
    shell.box(-1.76, 0.3, 9.54, 9.86, 3.01, 3.17, "wood", TRIM)
    if not lod:
        for u in (1.25, 3.5, 8.65, 10.9):
            for side in (-1, 1):
                x = 5.35 - u + side * 0.867
                shell.box(x - 0.222, x + 0.222, 9.54, 9.61, 0.85, 2.68, "wood", ACCENT)
                for z in (1, 1.79, 2.47):
                    shell.box(
                        x - 0.214,
                        x + 0.214,
                        9.615,
                        9.65,
                        z,
                        z + 0.077,
                        "wood",
                        "#24392f",
                    )
    for x, y, a in [(-6.81, 9.53, W), (5.35, 2.14, E)]:
        wall(
            x,
            y,
            a,
            7.39,
            3.21,
            [(1.78, 0.85, 1.06, 1.68, "sash"), (5.43, 0.85, 1.06, 1.68, "sash")],
        )
        cheek = [
            (x, 9.53, 3.21),
            (x, 2.14, 3.21),
            (x, 2.14, 3.31),
            (x, 6.17, 6.68),
            (x, 9.53, 3.93),
        ]
        shell.poly(cheek if a == W else cheek[::-1], CLAD, BODY)
        o = Mesh()
        u = 3.36 if a == W else 4.03
        rect(o, u, -0.014, 3.81, 0.98, 1.45, "#344851", "glass")
        for t in (-0.52, 0, 0.52):
            o.box(u + t - 0.032, u + t + 0.032, -0.078, 0.01, 3.75, 5.31, "wood", TRIM)
        for z in (3.71, 4.5, 5.23):
            o.box(u - 0.62, u + 0.62, -0.105, 0.02, z, z + 0.084, "wood", TRIM)
        shell.add(o, (x, y, 0), a)
    wall(-6.81, 2.14, W, 3.16, 2.88, [(1.58, 0.34, 0.98, 2.12, "door")])
    wall(-6.81, -1.02, 0, 3.6, 2.89, [(1.8, 1, 1.29, 1.31, "fixed")])
    wall(-3.21, 2.14, W, 4.46, 4.63, [(3.71, 2.8, 0.73, 1.14, "sash")])
    wall(
        5.35,
        -2.32,
        E,
        4.46,
        5.16,
        [
            (1.1, 0.91, 0.94, 1.52, "sash"),
            (3.28, 1, 1.14, 1.49, "sash"),
            (2.13, 3.31, 1.19, 1.21, "fixed"),
        ],
    )
    wall(-3.21, -2.32, 0, 8.56, 4.63, [])
    shell.poly(
        [
            (-3.21, -2.32, 4.63),
            (5.35, -2.32, 4.63),
            (5.35, -2.32, 5.16),
            (0.48, -2.32, 6.66),
            (-3.21, -2.32, 4.71),
        ],
        CLAD,
        BODY,
    )
    shell.poly(
        [
            (-6.81, -1.02, 2.89),
            (-3.21, -1.02, 2.89),
            (-3.21, -1.02, 3.81),
            (-6.81, -1.02, 2.94),
        ],
        CLAD,
        BODY,
    )
    wall(
        -3.21,
        -2.32,
        W,
        8.97,
        2.87,
        [
            (1.43, 1, 0.89, 1.28, "sash"),
            (3.64, 0.21, 1, 2.05, "door"),
            (6.93, 1.14, 1.43, 1.04, "fixed"),
        ],
    )
    wall(
        5.35,
        -11.29,
        E,
        8.97,
        2.76,
        [(u, 1.14, 1.08, 1.12, "fixed") for u in (1.66, 4.17, 7.23)],
    )
    wall(
        -3.21,
        -11.29,
        0,
        8.56,
        2.79,
        [
            (1.22, 1.13, 0.93, 1.15, "sash"),
            (3.73, 0.2, 1.26, 2.11, "door"),
            (6.65, 1.09, 1.55, 1.18, "fixed"),
        ],
    )
    peak(-3.21, -11.29, 0, 8.56, 2.79, 3.81, 5.03, 2.85)
    for x, y, z in [(2.83, 4.4, 7.32), (-1.22, -6.1, 6.23)]:
        shell.box(
            x - 0.32, x + 0.32, y - 0.37, y + 0.37, z - 2.4, z, "brick", "#965946"
        )
        shell.box(
            x - 0.38, x + 0.38, y - 0.43, y + 0.43, z, z + 0.13, "stone", "#ad9883"
        )

    if not lod:
        for j in range(8):
            shell.box(
                0.04,
                1.15,
                -11.41,
                -11.27,
                3.27 + j * 0.11,
                3.32 + j * 0.11,
                "wood",
                ACCENT,
            )
        for x in (-1.49, 0.03):
            for z in (0.42, 2.77):
                shell.box(x - 0.144, x + 0.144, 9.52, 9.79, z, z + 0.17, "wood", TRIM)
    m.add(shell, yaw=0.09218)
