"""Low growing span. Survey profile, designed elevations. See out/research/ma-112415_900619.md."""

from math import radians
from mesh import Mesh

NAME = "cloud_ma-112415_900619"
IDS = ["ma-112415_900619"]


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

    wall, tone = "metal_panel", "#a9bcb2"
    material, roof, trim = "roof_membrane", "#d9d8bd", "#40604e"
    span(-6.48, 6.48, [(-4.71, 2.84), (-0.48, 3.22), (4.71, 2.81)], 0.11)
    # Twin-wall growing house with continuous vent rails.
    for y, angle in [(-4.71, 0), (4.71, 180)]:
        p, end = face(0, y, angle)
        p(0, 12.96, -0.6, 1.02, 0.052, trim, "metal")
        for j in range(10):
            u = -5.832 + j * 1.296
            p(
                u,
                1.23,
                0.44,
                2.28,
                0.043,
                ["#8caaa6", "#99b2ac", "#829e98"][j % 3],
                "glass",
            )
            p(u - 0.635, 0.059, 0.33, 2.54, 0.086, "#e1dfcb", "metal")
            if not lod:
                for dx in [-0.41, 0, 0.41]:
                    p(u + dx, 0.016, 0.45, 2.24, 0.052, tone)
        for z in [0.43, 1.98, 2.68]:
            p(0, 12.97, z, 0.072, 0.098, trim, "metal")
        if angle == 0:
            for u in [-5.8, 5.8]:
                p(u, 0.115, -0.22, 3.04, 0.175, trim, "metal", 0.04)
        end()
    for x, angle, center in [(-6.48, -90, 0), (6.48, 90, 1.29)]:
        p, end = face(x, 0, angle)
        p(0, 9.42, -0.5, 0.92, 0.046, trim)
        for j in range(7):
            u = -3.9 + j * 1.3
            if abs(u - center) < 1.21:
                continue
            p(u, 1.19, 0.44, 2.19, 0.068, "#77958e", "glass")
            p(u, 0.052, 0.42, 2.29, 0.08, trim)
            p(u, 1.22, 1.81, 0.06, 0.093, trim)
        p(center, 2.51, -0.08, 2.66, 0.094, trim)
        for side in [-1, 1]:
            u = center + side * 0.584
            p(u, 1.1, 0.09, 2.36, 0.117, "#c4c9af")
            p(u, 0.96, 0.34, 2.01, 0.14, "#456461", "glass")
            p(u, 1.04, 0.91, 0.12, 0.164, trim)
            if not lod:
                p(
                    center + side * 0.127,
                    0.044,
                    0.94,
                    0.42,
                    0.22,
                    "#cbc29c",
                    "metal",
                    0.146,
                )
        p(center, 2.86, 2.57, 0.12, 0.22, trim)
        end()
    if not lod:
        for j in range(11):
            x = -6.48 + j * 1.296
            for y, h in [(-4.8, 2.93), (4.8, 2.9)]:
                body.tube(
                    (x, -0.48, 3.32), (x, y, h), 0.029, slot="metal", color="#8e9d95"
                )
    m.add(body, yaw=radians(27.47))
