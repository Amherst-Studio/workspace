"""Carriage court and long storage shed. Scan sections and footprint measured, elevations designed. See research note."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-109930_899587"
IDS = ["ma-109930_899587"]
SEAT = {IDS[0]: 0.0}
wall = "board_batten"
body = "#8b4537"
trim = "#ded0ad"
sash = "#383a34"
pane = "#354550"
door = "#3e4942"
cover = "roof_seam"
roof = "#737776"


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

    # High cross barn and the much shallower run behind it.
    span("x", -6.73, 6.73, [(6.5, 4.9), (11.45, 8.31), (16.51, 4.83)])
    span(
        "y",
        -16.51,
        6.49,
        [(-6.73, 3.55), (0.43, 5.99), (6.73, 3.56)],
        "wood",
        "#834535",
    )
    entry("N", 16.51, -5.35, 0.20)
    light("N", 16.51, [5.21], 1.25, 1.37, 1.32, 3, 3)
    # Two pairs of braced carriage doors under a single sliding track.
    for x in (-2.13, 2.13):
        p = Mesh()
        p.box(-1.94, 1.94, -0.08, 0, 0.14, 3.62, "wood", trim)
        for u in (-0.92, 0.92):
            p.box(u - 0.9, u + 0.9, -0.11, -0.081, 0.16, 3.47, "board_batten", door)
            p.box(u - 0.74, u + 0.74, -0.13, -0.112, 2.49, 3.22, "glass", pane)
            if not lod:
                for k in (-0.37, 0, 0.37):
                    p.box(
                        u + k - 0.02,
                        u + k + 0.02,
                        -0.16,
                        -0.131,
                        2.49,
                        3.22,
                        "wood",
                        trim,
                    )
                for z in (0.32, 2.32):
                    p.box(u - 0.88, u + 0.88, -0.176, -0.111, z, z + 0.11, "wood", trim)
                p.tube(
                    (u - 0.8, -0.153, 0.44),
                    (u + 0.8, -0.153, 2.3),
                    0.067,
                    n=4,
                    slot="wood",
                    color=trim,
                )
        face("N", 16.51, x, p)
    site.box(-4.31, 4.31, 16.52, 16.74, 3.7, 3.82, "metal", "#403e35")
    for side, line in [("E", 6.73), ("W", -6.73)]:
        light(side, line, [8.2, 10.3, 12.5, 14.6], 1.38, 1.22, 1.46, 3, 3)
        light(side, line, [11.45], 5.21, 1.49, 1.56, 3, 3)
        light(side, line, [-14, -10, -6, -2, 2, 5], 1.8, 1.9, 0.89, 4, 2)
        if not lod:
            for y in range(-15, 7, 4):
                facepost = Mesh()
                facepost.box(-0.074, 0.074, -0.09, 0, -1.2, 3.34, "wood", trim)
                face(side, line, y, facepost)
    light("S", -16.51, [-4.83, 4.86], 1.6, 1.52, 1.04, 3)
    light("S", -16.51, [0.4], 3.94, 1.2, 0.8)
    site.box(-2.03, 2.03, -16.63, -16.52, -0.12, 3.18, "board_batten", door)
    for x in [-1.97, 0, 1.97]:
        site.box(x - 0.065, x + 0.065, -16.69, -16.64, -0.12, 3.19, "wood", trim)

    m.add(site, yaw=0.0666)
