"""Cross-gabled house with enclosed sun room. Scan sections and footprint measured, elevations designed. See research note."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-109914_899615"
IDS = ["ma-109914_899615"]
SEAT = {IDS[0]: 0.0}
wall = "clapboard"
body = "#c2ac78"
trim = "#f2e7ce"
sash = "#e2dcc7"
pane = "#344958"
door = "#385344"
cover = "roof_asphalt"
roof = "#747673"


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

    span("x", -6.59, 4.29, [(-1.36, 6.47), (1.24, 8.14), (4.38, 6.08)])
    span("y", 1.25, 7.65, [(-6.54, 5.61), (-3.54, 8.05), (-0.39, 5.52)])
    span("y", -9.52, -1.37, [(-1.26, 3.28), (1.85, 5.51), (4.29, 3.57)])
    span("x", -1.26, 4.29, [(-11.17, 3.44), (-9.53, 3.89)])
    span("x", -0.38, 5.67, [(3.19, 4.02), (7.65, 3.11)], "wall_shingle", "#a99364")
    # Sun room wraps the east corner with a low solid apron.
    entry("N", 7.65, 0.59, 0.08)
    for x in [1.79, 2.83, 3.87, 4.91]:
        light("N", 7.65, [x], 0.74, 0.82, 1.7, 2, 3)
    light("E", 5.67, [3.97, 5.34, 6.71], 0.74, 1.12, 1.7, 2, 3)
    site.box(-0.22, 1.4, 8.02, 8.39, -0.56, -0.095, "stone", "#938b7a")
    site.box(-0.32, 1.5, 8.4, 8.73, -0.57, -0.255, "stone", "#948c7d")
    for z in (0.86, 3.87):
        light("N", 7.65, [-5.12, -2.05], z, 1.09, 1.75, 2, 4)
        light("W", -6.59, [0.01, 2.84, 5.98], z, 1.04, 1.43, 2, 4)
        light("S", -1.36, [-5.16, -2.63], z)
        light("E", 4.29, [-0.06, 2.01], z)
    light("N", 7.65, [-3.54], 6.25, 0.62, 0.78, 2, 3)
    light("W", -1.26, [-8.7, -6.87, -3.13], 1.13)
    light("E", 4.29, [-8.4, -6.93, -3.76], 0.91)
    light("S", -11.17, [0.03, 1.49], 1.18, 1, 1.2)
    entry("S", -11.17, 3.11, 0.06)
    site.box(0.64, 1.29, 0.03, 0.75, 6.93, 8.79, "brick", "#8b5444")
    site.box(0.57, 1.36, -0.04, 0.82, 8.79, 8.93, "stone", "#978d76")
    for x in (-6.47, -0.51, 5.54):
        site.box(
            x - 0.065,
            x + 0.065,
            7.66,
            7.76,
            -0.35,
            2.93 if x > 0 else 5.39,
            "paint",
            trim,
        )
    light("N", 4.38, [0.91, 2.96], 4.31, 1.05, 1.41, 2, 4)

    m.add(site, yaw=0.011)
