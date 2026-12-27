"""nashua pool. USGS profiles, designed elevations. See out/research/ma-111786_899967.md."""

from math import pi
from mesh import Mesh

IDS = ["ma-111786_899967"]
NAME = "nashua_pool"
skin, wall, accent, roof, panes = "clapboard", "#dacba9", "#354b42", "#595653", 3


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

    span(-0.2, 10.2, [(-3.92, 4.48), (3.28, 8.49), (7.5, 5.75)])
    # Broad rear shed dormer
    span(-0.22, 10.18, [(-4.22, 6.02), (-0.55, 7.04)], base=-2.48)
    span(-2.45, -0.2, [(-4.17, 4.35), (3.02, 8.35)])
    span(-6.7, -2.45, [(-5.2, 3.79), (-1.4, 5.76), (3, 3.24)])
    span(-6.6, 3.07, [(-11.5, 3.34), (-7.8, 5.79), (-4.95, 3.82)], True, base=-2.51)
    span(-3.7, 0.8, [(-7.3, 3.7), (-4.2, 4.36)])
    for x in (1, 3, 5, 7, 9):
        opening(x, 7.5, N, 3.64, 0.91, 1.36, "shutters")
        if x != 5:
            opening(x, 7.5, N, 1.03, 0.97, 1.48, "shutters")
    opening(5, 7.5, N, 0.37, 1.04, 2.13, "entry")
    box(3.93, 6.07, 7.46, 8.61, -1, 0.31, "stone", "#998f83")
    box(3.78, 6.22, 8.61, 8.97, -1, 0.15, "stone", "#a89e92")
    box(3.81, 6.19, 7.48, 8.62, 2.72, 2.9, "wood", trim)
    for x in (4, 6):
        box(x - 0.08, x + 0.08, 8.31, 8.47, 0.31, 2.72, "wood", trim)
    opening(-8.37, 3.07, N, 0.65, 4.74, 2.22, "bay")
    opening(-3.88, 3, N, 1.39, 1.43, 1)
    opening(-1.33, 3.02, N, 1.36, 1.1, 1.15)
    opening(-1.33, 3.02, N, 4.12, 1.1, 1.29)
    opening(-1.33, 3.02, N, 6.57, 0.58, 0.66)
    for y in (-5, -2, 1):
        opening(-11.5, y, W, 1.47)
    for y in (-2, 0.25, 5.46):
        for z in (0.98, 3.32):
            opening(10.2, y, E, z)
    box(10.16, 10.89, 2.66, 3.64, -1.5, 9.62, "brick", "#975c47")
    for x in (2, 4.1, 6.6, 8.55):
        for z in (0.95, 3.55):
            opening(x, -4.22, S, z, 1.18)
    opening(-1.45, -7.3, S, 0.8, 3.28, 1.64)
    opening(-5.5, -5.2, S, 1.32, 2.5)
    opening(-9.5, -6.6, S, 1.23, 1.62)
    opening(-8.3, -6.6, S, 3.73, 0.67, 0.79)
    box(-4.61, -3.87, -2.44, -1.7, 4, 7.36, "brick", "#985b46")
    opening(-0.2, 5.21, W, 1.22, 1.42, 1.39)
    opening(-0.2, 5.21, W, 3.74, 1.42, 1.28)
    opening(-2.45, 1.4, W, 5.4, 0.81, 0.98)
    for x in (0.04, 9.96):
        box(x - 0.08, x + 0.08, 7.5, 7.57, -0.1, 5.59, "wood", trim)
    m.add(h, yaw=0.121)
