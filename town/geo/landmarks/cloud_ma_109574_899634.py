"""West Common Federal house. Tour p22 east and south, scan hip and ell.
Rear service openings and north elevation inferred. Coordinates face the Common.
"""

from mesh import Mesh
from math import atan2, hypot, cos, sin

NAME = "cloud_ma_109574_899634"
IDS = ["ma-109574_899634"]
WHITE = "#e3e0d1"
BOARD = "#e7e7de"
SASH = "#f8f3e6"
INK = "#040a12"
GLASS = "#394342"
ROOF = "#6c7667"


def build(b, lod, m, pieces):
    house = Mesh()
    angle = 1.61300098
    ring = [
        (x * cos(angle) + y * sin(angle), y * cos(angle) - x * sin(angle))
        for x, y in b["ring"]
    ]

    # Each elevation is drawn along its actual survey edge.
    def elevation(edge, top, openings):
        a = ring[edge]
        x, y = ring[(edge + 1) % 8]
        dx, dy = x - a[0], y - a[1]
        length = hypot(dx, dy)
        w = Mesh()

        def panel(l, r, z, h, c=BOARD, d=0, slot="clapboard"):
            w.poly([(l, d, z), (r, d, z), (r, d, h), (l, d, h)], slot, c)

        panel(0, length, -0.42, 0.22, "#948f85", 0, "stone")
        if lod:
            panel(0, length, 0.22, top)
        cursor = 0
        for center, width, rows, blind in openings:
            l = center - width / 2
            r = center + width / 2
            if not lod:
                panel(cursor, l, 0.22, top)
            sill = 0.22
            for z, h in rows:
                door = h - z > 2
                if not lod:
                    if z > sill:
                        panel(l, r, sill, z)
                    for u, v in [(l - 0.072, l + 0.05), (r - 0.05, r + 0.072)]:
                        w.box(u, v, -0.074, 0.156, z, h, "wood", WHITE, "b")
                    w.box(
                        l - 0.094,
                        r + 0.094,
                        -0.11,
                        0.158,
                        z - 0.082,
                        z,
                        "wood",
                        WHITE,
                        "b",
                    )
                    w.box(
                        l - 0.086,
                        r + 0.086,
                        -0.081,
                        0.157,
                        h,
                        h + 0.086,
                        "wood",
                        WHITE,
                        "b",
                    )
                d = -0.03 if lod else 0.135
                panel(
                    l,
                    r,
                    z,
                    h,
                    "#522d26" if door else GLASS,
                    d,
                    "wood" if door else "glass",
                )
                if blind:
                    for u in [l - 0.5, r + 0.085]:
                        panel(u, u + 0.415, z, h, INK, -0.046, "metal")
                        if not lod:
                            for t in (u, u + 0.38):
                                w.box(
                                    t,
                                    t + 0.035,
                                    -0.069,
                                    0,
                                    z + 0.01,
                                    h - 0.01,
                                    "wood",
                                    INK,
                                    "b",
                                )
                            for t in (z + 0.04, (z + h) / 2, h - 0.08):
                                w.box(
                                    u + 0.006,
                                    u + 0.409,
                                    -0.065,
                                    -0.045,
                                    t,
                                    t + 0.04,
                                    "wood",
                                    "#363537",
                                    "b",
                                )
                if not lod and not door:
                    for k in range(1, 6):
                        t = z + (h - z) * k / 6
                        s = 0.023 if k == 3 else 0.007
                        w.box(l, r, 0.09, 0.13, t - s, t + s, "wood", SASH, "b")
                    for k in (1, 2):
                        t = l + width * k / 3
                        w.box(
                            t - 0.008,
                            t + 0.008,
                            0.105,
                            0.132,
                            z + 0.01,
                            h - 0.01,
                            "wood",
                            WHITE,
                            "b",
                        )
                sill = h
            if not lod:
                panel(l, r, sill, top)
            cursor = r
        if not lod:
            panel(cursor, length, 0.22, top)
        for u in (0, length - 0.145):
            w.box(u, u + 0.145, -0.04, 0.015, 0.23, top - 0.18, "wood", WHITE, "b")
        w.box(0, length, -0.11, 0.03, top - 0.175, top, "wood", WHITE, "bu")
        house.add(w, (*a, 0), atan2(dy, dx))

    pair = [(0.94, 2.54), (3.57, 5.11)]
    front = [(x, 0.96, pair, True) for x in (1.18, 3.38, 8.48, 10.68)]
    front.insert(2, (5.93, 1.98, [(0.26, 2.39)], False))
    # Centre stair sash above the entry is narrower than the surround.
    elevation(6, 5.61, front)
    for edge, positions in [
        (5, [2.2, 6.02]),
        (7, [1.82, 5.84]),
        (4, [1.25]),
        (0, [1.54]),
    ]:
        elevation(edge, 5.61, [(x, 0.87, pair, False) for x in positions])
    for edge, xs in [
        (1, [1.4, 4.1, 7.55, 11.3]),
        (2, [1.48, 4.7]),
        (3, [2.0, 5.24, 8.62, 11.1]),
    ]:
        elevation(
            edge,
            3.27,
            [
                (
                    x,
                    0.9,
                    [(0.23, 2.32)] if edge == 3 and x == 8.62 else [(0.97, 2.29)],
                    False,
                )
                for x in xs
            ],
        )
    box = house.box
    box(-3.22, 2.96, -1.08, -0.72, 3.15, 5.59, "clapboard", BOARD, "ud")
    box(-4.15, -2.45, 2.85, 4.43, -0.33, 0.118, "stone", "#89877c")
    box(-3.85, -3.16, 2.98, 4.3, 0.114, 0.225, "stone", "#aaa69d")
    # Low four-plane hip. The ridge sits forward of the plan centre.
    A = (-6.05, -9.15, 5.65)
    B = (6.36, -9.15, 5.65)
    C = (6.36, -0.34, 5.65)
    D = (-6.05, -0.34, 5.65)
    L = (-2.77, -5.51, 7.34)
    R = (1.86, -5.51, 7.34)
    for p in [[A, B, R, L], [B, C, R], [C, D, L, R], [D, A, L]]:
        house.poly(p, "roof_asphalt", ROOF)
    box(-6.05, 6.36, -9.15, -0.34, 5.48, 5.647, "wood", WHITE, "u")
    # Long lower kitchen ell.
    for x, z, X, Z in [(-3.43, 3.29, -0.69, 4.97), (-0.69, 4.97, 3.18, 3.29)]:
        house.poly(
            [(x, -1, z), (X, -1, Z), (X, 12.5, Z), (x, 12.5, z)], "roof_asphalt", ROOF
        )
    house.poly(
        [(3.18, 12.26, 3.26), (-3.43, 12.26, 3.26), (-0.69, 12.26, 4.97)],
        "clapboard",
        BOARD,
    )
    box(-3.43, 3.18, -0.52, 12.5, 3.2, 3.29, "wood", WHITE, "u")
    box(-5.75, -5.08, -7.18, -6.44, 5.25, 7.24, "brick", "#744e3e")
    box(-5.8, -5.03, -7.23, -6.39, 7.2, 7.39, "brick", "#644538")
    box(-1.04, 1.36, -9.73, -8.81, -0.35, 0.125, "stone", "#848078")
    box(-0.97, 1.29, -9.42, -8.82, 0.12, 0.265, "stone", "#a29a8e")
    box(-1.05, 1.35, -9.04, -8.78, 2.4, 2.92, "wood", "#d7d8ce")
    box(-1.18, 1.48, -9.18, -8.79, 2.91, 3.04, "wood", SASH)
    for x in (-0.83, -0.39, 0.69, 1.13):
        box(x - 0.065, x + 0.065, -9, -8.69, 0.265, 2.46, "wood", WHITE)
    for x in (-0.62, 0.92):
        box(x - 0.16, x + 0.16, -8.84, -8.68, 0.28, 2.41, "wood", WHITE)
        box(x - 0.145, x + 0.145, -8.86, -8.83, 1, 2.29, "glass", GLASS)
    box(-0.32, 0.62, -8.84, -8.7, 0.27, 2.37, "wood", "#452727")
    box(-0.31, 0.61, -8.89, -8.83, 3.56, 5.12, "glass", GLASS)
    for x in (-0.58, 0.88):
        box(x - 0.22, x + 0.22, -8.91, -8.84, 3.55, 5.12, "metal", INK)
    if not lod:
        for x in (-0.31, 0.61):
            box(x - 0.055, x + 0.055, -8.95, -8.86, 3.51, 5.17, "wood", WHITE)
        for x in (-0.01, 0.31):
            box(x - 0.009, x + 0.009, -8.92, -8.88, 3.56, 5.12, "wood", WHITE)
        for z in (3.56, 3.82, 4.08, 4.34, 4.6, 4.86, 5.12):
            s = 0.04 if z in (3.56, 4.34, 5.12) else 0.009
            box(-0.305, 0.605, -8.934, -8.89, z - s, z + s, "wood", SASH)
        for x in (-0.62, 0.92):
            box(x - 0.012, x + 0.012, -8.897, -8.85, 1.01, 2.28, "wood", WHITE)
            for z in (1.33, 1.65, 1.97):
                box(
                    x - 0.15, x + 0.15, -8.9, -8.85, z - 0.012, z + 0.012, "wood", WHITE
                )
        for x in (-0.08, 0.38):
            for z in (0.41, 1.02, 1.79):
                box(x - 0.161, x + 0.161, -8.876, -8.83, z, z + 0.46, "wood", "#57322c")
        house.tube(
            (0.5, -8.87, 1.26),
            (0.5, -8.994, 1.26),
            0.039,
            0.052,
            10,
            "metal",
            "#ab8a54",
        )
        box(0.09, 0.21, -9.21, -9.02, 2.57, 2.82, "metal", INK)
        box(0.074, 0.226, -9.24, -9.2, 2.58, 2.75, "glass", "#ead4a7")
        box(0.04, 0.26, -9.27, -9.14, 2.74, 2.8, "metal", INK)
        box(-6, -5.74, -8.81, -7.62, 0.51, 1.08, "metal_panel", "#83857f")
        for y in (-8.6, -8.15, -7.82):
            house.tube(
                (-5.99, y, 1), (-5.99, y, 1.37), 0.024, slot="metal", color="#6a6d66"
            )
            house.tube(
                (-5.96, y, 1.36), (-6.08, y, 1.36), 0.1, slot="metal", color="#92958e"
            )
    m.add(house, yaw=angle)
