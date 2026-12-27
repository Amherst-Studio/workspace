"""nashua solar. USGS profiles, designed elevations. See out/research/ma-111818_899972.md."""

from math import pi
from mesh import Mesh

IDS = ["ma-111818_899972"]
NAME = "nashua_solar"
skin, wall, accent, roof, panes = "clapboard", "#94a6af", "#673532", "#626364", 2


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
                bar(-1.25, -1.09, 1.51, 1.88, 0.18, "#393734", "metal")
                bar(-1.23, -1.11, 1.57, 1.81, 0.2, "#ffdeb0", "lit_glass")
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

    span(-11.8, -1.35, [(-3.8, 5.99), (0.84, 7.23), (4.8, 5.86)])
    span(-1.35, 3.4, [(-4.1, 3.19), (0.26, 5.68), (4.8, 3.44)])
    span(3.4, 10.7, [(-4.1, 3.2), (0.26, 5.68), (6.1, 2.94)])
    span(-1.6, 4, [(-7.9, 3.02), (-4.1, 3.65)])
    box(-2.7, -1.85, 0.49, 1.35, 5, 8.24, "brick", "#85513d")
    for x in (-10.38, -7.83, -5.29, -2.8):
        opening(x, 4.8, N, 3.58, 1.39, 1.22)
        opening(x, -3.8, S, 3.55, 1.42)
        opening(x, -3.8, S, 0.84, 1.69, 1.55)
    for x in (-10.35, -8.48, -4.75, -2.88):
        opening(x, 4.8, N, 0.99, 1.37, 1.57)
    opening(-6.6, 4.8, N, 0.29, 1, 2.16, "entry")
    for x in (-7.4, -5.8):
        opening(x, 4.8, N, 0.55, 0.28, 1.78)
    box(-7.83, -5.37, 4.8, 5.86, -1, 0.21, "concrete", "#aaa298")
    box(-7.87, -5.33, 4.79, 5.27, 2.59, 2.78, "metal", accent)
    opening(1, 4.8, N, 1, 3.2, 1.34)
    for x in (5.32, 8.79):
        opening(x, 6.1, N, 0.17, 2.92, 2.36, "bay")
    for y in (-2.3, 1.1, 4.3):
        opening(10.7, y, E, 1.32, 1.43, 0.82)
    for y in (-2.31, 2.95):
        for z in (0.96, 3.6):
            opening(-11.8, y, W, z, 1.29)
    opening(-11.8, 0.4, W, 5.71, 0.6, 0.65)
    for x in (5.99, 8.64):
        opening(x, -4.1, S, 1.24, 1.67, 0.99)
    for x in (-0.52, 1.2, 2.92):
        opening(x, -7.9, S, 0.64, 1.46, 1.87)
    for x in (-10.5, -7.93, -4.4):
        opening(x, -3.8, S, -1.29, 1.56, 0.86)
    opening(1.2, -7.9, S, -2, 1, 2.02, "entry")
    for x0, count, z0, pitch in [(-11.32, 8, 6.39, 0.267), (-0.97, 9, 3.89, 0.571)]:
        for j in range(count):
            x = x0 + 1.16 * j
            for y in (-3.35, -1.78):
                z = z0 + (y + 3.35) * pitch
                h.poly(
                    [
                        (x, y, z),
                        (x + 1.11, y, z),
                        (x + 1.11, y + 1.5, z + 1.5 * pitch),
                        (x, y + 1.5, z + 1.5 * pitch),
                    ],
                    "metal",
                    "#243449",
                )
    for x in (-11.59, -1.57):
        box(x - 0.065, x + 0.065, 4.8, 4.94, -0.16, 5.75, "metal", trim)
    box(-11.8, -1.35, 4.8, 4.89, 2.91, 3.03, "wood", trim)
    m.add(h, yaw=0.148)
