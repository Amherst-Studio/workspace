"""pine carriage. USGS profiles, designed elevations. See out/research/ma-111614_899928.md."""

from math import pi
from mesh import Mesh

IDS = ["ma-111614_899928"]
NAME = "pine_carriage"
skin, wall, accent, roof, panes = "board_batten", "#9d5540", "#42433e", "#555450", 4


def build(b, lod, m, pieces):
    h = Mesh()
    box = h.box
    trim = "#f1ead6"
    glass = "#344855"
    S, E, N, W = 0, pi / 2, pi, -pi / 2

    def span(l, r, profile, turn=False, base=-2.6):
        # Cross section in survey axes. The turned section runs north.
        g = Mesh()
        if turn:
            profile = [(-x, z) for x, z in reversed(profile)]
        g.extrude(
            [(profile[0][0], base), *profile, (profile[-1][0], base)], l, r, skin, wall
        )
        for (a, z), (c, t) in zip(profile, profile[1:]):
            pitch = (t - z) / (c - a)
            u = a - (0.22 if a == profile[0][0] else 0)
            v = c + (0.22 if c == profile[-1][0] else 0)
            low = z + (u - a) * pitch
            high = t + (v - c) * pitch
            g.extrude(
                [(u, low - 0.06), (v, high - 0.06), (v, high + 0.08), (u, low + 0.08)],
                l - 0.18,
                r + 0.18,
                "paint",
                trim,
            )
            g.poly(
                [
                    (l - 0.2, u, low + 0.095),
                    (r + 0.2, u, low + 0.095),
                    (r + 0.2, v, high + 0.095),
                    (l - 0.2, v, high + 0.095),
                ],
                "roof_asphalt",
                roof,
            )
        h.add(g, yaw=E if turn else S)

    def opening(x, y, face, z, w=1, d=1.28, kind="sash"):
        g = Mesh()
        a = w / 2
        door = kind == "entry"
        bay = kind == "bay"

        def bar(l, r, b, t, depth=0.13, color=trim, slot="paint"):
            back = 0.005 if depth == 0.06 else (-0.06 if depth <= 0.08 else -0.075)
            g.box(l, r, -depth, back, b, t, slot, color, skip="b")

        bar(-a - 0.08, a + 0.08, -0.065, d + 0.085, 0.06)
        bar(
            -a,
            a,
            0,
            d,
            0.075,
            accent if door or bay else glass,
            "wood" if door or bay else "glass",
        )
        if not lod:
            for s in (-a - 0.07, a):
                bar(s, s + 0.07, 0, d, 0.141)
            bar(-a - 0.12, a + 0.12, -0.09, 0, 0.19)
            bar(-a - 0.12, a + 0.12, d, d + 0.1, 0.16)
            if door:
                bar(-0.35, 0.35, 1.08, 1.93, 0.09, glass, "glass")
                bar(-0.33, 0.33, 1.72, 1.75, 0.14)
                bar(-0.34, 0.34, 1.48, 1.52)
                for s in (-0.36, 0.04):
                    bar(s, s + 0.32, 0.17, 0.89, 0.11, accent)
                bar(0.34, 0.4, 0.94, 1.06, 0.18, "#c29e62", "metal")
                bar(-0.86, -0.7, 1.51, 1.88, 0.18, "#393734", "metal")
                bar(-0.84, -0.72, 1.57, 1.81, 0.2, "#ffdeb0", "lit_glass")
            elif bay:
                for i in range(1, 5):
                    bar(-a, a, i * d / 5, i * d / 5 + 0.03, 0.1)
                for i in range(4):
                    s = -a + 0.12 + i * w / 4
                    bar(s, s + w / 4 - 0.24, d - 0.42, d - 0.16, 0.11, glass, "glass")
            else:
                bar(-a, a, d * 0.49, d * 0.49 + 0.05, 0.146)
                for i in range(1, panes):
                    s = -a + w * i / panes
                    bar(s - 0.018, s + 0.018, 0.012, d - 0.012, 0.11)
                if kind == "shutters":
                    for s in (-a - 0.4, a + 0.1):
                        bar(s, s + 0.3, 0, d, 0.09, accent)
                        for j in range(1, 10):
                            bar(
                                s + 0.01,
                                s + 0.29,
                                j * d / 10,
                                j * d / 10 + 0.026,
                                0.12,
                                accent,
                            )
        h.add(g, (x, y, z), face)

    span(-6.85, -5.5, [(-3.2, 4.31), (-0.1, 6.69), (4.1, 3.47)])
    span(-5.5, 3.08, [(-4.3, 3.47), (-0.1, 6.69), (4.1, 3.47)])
    span(-3.2, 4.1, [(-8.3, 2.58), (-6.85, 3.41)], True)
    span(3.08, 8, [(-4.3, 3.61), (4.1, 2.52)])
    box(-4.58, -3.89, 2.66, 3.34, 3, 6.33, "brick", "#904e39")
    box(-0.51, 0.45, -0.66, 0.35, 6, 7.42, "wood", trim)
    for j in range(5):
        box(-0.44, 0.38, -0.72, -0.65, 6.81 + j * 0.1, 6.86 + j * 0.1, "metal", accent)
    box(-0.62, 0.56, -0.79, 0.46, 7.42, 7.58, "metal", accent)
    for x in (-3.6, -0.27):
        opening(x, -4.3, S, 0.17, 2.83, 2.56, "bay")
    opening(2.14, -4.3, S, 0.19, 1.04, 2.16, "entry")
    box(1.61, 3.24, -5.04, -4.28, -0.5, 0.12, "stone", "#958e86")
    box(1.39, 3.44, -5.09, -4.27, 2.61, 2.76, "metal", accent)
    for x in (5.14, 6.88):
        opening(x, -4.3, S, 0.85, 1.27, 1.56)
    opening(-6.88, -3.2, S, 1.28, 1.52, 0.75)
    for y in (-2.48, -0.41, 1.66):
        opening(8, y, E, 1.04, 1.26, 1.07)
    for y in (-1.68, 2.04):
        opening(-8.3, y, W, 1.26, 1.57, 0.91)
    for x, f in [(-6.85, W), (3.08, E)]:
        opening(x, 0, f, 3.94, 1.49, 1.33)
    for x in (-6.79, -3.34, -0.82, 1.7, 5.97):
        opening(x, 4.1, N, 1.31, 1.73, 0.89)
    for x0, n in [(-5.33, 4), (-0.23, 3)]:
        for j in range(n):
            x = x0 + j * 1.07
            h.poly(
                [
                    (x, -3.95, 3.94),
                    (x + 1.02, -3.95, 3.94),
                    (x + 1.02, -0.88, 6.29),
                    (x, -0.88, 6.29),
                ],
                "metal",
                "#27374a",
            )
    for x in (-5.34, -1.94, 1.4):
        box(x - 0.062, x + 0.062, -4.43, -4.3, 0, 3.27, "wood", trim)
    m.add(h, yaw=0.338)
