"""Roadside school house with west vestibule. Scan sections and footprint measured, elevations designed. See research note."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-110018_899620"
IDS = ["ma-110018_899620"]
SEAT = {IDS[0]: 0.0}
wall = "clapboard"
body = "#ddd2b8"
trim = "#f3ead8"
sash = "#435047"
pane = "#31414c"
door = "#64312d"
cover = "roof_slate"
roof = "#747472"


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
            for u in (-0.43, 0.43) if width > 1 else ():
                p.box(
                    u - 0.021, u + 0.021, -0.14, -0.11, z + 1.06, z + 1.96, "wood", trim
                )
            p.box(
                -0.037,
                0.037,
                -0.153,
                -0.11,
                z if width > 1 else z + 1.06,
                z + 2.11,
                "wood",
                door,
            )
            p.box(-a + 0.12, a - 0.12, -0.142, -0.11, z + 1.49, z + 1.53, "wood", trim)
            handle = 0.12 if width > 1 else 0.39
            p.box(
                handle - 0.03,
                handle + 0.03,
                -0.136,
                -0.091,
                z + 0.78,
                z + 1.09,
                "metal",
                "#b59964",
            )
            p.tube(
                (handle, -0.14, z + 0.95),
                (handle, -0.21, z + 0.95),
                0.036,
                slot="metal",
                color="#b99b67",
            )
            lamp = a + 0.6 if width > 1 else -a - 0.5
            p.box(
                lamp, lamp + 0.17, -0.19, 0, z + 1.77, z + 2.04, "lit_glass", "#ffe1a3"
            )
            for v in (1.73, 2.04):
                p.box(
                    lamp - 0.03,
                    lamp + 0.2,
                    -0.22,
                    0,
                    z + v,
                    z + v + 0.04,
                    "metal",
                    "#434540",
                )
        face(side, line, x, p)

    span(
        "x",
        -6.3,
        4.46,
        [(-5.68, 6.85), (-4.51, 7.19), (-1.02, 10.46), (2.35, 7.39), (4.09, 6.68)],
    )
    span("x", 4.47, 7.78, [(-4.54, 3.79), (-1.65, 4.54), (3.82, 3.47)])
    span("y", 0.77, 5.47, [(-7.9, 4.14), (-6.31, 5.62)])
    span("x", -6.29, 4.03, [(4.10, 4.21), (5.49, 3.73)])
    # Deep pilasters carry a flat entablature over the paired leaves.
    entry("N", 5.49, -2.8, 0.055, 1.75)
    for x in (-4.08, -1.52):
        site.box(x - 0.124, x + 0.124, 5.51, 5.82, 0.02, 2.93, "wood", trim)
        for z in (0, 2.74):
            site.box(x - 0.19, x + 0.19, 5.52, 5.93, z, z + 0.17, "stone", "#bdb59f")
    site.box(-4.43, -1.17, 5.47, 6.03, 2.93, 3.22, "wood", trim)
    site.box(-4.53, -1.07, 5.46, 6.11, 3.22, 3.32, "metal", "#60665c")
    light("N", 5.49, [-5.38, -0.31, 1.37, 3.02], 0.74, 1.04, 1.86, 3, 4)
    light("N", 4.09, [-5.19, -2.8, -0.41, 1.32, 3.05], 4.33, 1.08, 1.72, 3, 4)
    light("N", 5.47, [-7.1], 1.05, 0.86, 1.61, 3, 4)
    light("W", -7.9, [1.87, 4.19], 1.05, 1.03, 1.61, 3, 4)
    for z in (0.93, 4.02):
        light("S", -5.68, [-5.15, -3.51, -0.76, 1.63, 3.19], z, 1.02, 1.87, 3, 4)
        light("W", -6.3, [-4.48, -2.68, -0.75], z, 1.08, 1.87, 3, 4)
    for side, line in [("W", -6.3), ("E", 4.46)]:
        light(side, line, [-1.05], 7.34, 0.92, 1.31, 2, 3)
    light("E", 4.03, [-3.45, -0.31, 2.49], 4.88, 1.06, 1.23, 3, 3)
    light("E", 7.78, [-2.95, -1.34, 0.27, 1.88], 0.94, 1.12, 1.66, 3, 4)
    entry("S", -4.54, 5.43, 0.07)
    light("S", -4.54, [6.96], 1.01, 0.79, 1.52)
    light("N", 3.82, [5.17, 6.73], 1.01, 1.05, 1.52)
    site.box(-1.4, -0.67, -2.45, -1.7, 8.55, 11.11, "brick", "#895849")
    site.box(-1.47, -0.6, -2.52, -1.63, 11.11, 11.27, "stone", "#998578")
    for x in [-6.16, 3.89]:
        site.box(x - 0.095, x + 0.095, -5.79, -5.69, -0.26, 6.61, "paint", trim)

    m.add(site, yaw=0.11)
