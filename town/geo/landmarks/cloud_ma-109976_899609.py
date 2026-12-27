"""Stepped shop and apartment with display wing. Scan sections and footprint measured, elevations designed. See research note."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-109976_899609"
IDS = ["ma-109976_899609"]
SEAT = {IDS[0]: 0.0}
wall = "clapboard"
body = "#9daaaa"
trim = "#e1ddcb"
sash = "#4b5b5c"
pane = "#263f4d"
door = "#813d31"
cover = "roof_asphalt"
roof = "#484948"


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
        p.box(-a + 0.12, a - 0.12, -0.108, -0.091, z + 0.32, z + 1.96, "glass", pane)
        p.box(-a - 0.19, a + 0.19, -0.36, 0, z - 0.28, z, "concrete", "#aaa297")
        if not lod:
            for u in [-a - 0.055, a + 0.055]:
                p.box(u - 0.055, u + 0.055, -0.188, -0.065, z, z + 2.14, "wood", trim)
            p.box(-a - 0.19, a + 0.19, -0.22, -0.008, z + 2.14, z + 2.29, "wood", trim)
            p.box(-a + 0.12, a - 0.12, -0.142, -0.11, z + 0.94, z + 1.01, "metal", trim)
            p.box(
                -a + 0.04,
                a - 0.04,
                -0.126,
                -0.11,
                z + 0.04,
                z + 0.25,
                "metal",
                "#a59f8d",
            )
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

    span("y", 2.45, 12.83, [(-4.37, 6.39), (-3.14, 6.78), (0.14, 9.52), (3.1, 6.79)])
    span(
        "y",
        -4.03,
        2.44,
        [
            (-4.37, 3.9),
            (-3.95, 4.04),
            (-3.84, 6.57),
            (-2.39, 6.76),
            (-1.03, 7.07),
            (2.1, 3.98),
            (3.09, 3.7),
        ],
    )
    span(
        "y",
        -13.61,
        -4.04,
        [(-5.81, 7.07), (-0.27, 8.55), (5.19, 4.16)],
        "block",
        "#948f81",
    )
    span("x", -4.37, 2.47, [(12.84, 4.33), (14.08, 3.44)], "brick", "#915341")
    span(
        "x",
        2.48,
        8.33,
        [(11.5, 3.88), (12.13, 4.38), (15.11, 3.46)],
        "brick",
        "#915341",
    )
    span("x", 3.11, 5.18, [(-4.03, 3.98), (-2.7, 3.59)], "block", "#948f81")
    light("W", -3.84, [-2.33, 0.34], 4.67, 1.31, 1.17)
    # Glazed showroom and painted steel transom band.
    light("N", 14.08, [-2.54, 0.64], 0.51, 2.86, 2.13, 3, 1)
    light("N", 15.11, [5.99], 0.48, 3.62, 2.16, 4, 1)
    light("E", 8.33, [13.29], 0.48, 2.88, 2.16, 3, 1)
    entry("N", 15.11, 3.38, 0.06, 1.09)
    for a, c, y in [(-4.37, 2.47, 14.08), (2.48, 8.33, 15.11)]:
        site.box(a, c, y, y + 0.37, 2.83, 3.17, "metal_panel", "#354c50")
        site.box(a, c, y + 0.38, y + 0.41, 2.89, 2.96, "paint", "#d9b480")
    light("N", 12.83, [-2.61, -0.46, 1.66], 4.61, 1.15, 1.56)
    light("N", 12.83, [0.12], 7.33, 0.88, 0.89, 3)
    for side, line in [("W", -4.37), ("E", 3.1)]:
        light(side, line, [3.9, 6.31, 9.95], 4.07, 1.22, 1.58)
        light(side, line, [5.15, 8.69], 1.19, 2.21, 1.4, 3)
        light(side, line, [-1.58], 1.45, 1.42, 1.02)
    light("W", -5.81, [-11.65, -8.44, -5.61], 4.67, 1.56, 1.28, 3)
    light("W", -5.81, [-10, -6], 1.71, 1.91, 1.1, 3)
    for y in [-10.78, -6.05]:
        site.box(5.2, 5.29, y - 1.86, y + 1.86, -0.12, 3.42, "metal_panel", "#737e7f")
        for z in [0.51, 1.07, 1.63, 2.19, 2.75, 3.31]:
            site.box(5.3, 5.33, y - 1.85, y + 1.85, z, z + 0.04, "metal", "#454949")
        light("E", 5.34, [y], 1.79, 3.15, 0.32, 5, 1)
    entry("S", -13.61, -4.39, 0.03)
    light("S", -13.61, [-1.45, 1.06, 3.51], 1.33, 1.63, 1.28, 3)
    light("S", -13.61, [-3.39, -0.88, 1.62], 4.5, 1.38, 1.24)

    m.add(site, yaw=0.071)
