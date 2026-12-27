"""School yard workshop with low shed annex. Scan sections and footprint measured, elevations designed. See research note."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-110017_899597"
IDS = ["ma-110017_899597"]
SEAT = {IDS[0]: 0.0}
wall = "board_batten"
body = "#788275"
trim = "#ded8c2"
sash = "#d0cbb3"
pane = "#364349"
door = "#47544e"
cover = "roof_seam"
roof = "#666962"


def build(b, lod, m, pieces):
    # Work in ridge coordinates. Positive Y points toward local north.
    site = Mesh()

    def span(axis, start, end, section, siding=wall, tone=body):
        """Section knots are (cross-run, laser height). Close both gables."""

        def pt(u, v, z):
            return (u, v, z) if axis == "x" else (v, u, z)

        left, right = section[0][0], section[-1][0]
        outline = [(left, -1.35), *section, (right, -1.35)]
        for u, sign in [(start, -1), (end, 1)]:
            face = [pt(u, v, z) for v, z in outline]
            site.poly(face if (axis == "x") == (sign < 0) else face[::-1], siding, tone)
        for (v, h), sign in [(section[0], -1), (section[-1], 1)]:
            face = [
                pt(u, v, z)
                for u, z in [(start, -1.35), (end, -1.35), (end, h), (start, h)]
            ]
            site.poly(face if (axis == "x") == (sign < 0) else face[::-1], siding, tone)
        for k, ((v, h), (w, j)) in enumerate(zip(section, section[1:])):
            slope = (j - h) / (w - v)
            a = v - (0.18 if k == 0 else 0)
            c = w + (0.18 if k == len(section) - 2 else 0)
            top = [
                pt(u, x, h + (x - v) * slope)
                for u, x in [
                    (start - 0.14, a),
                    (end + 0.14, a),
                    (end + 0.14, c),
                    (start - 0.14, c),
                ]
            ]
            if axis == "y":
                top.reverse()
            site.poly(top, cover, roof)
            bottom = [(x, y, z - 0.145) for x, y, z in top]
            site.poly(bottom[::-1], "wood", trim)
            for n in range(4):
                site.poly([bottom[n - 1], bottom[n], top[n], top[n - 1]], "paint", trim)

    def face(side, line, center, part):
        across = side in "NS"
        site.add(
            part,
            (center, line, 0) if across else (line, center, 0),
            yaw={"N": pi, "S": 0, "E": pi / 2, "W": -pi / 2}[side],
        )

    def light(side, line, centers, z=0.88, w=1, h=1.51, cols=2, rows=2):
        for x in centers:
            p = Mesh()
            a = w / 2
            p.box(
                -a - 0.09,
                a + 0.09,
                -0.07,
                0,
                z - 0.08,
                z + h + 0.1,
                "paint",
                trim,
                skip="b",
            )
            p.box(-a, a, -0.084, -0.07, z, z + h, "glass", pane, skip="b")
            if not lod:
                for u in (-a, a):
                    p.box(u - 0.033, u + 0.033, -0.151, -0.075, z, z + h, "wood", trim)
                for k in range(1, cols):
                    u = w * k / cols - a
                    p.box(u - 0.017, u + 0.017, -0.105, -0.085, z, z + h, "wood", sash)
                for k in range(1, rows):
                    v = z + h * k / rows
                    p.box(-a, a, -0.122, -0.106, v - 0.026, v + 0.026, "paint", sash)
                p.box(
                    -a - 0.13,
                    a + 0.13,
                    -0.21,
                    -0.008,
                    z - 0.09,
                    z - 0.005,
                    "wood",
                    trim,
                )
                p.box(
                    -a - 0.12,
                    a + 0.12,
                    -0.17,
                    -0.01,
                    z + h + 0.01,
                    z + h + 0.105,
                    "wood",
                    trim,
                )
            face(side, line, x, p)

    def entry(side, line, x, z, width=1):
        p = Mesh()
        a = width / 2
        p.box(-a - 0.12, a + 0.12, -0.06, 0, z, z + 2.25, "wood", trim)
        p.box(-a, a, -0.09, -0.061, z, z + 2.11, "paint", door)
        p.box(-a + 0.12, a - 0.12, -0.108, -0.091, z + 1.06, z + 1.96, "glass", pane)
        p.box(-a - 0.19, a + 0.19, -0.36, 0, z - 0.28, z, "concrete", "#aaa297")
        if not lod:
            for u in [-a - 0.055, a + 0.055]:
                p.box(u - 0.055, u + 0.055, -0.188, -0.065, z, z + 2.14, "wood", trim)
            p.box(-a - 0.19, a + 0.19, -0.22, -0.008, z + 2.14, z + 2.29, "wood", trim)
            for u in [-a / 2, a / 2]:
                p.box(
                    u - a * 0.34,
                    u + a * 0.34,
                    -0.127,
                    -0.092,
                    z + 0.19,
                    z + 0.81,
                    "wood",
                    door,
                )
            p.box(-0.023, 0.023, -0.135, -0.11, z + 1.06, z + 1.96, "wood", trim)
            p.box(-a + 0.12, a - 0.12, -0.142, -0.11, z + 1.49, z + 1.53, "wood", trim)
            p.box(
                a - 0.12,
                a - 0.065,
                -0.136,
                -0.091,
                z + 0.78,
                z + 1.09,
                "metal",
                "#b59964",
            )
            p.tube(
                (a - 0.09, -0.14, z + 0.95),
                (a - 0.09, -0.21, z + 0.95),
                0.036,
                slot="metal",
                color="#b99b67",
            )
            p.box(
                a + 0.3, a + 0.47, -0.19, 0, z + 1.77, z + 2.04, "lit_glass", "#ffe1a3"
            )
            for v in (1.73, 2.04):
                p.box(
                    a + 0.27, a + 0.5, -0.22, 0, z + v, z + v + 0.04, "metal", "#434540"
                )
        face(side, line, x, p)

    span("y", -9.51, 3.08, [(-6.66, 3.78), (-0.37, 6.88), (5.61, 3.91)])
    span("x", -2.73, 5.6, [(3.09, 3.76), (11.2, 2.63)], "block", "#b4aa91")
    entry("N", 11.2, 4.43, 0.06)
    light("N", 11.2, [-1.21, 1.64], 1.05, 2.19, 1.08, 4)
    light("E", 5.6, [5.61, 8.58], 1.22, 1.93, 0.99, 3)
    light("W", -2.73, [5.62, 7.11, 9.39], 1.5, 1.04, 0.8, 2)
    light("N", 3.97, [-5.01], 1.1, 1.48, 1.54, 3, 3)
    light("N", 3.08, [-0.52], 4.02, 1.62, 0.83, 4, 3)
    for y in (-6.52, -1.39):
        p = Mesh()
        p.box(-2.09, 2.09, -0.092, 0, -0.14, 3.45, "paint", trim)
        p.box(-1.93, 1.93, -0.132, -0.1, -0.11, 3.27, "metal_panel", door)
        for z in (0.46, 0.99, 1.52, 2.05, 2.58, 3.11):
            p.box(-1.92, 1.92, -0.151, -0.14, z, z + 0.03, "metal", "#333c39")
        face("E", 5.61, y, p)
        light("E", 5.77, [y], 2.17, 3.38, 0.32, 6, 1)
    entry("E", 5.61, 2.03, 0.06)
    light("W", -6.66, [-8, -5.4, -2.8, -0.2, 1.98], 1.38, 1.74, 1.17, 4, 3)
    light("S", -9.51, [-5.21, -3.43, 2.21, 4.08], 1.14, 1.17, 1.51, 3, 3)
    entry("S", -9.51, -0.64, 0.04, 1.62)
    for y in (-9.51,):
        for k in range(8):
            site.box(
                -1.01,
                0.29,
                y - 0.09,
                y + 0.09,
                5.01 + k * 0.102,
                5.088 + k * 0.102,
                "wood",
                trim,
            )
    for y in (-9.29, 2.88):
        site.tube((-6.77, y, -0.34), (-6.77, y, 3.61), 0.064, slot="metal", color=trim)
    span("x", -6.66, -2.74, [(3.09, 3.73), (3.97, 3.44)])

    m.add(site, yaw=0.0985)
