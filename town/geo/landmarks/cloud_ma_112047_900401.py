"""mill cross. USGS profiles, designed elevations. See out/research/ma-112047_900401.md."""

from math import pi
from mesh import Mesh

IDS = ["ma-112047_900401"]
NAME = "mill_cross"
skin, wall, accent, roof, panes = "clapboard", "#d9d8c2", "#385263", "#777877", 3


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
                bar(-0.02, 0.02, 1.09, 1.92, 0.14)
                bar(-0.34, 0.34, 1.48, 1.52)
                for s in (-0.36, 0.04):
                    bar(s, s + 0.32, 0.17, 0.89, 0.11, accent)
                bar(0.34, 0.4, 0.94, 1.06, 0.18, "#c29e62", "metal")
                bar(-0.86, -0.7, 1.51, 1.88, 0.18, "#393734", "metal")
                bar(-0.84, -0.72, 1.57, 1.81, 0.2, "#ffdeb0", "lit_glass")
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

    span(-5.2, 4.6, [(-3.5, 5.61), (-0.43, 7.21), (5.1, 4.52)], True)
    span(-1, 4.6, [(-6, 4.18), (-3.5, 5.61)], True)
    span(-3.68, 5.14, [(-2.81, 5.73), (-1.05, 6.58), (0.64, 5.7)], base=4.55)
    box(-0.37, 0.33, -2.99, -2.32, 5, 8.17, "brick", "#985c48")
    box(-0.46, 0.42, -3.08, -2.23, 8.17, 8.32, "stone", "#baa992")
    opening(-1.61, -5.2, S, 0.47, 1, 2.12, "entry")
    box(-2.68, -0.59, -6.17, -5.19, -0.8, 0.41, "brick", "#9f5843")
    for i in range(2):
        box(
            -2.59,
            -0.62,
            -6.5 - i * 0.33,
            -6.17 - i * 0.33,
            -0.5,
            0.27 - i * 0.14,
            "stone",
            "#999385",
        )
    box(-2.59, -0.62, -6.27, -5.18, 2.78, 2.97, "wood", trim)
    for x in (-2.53, -0.76):
        box(x - 0.068, x + 0.068, -6.13, -6, 0.7, 2.78, "wood", trim)
        box(x - 0.11, x + 0.11, -6.17, -5.96, 0.42, 0.7, "wood", trim)
    opening(2.22, -5.2, S, 0.94, 3.14, 1.61)
    for x in (-1.22, 2.22):
        opening(x, -5.2, S, 3.58, 1, 1.28, "shutters")
    for x in (-4.53, -1.96, 0.61, 3.31):
        opening(x, 4.6, N, 1.1, 1.23, 1.24)
    for x in (-0.92, 1.79):
        opening(x, 4.6, N, 3.62, 1.08, 1.24)
    for x, f in [(-3.68, W), (5.14, E)]:
        opening(x, -1.05, f, 5.59, 1.02, 0.48)
    for y in (-3.66, -1.07, 1.75, 3.42):
        opening(5.1, y, E, 0.97, 1.16, 1.36)
    opening(-3.5, -3.14, W, 1.12, 1.47, 1.16)
    for y in (0.1, 1.81, 3.5):
        opening(-6, y, W, 1.14, 1.32, 1.25)
    opening(-4.74, -1, S, 1.14, 1.41, 1.25)
    for x in (-3.41, 4.99):
        box(x - 0.07, x + 0.07, -5.29, -5.2, -0.1, 4.46, "wood", trim)
    m.add(h, yaw=0.324)
