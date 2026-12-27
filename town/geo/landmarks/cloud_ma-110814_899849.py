"""East Street professional building. Laser cross wing, east hip and high shed.
Shingled gables, clapboards, sash and walk-side lobby are designed for the recorded period.
"""

from math import pi
from mesh import Mesh

NAME = "east_street_practice"
IDS = ["ma-110814_899849"]
blue = "#768da0"
white = "#efe8d7"
slate = "#575960"
red = "#884238"
glass = "#394952"


def build(b, lod, m, pieces):
    clinic = Mesh()
    wing = Mesh()
    for edge in (1.43, 11.58):
        wing.extrude(
            [(edge, 3.12), (6.54, 6.57), (6.54, 6.4), (edge, 2.95)],
            -9.91,
            6.27,
            "roof_asphalt",
            "#767675",
        )
        wing.box(-9.88, 6.24, edge - 0.06, edge + 0.06, 2.92, 3.1, "wood", white)
    clinic.add(wing, yaw=pi / 2)
    clinic.poly(
        [(-2.51, 5.95, 3.8), (-10.57, 5.95, 3.8), (-6.54, 5.95, 6.52)],
        "wall_shingle",
        blue,
    )
    clinic.box(-7.13, -5.95, 5.95, 6.03, 4.21, 5.31, "wood", white)
    clinic.box(-7.03, -6.05, 6.03, 6.06, 4.31, 5.21, "glass", glass)
    if not lod:
        clinic.box(-6.58, -6.5, 6.06, 6.13, 4.32, 5.2, "wood", white)
        clinic.box(-7.02, -6.06, 6.06, 6.15, 4.73, 4.79, "wood", white)
        clinic.box(-11.4, -11.19, -2.07, -1.61, 0.87, 1.44, "metal", "#626666")
        clinic.box(-11.35, -11.21, -1.94, -1.8, -0.14, 0.87, "metal", white)

    # East hip meets the north shed cheek. Continue the street ridge down slightly.
    def plane(p):
        clinic.poly(p, "roof_asphalt", slate)
        low = [(x, y, z - 0.15) for x, y, z in p]
        clinic.poly(low[::-1], "wood", white)
        for a, c, d, e in zip(p, p[1:] + p[:1], low, low[1:] + low[:1]):
            if a[2] < 4.1 and c[2] < 4.1:
                clinic.poly([a, d, e, c], "wood", white)

    ridge = (-6.52, 1.43, 6.65)
    tip = (9.76, 1.43, 6.65)
    se = (14.39, -3.23, 3.54)
    ne = (14.39, 6.63, 3.54)
    plane([(-6.52, -3.23, 3.54), se, tip, ridge])
    plane([ridge, tip, ne, (-6.52, 6.63, 3.54)])
    plane([se, ne, tip])
    clinic.extrude(
        [(1.31, 6.71), (6.27, 6.35), (6.27, 6.17), (1.31, 6.53)],
        1.51,
        9.62,
        "roof_asphalt",
        "#595858",
    )
    for x in [1.57, 9.56]:
        side = [(x, 1.46, 6.59), (x, 6.06, 3.78), (x, 6.06, 6.29)]
        clinic.poly(side if x > 5 else side[::-1], "wall_shingle", blue)
    # Low continuation over the south return and shed over north projection.
    clinic.extrude(
        [(-4.43, 3.12), (-2.73, 3.91), (-2.73, 3.75), (-4.43, 2.96)],
        -2.47,
        2.21,
        "roof_seam",
        "#627477",
    )
    clinic.extrude(
        [(5.29, 4.26), (7.89, 3.47), (7.89, 3.31), (5.29, 4.1)],
        6.98,
        13.06,
        "roof_asphalt",
        slate,
    )

    def side(x, y, angle, length, h, windows, door=None, peak=False):
        w = Mesh()

        def panel(a, c, z, k, d, col, material="wood", back=0):
            w.box(a, c, -d, -back, z, k, material, col, skip="b")

        w.poly(
            [(0, 0, -1.2), (length, 0, -1.2), (length, 0, 0.39), (0, 0, 0.39)],
            "stone",
            "#8e8980",
        )
        w.poly(
            [(0, 0, 0.39), (length, 0, 0.39), (length, 0, h), (0, 0, h)],
            "clapboard",
            blue,
        )
        if peak:
            w.poly(
                [(0, 0, h), (length, 0, h), (4.7, 0, 6.51)], "wall_shingle", "#60788b"
            )
            panel(4.03, 5.37, 3.86, 5.14, 0.069, white)
            panel(4.13, 5.27, 3.96, 5.04, 0.09, glass, "glass")
            if not lod:
                for j in range(9):
                    panel(
                        4.15,
                        5.25,
                        4 + j * 0.11,
                        4.05 + j * 0.11,
                        0.13,
                        white,
                        back=0.09,
                    )
        panel(0.01, length - 0.01, h - 0.17, h - 0.02, 0.083, white)
        for u, n, sill in windows:
            a = u - n * 0.475
            c = u + n * 0.475
            panel(a - 0.11, c + 0.11, sill - 0.06, 2.71, 0.068, white)
            panel(a, c, sill, 2.59, 0.082, glass, "glass")
            if lod:
                continue
            panel(a - 0.16, c + 0.16, 2.715, 2.79, 0.164, white)
            panel(a - 0.14, c + 0.14, sill - 0.14, sill - 0.04, 0.191, white)
            for j in range(n + 1):
                k = a + j * 0.95
                panel(k - 0.042, k + 0.042, sill - 0.025, 2.63, 0.176, white)
            panel(a - 0.03, c + 0.03, 1.86, 1.915, 0.128, white, back=0.082)
            for j in range(n):
                for offs in (0.32, 0.63):
                    k = a + j * 0.95 + offs
                    panel(k - 0.014, k + 0.014, 1.92, 2.585, 0.108, white, back=0.082)
            panel(a + 0.01, c - 0.01, 2.224, 2.254, 0.117, white, back=0.082)
        if door:
            u, z = door
            panel(u - 0.94, u + 0.94, z, 2.69, 0.116, white)
            panel(u - 0.83, u + 0.83, z + 0.23, 2.55, 0.143, glass, "glass")
            panel(u - 0.56, u + 0.56, z + 0.02, z + 2.21, 0.17, red)
            panel(u - 0.433, u + 0.433, z + 0.93, z + 2.09, 0.189, glass, "glass")
            panel(u - 1.14, u + 1.14, -0.63, z, 1.23, "#bbb1a1", "concrete")
            panel(u - 1.28, u + 1.28, 2.76, 2.89, 1.08, white)
            if not lod:
                for d in [-1, 1]:
                    k = u + d * 1.06
                    w.tube(
                        (k, -0.06, 2.18),
                        (k, -0.97, 2.76),
                        0.046,
                        slot="wood",
                        color=white,
                    )
                    panel(k - 0.087, k + 0.087, 1.56, 1.91, 0.17, "#3c3a39", "metal")
                    panel(k - 0.06, k + 0.06, 1.61, 1.85, 0.193, "#ffdfa3", "lit_glass")
                    k = u + d * 0.224
                    panel(k - 0.185, k + 0.185, z + 0.16, z + 0.79, 0.197, "#a65b49")
                for k in (u - 0.56, u + 0.56):
                    panel(k - 0.03, k + 0.03, z + 0.05, 2.53, 0.207, white)
                panel(u - 0.8, u + 0.8, z + 2.18, z + 2.235, 0.221, white)
                panel(u - 0.03, u + 0.03, z + 0.95, z + 2.075, 0.214, white)
                panel(u - 0.42, u + 0.42, z + 1.54, z + 1.58, 0.223, white)
                panel(
                    u + 0.365, u + 0.445, z + 0.83, z + 1.1, 0.238, "#d3af79", "metal"
                )
                panel(
                    u + 0.25, u + 0.42, z + 0.969, z + 1.015, 0.302, "#d3af79", "metal"
                )
        if not lod:
            for a in (0.024, length - 0.154):
                panel(a, a + 0.13, 0.34, h - 0.18, 0.06, white)
            if length > 6:
                panel(0.24, 0.32, 0.05, h - 0.16, 0.13, white, "metal")
        clinic.add(w, (x, y, 0), angle)

    side(
        -11.2,
        -9.51,
        0,
        9.44,
        3.37,
        [(1.93, 2, 1.24), (4.73, 2, 0.96), (7.48, 2, 1.24)],
        peak=True,
    )
    side(
        -11.2,
        5.93,
        -pi / 2,
        15.44,
        3.31,
        [(2, 2, 1.16), (5.6, 3, 0.93), (9.18, 1, 1.47), (12.62, 3, 1.16)],
    )
    side(-1.76, -9.51, pi / 2, 5.38, 3.29, [(1.48, 2, 1.22), (4, 1, 1.37)])
    side(-1.76, -4.13, 0, 3.68, 3.21, [], (1.84, 0.12))
    side(1.92, -4.13, pi / 2, 1.28, 3.21, [])
    side(
        1.92, -2.85, 0, 12.06, 3.76, [(2.16, 3, 0.91), (6.16, 2, 1.08), (9.82, 3, 0.91)]
    )
    side(13.98, -2.85, pi / 2, 9.21, 3.75, [(1.97, 2, 1), (7.27, 2, 1)], (4.5, 0.035))
    side(13.98, 6.36, pi, 1.14, 3.65, [])
    side(12.84, 6.36, pi / 2, 1.2, 3.54, [])
    side(12.84, 7.56, pi, 5.67, 3.53, [(1.38, 1, 1.5), (3.84, 2, 1.21)])
    side(7.17, 7.56, -pi / 2, 1.63, 3.56, [])
    side(
        7.17,
        5.93,
        pi,
        18.37,
        3.87,
        [
            (1.83, 2, 1.31),
            (5.14, 2, 1.31),
            (8.62, 2, 1.08),
            (11.49, 1, 1.46),
            (15.37, 3, 1.12),
        ],
    )
    # Northern shed rises above the waiting rooms.
    clinic.box(1.56, 9.57, 5.84, 6.07, 3.74, 6.23, "wall_shingle", blue)
    clinic.box(1.48, 9.65, 6.07, 6.19, 5.97, 6.21, "wood", white)
    for x in (2.81, 5.56, 8.31):
        clinic.box(x - 0.92, x + 0.92, 6.07, 6.18, 4.38, 5.67, "wood", white)
        clinic.box(x - 0.82, x + 0.82, 6.18, 6.2, 4.48, 5.57, "glass", glass)
        if not lod:
            clinic.box(x - 0.05, x + 0.05, 6.2, 6.3, 4.49, 5.56, "wood", white)
            clinic.box(x - 0.81, x + 0.81, 6.2, 6.27, 5.11, 5.17, "wood", white)
    m.add(clinic, yaw=0.036)
