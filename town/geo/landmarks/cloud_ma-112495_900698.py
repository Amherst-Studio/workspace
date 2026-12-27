"""Stepped shop. Survey profile, designed elevations. See out/research/ma-112495_900698.md."""

from math import radians
from mesh import Mesh

NAME = "cloud_ma-112495_900698"
IDS = ["ma-112495_900698"]


def build(b, lod, m, pieces):
    body = Mesh()

    def face(x, y, angle):
        plane = Mesh()

        def slab(u, w, z, h, d, color, slot="paint", start=-0.01):
            plane.box(
                u - w / 2,
                u + w / 2,
                -d,
                -start,
                z,
                z + h,
                slot,
                color,
                skip="b" if start < 0 else "",
            )

        def finish():
            body.add(plane, (x, y, 0), radians(angle))

        return slab, finish

    def span(left, right, profile, over=0.19):
        body.extrude(
            [(profile[0][0], -1.1 - over), *profile, (profile[-1][0], -1.1 - over)],
            left,
            right,
            wall,
            tone,
        )
        for (y, z), (v, h) in zip(profile, profile[1:]):
            slope = (h - z) / (v - y)
            a = y - over if y == profile[0][0] else y
            c = v + over if v == profile[-1][0] else v
            low = z + slope * (a - y)
            high = h + slope * (c - v)
            body.extrude(
                [(a, low - 0.04), (c, high - 0.04), (c, high + 0.09), (a, low + 0.09)],
                left - over,
                right + over,
                material,
                roof,
            )
            if not lod:
                for end in [left - over, right + over]:
                    inset = 0.009
                    body.extrude(
                        [
                            (a + inset, low - 0.105),
                            (c - inset, high - 0.105),
                            (c - inset, high + 0.04),
                            (a + inset, low + 0.04),
                        ],
                        end - 0.019,
                        end + 0.019,
                        "paint",
                        trim,
                    )

    def entry(panel, u, color):
        panel(u, 1.21, 0.04, 2.32, 0.07, trim)
        panel(u, 1.01, 0.065, 2.17, 0.092, color)
        panel(u, 0.74, 1.04, 1.02, 0.115, "#354957", "glass")
        panel(u, 1.32, -0.28, 0.36, 0.33, "#a69e91", "concrete")
        if not lod:
            for a in [-0.2, 0.2]:
                panel(u + a, 0.33, 0.24, 0.58, 0.12, color, "wood")
            panel(u, 0.75, 1.55, 0.03, 0.14, trim)
            panel(u + 0.4, 0.046, 0.86, 0.23, 0.16, "#c69d62", "metal")
            panel(u, 1.37, 2.32, 0.075, 0.17, trim)
            panel(u - 0.755, 0.18, 1.78, 0.28, 0.135, "#343937", "metal")
            panel(u - 0.755, 0.132, 1.82, 0.186, 0.15, "#eed8aa", "lit_glass")

    wall, tone = "brick", "#9c5c45"
    material, roof, trim = "roof_asphalt", "#535456", "#ede0bb"
    span(-5.06, 4.69, [(-4.63, 3.51), (-0.48, 6.77), (3.71, 3.44)])
    # Cross ridge over display floor, running back into the highway slope.
    main = body
    body = Mesh()
    span(2.2, 5.18, [(-4.68, 3.14), (-1.95, 4.62), (1.06, 3.18)], 0.14)
    main.add(body, yaw=radians(90))
    body = main
    p, end = face(0, 5.18, 180)
    p(-1.81, 5.29, 0.43, 2.29, 0.072, "#324548", "metal")
    for j in range(4):
        u = -3.72 + 1.27 * j
        p(u, 1.19, 0.58, 1.61, 0.09, ["#405764", "#354a51"][j % 2], "glass")
        p(u, 1.18, 2.27, 0.34, 0.092, "#728681", "glass")
    p(-1.81, 5.46, 0.36, 0.14, 0.17, trim, "stone")
    p(-1.81, 5.58, 2.7, 0.19, 0.48, "#296059", "metal")
    for j in range(4 if not lod else 1):
        p(-1.95, 1.48 - j * 0.21, 3.33 + j * 0.155, 0.095, 0.11, trim)
    end()
    p, end = face(0, 3.71, 180)
    entry(lambda u, w, z, *args: p(u, w, z + 0.18, *args), 2.8, "#225049")
    for u in [1.69, 3.91]:
        p(u, 0.79, 0.41, 1.92, 0.08, trim)
        p(u, 0.64, 0.52, 1.7, 0.113, "#41545a", "glass")
    p(2.96, 3.78, 2.63, 0.17, 1.05, "#326056", "metal")
    if not lod:
        for u in [1.33, 4.59]:
            p(u, 0.082, -0.1, 2.72, 0.92, trim, "metal", 0.83)
    end()
    for x, angle in [(-5.06, -90), (4.69, 90)]:
        p, end = face(x, 0, angle)
        for u in [-2.55, -0.36, 2.4] if x < 0 else [-3, -1, 1.76]:
            p(u, 1.5, 1.16, 1.42, 0.064, trim)
            p(u, 1.33, 1.25, 1.23, 0.088, "#43565e", "glass")
            if not lod:
                p(u, 0.05, 1.23, 1.28, 0.105, trim)
            p(u, 1.62, 1.08, 0.125, 0.133, "#bdb099", "stone")
        p(0.48 if x < 0 else -0.48, 1.01, 4.26, 1.24, 0.066, "#413e39")
        if not lod:
            for j in range(9):
                p(0.48 if x < 0 else -0.48, 1.06, 4.28 + j * 0.136, 0.065, 0.114, trim)
        end()
    p, end = face(0, -4.63, 0)
    entry(p, -2.84, "#606f6b")
    for u in [0.1, 2.66]:
        p(u, 1.8, 1.62, 0.91, 0.08, trim)
        p(u, 1.65, 1.71, 0.73, 0.1, "#4d6065", "glass")
    if not lod:
        p(3.94, 0.43, 1.06, 0.59, 0.15, "#7b807b", "metal")
        p(3.94, 0.058, -0.12, 1.24, 0.117, "#565d58", "metal")
        for u in [0.1, 2.66]:
            for dx in [-0.42, 0, 0.42]:
                p(u + dx, 0.037, 1.68, 0.79, 0.121, trim)
            p(u, 1.94, 1.55, 0.104, 0.15, "#b7a992", "stone")
    end()
    m.add(body, yaw=radians(33.16))
