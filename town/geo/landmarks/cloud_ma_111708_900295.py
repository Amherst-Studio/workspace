"""russell twin. USGS profiles, designed elevations. See out/research/ma-111708_900295.md."""

from math import pi
from mesh import Mesh

IDS = ["ma-111708_900295"]
NAME = "russell_twin"
skin, wall, accent, roof, panes = "wall_shingle", "#b49b7a", "#375057", "#423e39", 3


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
                bar(-0.73, -0.57, 1.51, 1.88, 0.18, "#393734", "metal")
                bar(-0.71, -0.59, 1.57, 1.81, 0.2, "#ffdeb0", "lit_glass")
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

    span(-3.89, 6, [(-4.1, 2.67), (-0.64, 5.59), (4.1, 2.6)], True)
    span(-4.1, 4.1, [(-6, 2.87), (-3.89, 3.31)])
    for y in (-1.78, 2.38):
        span(-3.44, 2.09, [(y - 1.18, 4.86), (y, 5.55), (y + 1.18, 4.86)], base=2.91)
        for x, f in [(-3.44, W), (1.66, E)]:
            opening(x, y, f, 4.25, 1.33, 0.62)
    box(-0.62, -0.05, 0.56, 1.16, 4.4, 6.03, "brick", "#864936")
    opening(-2.59, -6, S, 0.12, 1.04, 2.08, "entry")
    opening(0.98, -6, S, 0.94, 3.91, 1.21)
    box(-3.47, -1.68, -6.89, -5.98, -0.65, 0.05, "concrete", "#a39c92")
    for x in (-3.43, -1.77):
        box(x - 0.06, x + 0.06, -6.79, -6.67, 0.05, 2.52, "wood", trim)
    box(-3.57, -1.57, -6.99, -5.96, 2.52, 2.66, "metal", accent)
    opening(-0.18, -3.89, S, 3.74, 0.87, 0.86)
    for y in (-4.99, -2.71, 0.7, 4.45):
        opening(-4.1, y, W, 0.94, 1.16, 1.19)
    for y in (-4.64, -1.26, 2.22, 4.47):
        opening(4.1, y, E, 1.19, 1.31, 0.84)
    opening(1.96, 6, N, 0.28, 1, 2.05, "entry")
    box(1.19, 2.72, 6, 6.63, -0.55, 0.21, "concrete", "#aba59d")
    opening(-1.81, 6, N, 1.11, 1.89, 0.95)
    opening(-0.18, 6, N, 3.32, 1.2, 1.32)
    for x in (-3.93, 3.93):
        box(x - 0.06, x + 0.06, -6.1, -6, 0, 2.76, "wood", trim)
    m.add(h, yaw=0.337)
