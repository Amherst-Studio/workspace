"""Mono-pitch service hall. Survey profile, designed elevations. See out/research/ma-112304_900419.md."""

from math import radians
from mesh import Mesh

NAME = "cloud_ma-112304_900419"
IDS = ["ma-112304_900419"]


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

    wall, tone = "metal_panel", "#b5ad96"
    material, roof, trim = "roof_seam", "#bbbdb8", "#374943"
    span(-11, 7, [(-6.53, 5.99), (6.66, 4.94)])
    # Drive aisle, twin insulated truck doors and a separate man door.
    p, end = face(0, -6.53, 0)
    for x in [-7.88, -2.24]:
        p(x, 4.8, -0.12, 4.79, 0.09, trim)
        p(x, 4.43, -0.1, 4.56, 0.12, "#75817c", "metal_panel")
        for j in range(4):
            p(x - 1.56 + j * 1.04, 0.88, 2.57, 0.41, 0.16, "#26383b", "glass")
        if not lod:
            for j in range(1, 9):
                p(x, 4.4, j * 0.5, 0.028, 0.138, "#485656", "metal")
            for dx in [-2.33, 2.33]:
                p(x + dx, 0.15, -0.2, 1.29, 0.47, "#d09c36", "metal", 0.31)
            p(x, 0.74, 4.94, 0.17, 0.32, trim, "metal")
    entry(p, 2.22, "#9f5033")
    p(4.96, 2, 1, 1.26, 0.08, trim)
    p(4.96, 1.83, 1.1, 1.06, 0.11, "#405761", "glass")
    p(4.96, 0.065, 1.03, 1.2, 0.13, trim)
    end()
    for x, y, angle in [(0, -6.53, 0), (0, 6.66, 180), (-11, 0, -90), (7, 0, 90)]:
        p, end = face(x, y, angle)
        mid = -2 if angle == 0 else 2 if angle == 180 else 0.06
        length = 18 if not x else 13.18
        if not angle:
            p(mid, length, 0.44, 0.14, 0.045, trim)
        if angle:
            p(mid, length, -1, 1.55, 0.034, "#898982", "block")
            if angle == 180:
                entry(p, -4.72, trim)
            for u in {180: [-1, 3, 7], 90: [-4, -1, 2], -90: [-2, 2]}[angle]:
                p(u, 2.42, 3.21, 1.09, 0.078, trim)
                p(u, 2.22, 3.3, 0.89, 0.098, "#536768", "glass")
                if not lod:
                    for dx in [-0.38, 0.38]:
                        p(u + dx, 0.045, 3.29, 0.92, 0.11, trim)
        if not lod:
            for j in range(int(length * 2)):
                u = mid - length / 2 + 0.25 + j * 0.5
                p(
                    u,
                    0.044,
                    0.56,
                    4.32
                    if not x and angle
                    else 5.38
                    if not x
                    else 4.82 - 0.078 * u * (angle / 90),
                    0.024,
                    "#928f7e",
                    "metal",
                )
        p(
            mid,
            length,
            4.8 if angle == 180 else 5.81 if angle == 0 else 0.57,
            0.16,
            0.06,
            trim,
        )
        end()
    m.add(body, yaw=radians(-85.9))
