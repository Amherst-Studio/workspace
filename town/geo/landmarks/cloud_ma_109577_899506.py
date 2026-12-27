"""South Common Georgian. Tour p41 grouped east sash, cornice, twin stacks.
North gable from historic image. Ell openings, south and service trim inferred.
"""

from math import sin, cos, atan2, hypot
from mesh import Mesh

NAME = "cloud_ma_109577_899506"
IDS = ["ma-109577_899506"]
MILK = "#ebe9e1"
TRIM = "#faf6e9"
BLUE = "#849196"
PANE = "#414e50"
TIN = "#e0e7e7"


def build(b, lod, m, pieces):
    a = 1.5863737
    r = [(x * cos(a) + y * sin(a), y * cos(a) - x * sin(a)) for x, y in b["ring"]]
    g = Mesh()
    box = g.box

    def wall(i, top, groups):
        x, y = r[i]
        X, Y = r[(i + 1) % 8]
        L = hypot(X - x, Y - y)
        w = Mesh()

        def face(l, h, z, t, color=MILK, d=0, slot="clapboard"):
            w.poly([(l, d, z), (h, d, z), (h, d, t), (l, d, t)], slot, color)

        face(0, L, -0.48, 0.31, "#97958e", 0, "stone")
        last = 0.0
        if i == 5:
            last = 3.24
            face(0, last, 0.31, 2.88)
        for center, count, levels in groups:
            wid = 2.45 if not count else count * 0.85 + (count - 1) * 0.06
            lo = center - wid / 2
            hi = center + wid / 2
            face(last, lo, 0.31, top)
            base = 0.31
            for sill, head in levels:
                if sill > base:
                    face(lo, hi, base, sill)
                if count:
                    face(lo, hi, sill, head, PANE, 0.109 if not lod else -0.02, "glass")
                    for side in (lo - 0.42, hi + 0.075):
                        face(side, side + 0.345, sill, head, BLUE, -0.051, "wood")
                    if not lod:
                        for j in range(count + 1):
                            q = lo + j * 0.91 - 0.03
                            w.box(
                                q - 0.044,
                                q + 0.044,
                                -0.06,
                                0.115,
                                sill,
                                head,
                                "wood",
                                TRIM,
                                "b",
                            )
                        w.box(
                            lo - 0.09,
                            hi + 0.09,
                            -0.12,
                            0.126,
                            sill - 0.072,
                            sill,
                            "wood",
                            TRIM,
                            "b",
                        )
                        w.box(
                            lo - 0.084,
                            hi + 0.084,
                            -0.08,
                            0.124,
                            head,
                            head + 0.076,
                            "wood",
                            TRIM,
                            "b",
                        )
                        for k in range(1, 6):
                            t = sill + (head - sill) * k / 6
                            e = 0.026 if k == 3 else 0.009
                            w.box(lo, hi, 0.068, 0.108, t - e, t + e, "wood", MILK, "b")
                        for j in range(count):
                            for u in (0.28, 0.57):
                                q = lo + j * 0.91 + u
                                w.box(
                                    q - 0.009,
                                    q + 0.009,
                                    0.078,
                                    0.106,
                                    sill + 0.018,
                                    head - 0.018,
                                    "wood",
                                    MILK,
                                    "b",
                                )
                else:
                    face(lo, hi, sill, head, TRIM, 0.105, "wood")
                base = head
            face(lo, hi, base, top)
            last = hi
        face(last, L, 0.31, top)
        for q in ((3.24 if i == 5 else 0), L - 0.17):
            w.box(q, q + 0.17, -0.048, 0.02, 0.33, top - 0.13, "wood", TRIM, "b")
        w.box(
            3.24 if i == 5 else 0, L, -0.105, 0.02, top - 0.12, top, "wood", MILK, "bu"
        )
        g.add(w, (x, y, 0), atan2(Y - y, X - x))

    rows = [(1.21, 2.72), (3.85, 5.34)]
    # Two pairs with independent shutter leaves with a single stair sash above the central door.
    wall(
        6,
        5.91,
        [
            (1.88, 1, rows),
            (3.62, 1, rows),
            (6.75, 0, [(0.36, 2.69)]),
            (9.87, 1, rows),
            (11.61, 1, rows),
        ],
    )
    wall(7, 5.91, [(2.72, 1, rows), (4.47, 1, rows), (8.16, 1, rows), (9.96, 1, rows)])
    wall(5, 5.91, [(5.2, 1, rows), (8.38, 1, rows), (12.96, 1, rows)])
    wall(0, 2.86, [(1.48, 1, [(1, 2.29)]), (3.57, 1, [(1, 2.29)])])
    wall(1, 2.85, [(q, 1, [(0.95, 2.35)]) for q in (1.78, 4.28, 7.44, 10.26)])
    wall(2, 2.85, [(1.73, 1, [(1.01, 2.34)]), (5.27, 1, [(1.01, 2.34)])])
    wall(3, 2.85, [(q, 1, [(1.02, 2.41)]) for q in (1.33, 4.37, 7.56)])
    wall(4, 2.85, [])
    # Gable-end walls step down behind the main block.
    for x, sgn in [(-6.119, -1), (7.365, 1)]:
        pts = [(x, -10.51, 5.9), (x, 1.53, 5.9), (x, -4.72, 9.22)]
        g.poly(pts[::sgn], "clapboard", MILK)
    box(-6.13, 7.37, 1.37, 1.57, 2.74, 5.94, "clapboard", MILK, "ud")
    for x, X, y, Y in [
        (-6.15, -4.58, 1.57, 4.83),
        (-4.58, 2.38, 1.57, 2.61),
        (2.38, 7.42, 1.57, 2.61),
    ]:
        box(x, X, y, Y, 2.8, 2.93, "roof_membrane", "#7f807c")
    g.extrude(
        [
            (-10.81, 5.78),
            (-4.72, 9.14),
            (1.74, 5.68),
            (1.74, 5.84),
            (-4.72, 9.28),
            (-10.81, 5.94),
        ],
        -6.33,
        7.56,
        "roof_seam",
        TIN,
    )
    for x in (-2.08, 3.52):
        box(x - 0.29, x + 0.29, -5.22, -4.52, 8.54, 9.91, "brick", "#825846")
        box(x - 0.36, x + 0.36, -5.29, -4.45, 9.87, 10.06, "brick", "#704c40")
    if not lod:
        for j in range(28):
            x = -6.12 + j * 0.494
            g.extrude(
                [
                    (-10.8, 5.929),
                    (-4.72, 9.269),
                    (1.73, 5.83),
                    (1.73, 5.87),
                    (-4.72, 9.31),
                    (-10.8, 5.97),
                ],
                x,
                x + 0.023,
                "roof_seam",
                "#bfc8c3",
            )
    # Perpendicular wing.
    for x, z, X, Z in [(-4.87, 2.91, -1.76, 5.21), (-1.76, 5.21, 2.56, 2.91)]:
        g.poly(
            [(x, 1.59, z), (X, 1.59, Z), (X, 14.44, Z), (x, 14.44, z)],
            "roof_asphalt",
            "#686866",
        )
    g.poly(
        [(2.37, 14.27, 2.83), (-4.63, 14.27, 2.83), (-1.76, 14.27, 5.21)],
        "clapboard",
        MILK,
    )
    box(-4.87, 2.56, 1.58, 14.44, 2.77, 2.915, "wood", MILK, "u")
    # Entrance surround.
    box(-0.86, 2.12, -11.68, -10.41, -0.39, 0.082, "stone", "#797777")
    box(-0.78, 2.04, -11.36, -10.46, 0.078, 0.225, "stone", "#999691")
    box(-0.68, 1.94, -11.05, -10.47, 0.22, 0.369, "stone", "#aba79d")
    box(-0.97, 2.23, -10.82, -10.45, 2.68, 3.08, "wood", MILK)
    box(-1.07, 2.33, -10.95, -10.42, 3.07, 3.21, "wood", TRIM)
    for x in (-0.61, -0.01, 1.27, 1.87):
        box(x - 0.085, x + 0.085, -10.67, -10.36, 0.37, 2.72, "wood", TRIM)
    box(0.08, 1.18, -10.5, -10.39, 0.38, 2.59, "wood", "#e4dccb")
    for x in (-0.31, 1.57):
        box(x - 0.2, x + 0.2, -10.49, -10.37, 1.09, 2.55, "glass", PANE)
    box(0.19, 1.07, -10.56, -10.5, 3.86, 5.32, "glass", PANE)
    for x in (-0.27, 1.18):
        box(x, x + 0.35, -10.59, -10.48, 3.85, 5.33, "wood", BLUE)
    # Sidelights, divided stair sash and panelled leaf.
    if not lod:
        for x in (-0.31, 1.57):
            box(x - 0.012, x + 0.012, -10.537, -10.47, 1.1, 2.53, "wood", TRIM)
            for z in (1.11, 1.39, 1.67, 1.95, 2.23, 2.52):
                box(
                    x - 0.202,
                    x + 0.202,
                    -10.55,
                    -10.48,
                    z - 0.012,
                    z + 0.012,
                    "wood",
                    TRIM,
                )
        for x in (0.37, 0.9):
            for z in (0.49, 1.22, 2.06):
                box(
                    x - 0.215,
                    x + 0.215,
                    -10.535,
                    -10.49,
                    z,
                    z + (0.38 if z > 2 else 0.61),
                    "wood",
                    "#ebdfcb",
                )
        g.tube(
            (0.16, -10.52, 1.32),
            (0.16, -10.653, 1.32),
            0.035,
            0.052,
            slot="metal",
            color="#8f7854",
        )
        for x in (0.19, 1.07):
            box(x - 0.044, x + 0.044, -10.62, -10.49, 3.8, 5.39, "wood", TRIM)
        for x in (0.48, 0.78):
            box(x - 0.009, x + 0.009, -10.584, -10.53, 3.84, 5.36, "wood", MILK)
        for z in (3.86, 4.1, 4.34, 4.59, 4.83, 5.07, 5.32):
            e = 0.03 if z in (3.86, 4.59, 5.32) else 0.01
            box(0.16, 1.1, -10.6, -10.55, z - e, z + e, "wood", TRIM)
        for x in (-6.18, 7.39):
            g.tube(
                (x, -10.48, -0.35), (x, -10.48, 5.87), 0.057, slot="metal", color=MILK
            )
        # Attic lights set into the two gable ends.
        for x, s in [(-6.12, -1), (7.37, 1)]:
            box(x - 0.05, x + 0.05, -5.36, -4.28, 6.35, 7.84, "wood", TRIM)
            box(x + s * 0.06, x + s * 0.04, -5.28, -4.36, 6.43, 7.76, "glass", PANE)
            box(x + s * 0.08, x + s * 0.05, -5.29, -4.35, 7.08, 7.14, "wood", TRIM)
    for x in (-0.61, -0.01, 1.27, 1.87):
        box(x - 0.11, x + 0.11, -10.72, -10.44, 2.51, 2.67, "wood", MILK)
        box(x - 0.105, x + 0.105, -10.701, -10.48, 0.365, 0.52, "wood", TRIM)
    box(-0.04, 1.29, -10.61, -10.35, 2.53, 2.675, "wood", MILK)
    m.add(g, yaw=a)
