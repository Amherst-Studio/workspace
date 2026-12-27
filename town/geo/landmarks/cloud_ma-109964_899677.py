"""Gable-front house beside church drive. Scan sections and footprint measured, elevations designed. See research note."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-109964_899677"
IDS = ["ma-109964_899677"]
SEAT = {IDS[0]: 0.0}
wall = "wall_shingle"
body = "#7b9292"
trim = "#eadfc5"
sash = "#e2d8be"
pane = "#344754"
door = "#8b4735"
cover = "roof_asphalt"
roof = "#5c5c59"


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

    span("y", -9.96, 0.44, [(-3.86, 5.31), (0.83, 8.39), (4.19, 5.99)])
    span(
        "y",
        0.45,
        10.7,
        [(-3.86, 3.83), (-0.19, 6.36), (2.74, 4.19)],
        "clapboard",
        "#93a6a1",
    )
    span("x", 2.75, 4.19, [(0.45, 3.42), (5.41, 3.11)], "clapboard", "#93a6a1")
    # Offset front door, flanking lights and low masonry cheek walls.
    entry("S", -9.96, 2.65, 0.06)
    light("S", -9.96, [1.84, 3.46], 0.61, 0.26, 1.47, 1, 4)
    light("S", -9.96, [-2.52, -1.26, 0], 0.83, 1.03, 1.78, 2, 3)
    light("S", -9.96, [-2.26, -0.91, 2.65], 3.64, 1.07, 1.65, 2, 3)
    light("S", -9.96, [0.82], 6.23, 0.78, 1.03, 2, 3)
    site.box(1.31, 3.99, -10.87, -9.97, 2.41, 2.58, "wood", trim)
    site.box(1.26, 4.04, -10.92, -9.97, 2.58, 2.66, "roof_seam", "#45564f")
    for x in [1.4, 3.9]:
        site.box(x - 0.13, x + 0.13, -10.83, -10.46, -0.37, 0.67, "stone", "#95897d")
        site.box(x - 0.083, x + 0.083, -10.73, -10.56, 0.67, 2.41, "wood", trim)
    site.box(1.57, 3.73, -10.91, -10.33, -0.39, 0.052, "stone", "#afa496")
    for z in (0.88, 3.51):
        light("E", 4.19, [-8.14, -6.71, -2.86, -1.44], z, 1.09, 1.49, 2, 3)
        light("W", -3.86, [-7.98, -4.74, -1.52], z, 1.06, 1.46, 2, 3)
    light("W", -3.86, [1.73, 4.09, 7.21, 8.74], 1.11, 1.03, 1.3)
    light("E", 2.74, [6.78, 9.17], 1.14, 1.15, 1.3)
    entry("E", 4.19, 2.15, 0.05)
    light("E", 4.19, [4.09], 1.01, 1.11, 1.39)
    light("N", 10.7, [-2.58, -1.23, 1.32], 1.1, 1.07, 1.33)
    light("N", 10.7, [-0.17], 4.11, 0.89, 1.05)
    site.box(-0.5, 0.18, -5.49, -4.81, 7.25, 8.83, "brick", "#84513f")
    site.box(-0.56, 0.24, -5.55, -4.75, 8.83, 8.97, "stone", "#9c8b79")
    for y in [-9.71, 0.11]:
        site.tube((-3.94, y, -0.26), (-3.94, y, 5.09), 0.06, slot="metal", color=trim)

    m.add(site, yaw=0.0557)
