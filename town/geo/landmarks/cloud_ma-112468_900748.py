"""Cape with projecting entry. Survey profile, designed elevations. See out/research/ma-112468_900748.md."""

from math import radians
from mesh import Mesh

NAME = "cloud_ma-112468_900748"
IDS = ["ma-112468_900748"]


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

    wall, tone = "clapboard", "#b7bfae"
    material, roof, trim = "roof_asphalt", "#45484c", "#f2eada"
    span(-5.13, 5.75, [(-4.7, 3.02), (-0.37, 5.95), (4.94, 2.8)])
    span(-6.73, -5.1, [(0.84, 3.08), (2.39, 3.84), (4.93, 2.88)], 0.1)
    # Small forward gable, tighter pitch and deeper verge.
    main = body
    body = Mesh()
    span(-6.27, -1.94, [(-1.88, 3.67), (-0.39, 5.26), (1.1, 3.54)], 0.16)
    main.add(body, yaw=radians(90))
    body = main

    def sash(p, u, z=0.84, w=1.06, h=1.57, shutters=False):
        p(u, w + 0.19, z, h, 0.068, trim)
        p(u, w, z + 0.09, h - 0.19, 0.086, "#3d505d", "glass")
        p(u, w + 0.28, z - 0.042, 0.077, 0.134, trim)
        p(u, w + 0.02, z + h * 0.49, 0.061, 0.112, trim)
        if shutters:
            for side in [-1, 1]:
                a = u + side * (w / 2 + 0.301)
                p(a, 0.35, z, h, 0.052, "#324c47", "wood")
                if not lod:
                    for dy in [0.11, h * 0.53]:
                        p(a, 0.27, z + dy, h * 0.38, 0.071, "#273d38", "wood")
        if not lod:
            for dx in [-1, 1]:
                p(u + dx * w / 6, 0.024, z + 0.109, h - 0.23, 0.102, trim)
            for dy in [0.29, 0.71]:
                p(u, w - 0.042, z + h * dy, 0.026, 0.097, trim)

    p, end = face(0, -6.27, 0)
    entry(p, 0.39, "#903c32")
    sash(p, 0.39, 3.19, 0.65, 0.94)
    for u in [-0.54, 1.32]:
        p(u, 0.14, 0.11, 2.41, 0.132, trim)
        p(u, 0.23, 2.41, 0.138, 0.17, trim)
    p(0.39, 2.17, 2.56, 0.153, 0.38, trim)
    p(0.39, 2.11, -0.32, 0.37, 0.85, "#89867c", "stone")
    end()
    p, end = face(0, -4.7, 0)
    for u in [-3.18, 3.83]:
        sash(p, u, shutters=True)
    end()
    p, end = face(0, 4.94, 180)
    for u in [-4.26, -2.67, 0.06, 4.09]:
        sash(p, u, 1.21 if u == 0.06 else 0.86, 1, 1.15 if u == 0.06 else 1.55)
    entry(p, 2.04, "#586e65")
    end()
    for x, angle in [(-5.13, -90), (5.75, 90)]:
        p, end = face(x, 0, angle)
        for u in [0.55, 3] if x < 0 else [-3.32, -0.97, 2.57]:
            sash(p, u)
        sash(p, 0.38 if x < 0 else -0.38, 3.64, 0.81, 1.3, True)
        end()
    p, end = face(-6.73, 0, -90)
    sash(p, -2.84, 1.15, 1.46, 1.13)
    end()
    for x, angle in [(-1.1, -90), (1.88, 90)]:
        p, end = face(x, 0, angle)
        sash(p, 5.52 if x < 0 else -5.52, 1.16, 0.47, 1.01)
        end()
    body.box(-3.1, -2.38, 1.23, 1.94, 4.28, 6.25, "brick", "#945e49")
    body.box(-3.16, -2.32, 1.17, 2, 6.21, 6.38, "stone", "#a29a89")
    m.add(body, yaw=radians(35.54))
