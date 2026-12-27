"""Queen Anne north of the Federal house. Tour p21 shows enclosed porches,
south bay, clipped corner and attic pair. Back and north windows conjectural.
"""

from mesh import Mesh
from math import sin, cos, hypot, atan2

NAME = "cloud_ma_109572_899675"
IDS = ["ma-109572_899675"]
BOARD = "#deded6"
TRIM = "#edece5"
PANE = "#384242"
SLATE = "#6b705f"


def build(b, lod, m, pieces):
    a = 1.60006378
    r = [(x * cos(a) + y * sin(a), y * cos(a) - x * sin(a)) for x, y in b["ring"]]
    h = Mesh()
    box = h.box

    def elevation(i, top, courses):
        x, y = r[i]
        X, Y = r[(i + 1) % 12]
        w = Mesh()
        L = hypot(X - x, Y - y)

        def strip(l, u, z, t, d=0, col=BOARD, slot="clapboard"):
            w.poly([(l, d, z), (u, d, z), (u, d, t), (l, d, t)], slot, col)

        strip(0, L, -0.46, 0.31, 0, "#8d8c84", "stone")
        last = 0.31
        for z, t, row in courses:
            strip(0, L, last, z)
            end = 0
            for center, width in row:
                l = center - abs(width) / 2
                u = center + abs(width) / 2
                strip(end, l, z, t)
                door = width < 0
                strip(
                    l,
                    u,
                    z,
                    t,
                    0.12 if not lod else 0,
                    PANE if not door else TRIM,
                    "glass" if not door else "wood",
                )
                if lod:
                    end = u
                    continue
                for q in [l, u]:
                    w.box(q - 0.042, q + 0.042, -0.058, 0.143, z, t, "wood", TRIM, "b")
                w.box(
                    l - 0.04, u + 0.04, -0.098, 0.148, z - 0.074, z, "wood", TRIM, "b"
                )
                w.box(
                    l - 0.04, u + 0.04, -0.079, 0.145, t, t + 0.065, "wood", TRIM, "b"
                )
                if not lod and not door:
                    mid = z + 0.51 * (t - z)
                    w.box(
                        l, u, 0.055, 0.129, mid - 0.027, mid + 0.027, "wood", TRIM, "b"
                    )
                    if i == 10 and z > 3:
                        w.box(
                            l,
                            u,
                            -0.026,
                            0.11,
                            t - 0.064,
                            t - 0.008,
                            "wood",
                            "#948879",
                            "b",
                        )
                end = u
            strip(end, L, z, t)
            last = t
        strip(0, L, last, top)
        w.box(0, L, -0.097, 0.012, top - 0.133, top, "wood", TRIM, "bu")
        h.add(w, (x, y, 0), atan2(Y - y, X - x))

    def double(row):
        return [(0.97, 2.51, row), (4.04, 5.62, row)]

    # Glazed porches across the Common front, longer at ground level.
    elevation(
        10,
        6.13,
        [
            (0.39, 0.81, [(2.23, -0.83)]),
            (
                0.94,
                2.61,
                [
                    (0.56, 0.72),
                    (1.39, 0.61),
                    (2.23, -0.83),
                    (3.25, 0.78),
                    (4.2, 0.82),
                    (5.14, 0.82),
                    (6.03, 0.66),
                ],
            ),
            (
                4,
                5.85,
                [(0.69, 1.08), (1.96, 1.11), (3.24, 1.1), (4.52, 1.09), (5.79, 1.08)],
            ),
        ],
    )
    elevation(9, 6.17, double([(0.92, 1.29)]))
    elevation(8, 6.68, double([(0.98, 0.88)]))
    elevation(7, 6.7, double([(1.39, 0.9), (3.63, 0.84)]))
    elevation(6, 6.58, double([(0.68, 0.74)]))
    elevation(5, 6.56, double([(1.14, 0.89), (2.96, 0.89)]))
    elevation(4, 6.6, double([(0.46, 0.58)]))
    elevation(3, 6.76, double([(1.17, 1.61), (3.43, 0.88), (5.87, 0.86)]))
    elevation(2, 6.7, double([(1.13, 0.94), (2.68, 1.02), (4.14, 0.94)]))
    elevation(1, 6.64, double([(0.86, 0.89)]))
    elevation(0, 6.49, double([(1.01, 0.85), (2.79, 0.85)]))
    elevation(
        11,
        6.44,
        double([(1.12, 0.93), (3.32, 0.86), (6.04, 0.86), (9.83, 0.88), (13.69, 0.85)]),
    )

    # Main ridge and crossing pair of valleys. Separate rear porch and shed.
    def gable(l, u, y, Y, lo, peak, hi):
        for (x, z), (X, Z) in [(lo, peak), (peak, hi)]:
            h.poly([(x, y, z), (X, y, Z), (X, Y, Z), (x, Y, z)], "roof_asphalt", SLATE)
        for side, sign in [(y, 1), (Y, -1)]:
            h.poly(
                [
                    (l, side, 6.34),
                    (u, side, 6.34),
                    (u, side, hi[1]),
                    (peak[0], side, peak[1]),
                    (l, side, lo[1]),
                ][::sign],
                "clapboard",
                "#d1d0cb",
            )

    gable(-5.16, 4.76, -6.94, 5.72, (-5.16, 7.28), (-1.06, 11.26), (4.76, 6.46))
    h.extrude(
        [
            (-7.02, 6.43),
            (-2.64, 10.46),
            (1.66, 6.47),
            (1.66, 6.62),
            (-2.64, 10.63),
            (-7.02, 6.58),
        ],
        -5.56,
        4.72,
        "roof_asphalt",
        SLATE,
    )
    for x, s in [(-5.41, -1), (4.59, 1)]:
        h.poly(
            [(x, -6.96, 6.43), (x, 1.65, 6.43), (x, -2.64, 10.5)][::s],
            "clapboard",
            BOARD,
        )
    h.extrude(
        [(-9.09, 5.96), (-6.8, 6.43), (-6.8, 6.56), (-9.09, 6.12)],
        -2.11,
        4.78,
        "roof_asphalt",
        SLATE,
    )
    h.extrude(
        [(5.58, 8.42), (7.46, 6.49), (7.46, 6.68), (5.58, 8.62)],
        -4.57,
        4.78,
        "roof_asphalt",
        SLATE,
    )
    box(-4.58, 0.94, 7.12, 9.08, 6.6, 6.84, "roof_membrane", "#76736b")
    box(-2.13, 4.76, -9.08, -8.73, 5.95, 6.1, "wood", TRIM)
    box(-3.94, -1.84, -7.08, -6.85, 6.62, 6.79, "wood", TRIM)
    box(-2.81, -2.26, 0.28, 0.94, 9.16, 11.6, "brick", "#7e5446")
    for x in (-1.43, -0.2):
        box(x - 0.42, x + 0.42, -7.02, -6.91, 7.16, 8.82, "wood", TRIM)
        box(x - 0.34, x + 0.34, -7.05, -7, 7.24, 8.74, "glass", PANE)
        box(x - 0.35, x + 0.35, -7.08, -7.04, 7.98, 8.04, "wood", TRIM)
    box(-0.11, 0.74, -8.98, -8.69, 0.36, 2.55, "wood", TRIM)
    box(0.02, 0.61, -9, -8.93, 1.21, 2.36, "glass", PANE)
    for j, tread in enumerate((-0.076, 0.070, 0.215, 0.360)):
        box(
            -0.49 + j * 0.025,
            1.12 - j * 0.025,
            -10.15 + j * 0.34,
            -8.79 - j * 0.01,
            -0.47 + j * 0.13,
            tread,
            "stone",
            "#9c9b91",
        )
    # Projecting gable rake boards, louvred apex and the south attic pair.
    for x, z in [(-5.16, 7.28), (4.76, 6.46)]:
        h.tube(
            (x, -6.982, z), (-1.06, -6.982, 11.26), 0.109, n=6, slot="wood", color=TRIM
        )
    box(-1.42, -0.7, -7.03, -6.87, 9.59, 10.19, "wood", "#86867d")
    for z in (9.63, 9.76, 9.89, 10.02, 10.15):
        box(-1.47, -0.65, -7.094, -7, z, z + 0.052, "wood", TRIM)
    for y in (-3.14, -2.17):
        box(-5.64, -5.35, y - 0.39, y + 0.39, 7.13, 8.71, "wood", TRIM)
        box(-5.67, -5.61, y - 0.32, y + 0.32, 7.21, 8.63, "glass", PANE)
        box(-5.69, -5.65, y - 0.35, y + 0.35, 7.91, 7.98, "wood", TRIM)
    box(-5.52, -3.92, -6.92, -1.84, 6.33, 6.69, "wood", BOARD)
    box(-5.48, -3.91, -1.98, 1.63, 6.41, 6.58, "wood", BOARD)
    box(-4.49, 4.56, 5.61, 5.75, 6.16, 8.51, "clapboard", BOARD)
    box(-4.46, 0.81, 5.72, 7.25, 6.49, 6.81, "wood", TRIM)
    # Porch fascia and corner piers.
    for x in (-1.87, -0.58, 0.68, 1.98, 3.26, 4.55):
        box(x - 0.065, x + 0.065, -8.96, -8.79, 3.86, 5.96, "wood", TRIM)
    for z in (3.01, 3.89, 5.91):
        box(-1.94, 4.63, -9.02, -8.82, z, z + 0.091, "wood", "#cfcec6")
    if not lod:
        for x in (-0.094, 0.72):
            box(x - 0.055, x + 0.055, -9.03, -8.91, 0.371, 2.57, "wood", TRIM)
        box(-0.17, 0.8, -9.08, -8.94, 2.54, 2.66, "wood", TRIM)
        box(0.01, 0.62, -9.031, -8.98, 0.52, 1.09, "wood", "#d4d2c9")
        h.tube(
            (0.66, -9, 1.19),
            (0.66, -9.15, 1.19),
            0.043,
            0.052,
            slot="metal",
            color="#806947",
        )
        h.tube(
            (4.59, -9.04, -0.4), (4.59, -9.04, 6.06), 0.055, slot="metal", color=TRIM
        )
    # Raking verge under the exposed south plane and doubled porch trim.
    # Follow the underside of the shed through both returns and the rear wall.
    end = 8.42 - 1.60 * 1.93 / 1.88
    for x, base, sign in [(-4.50, 6.72, -1), (4.60, 6.42, 1)]:
        h.poly(
            [(x, 5.58, base), (x, 7.18, base), (x, 7.18, end), (x, 5.58, 8.42)][::sign],
            "clapboard",
            BOARD,
        )
    h.poly(
        [(4.60, 7.18, 6.49), (0.8, 7.18, 6.49), (0.8, 7.18, end), (4.60, 7.18, end)],
        "clapboard", BOARD,
    )
    h.poly(
        [
            (-4.48, 5.72, 6.69),
            (-4.48, 5.72, 7.89),
            (-4.48, 1.41, 7.89),
            (-4.48, 1.41, 6.69),
        ][::-1],
        "clapboard",
        BOARD,
    )
    box(-5.21, -4.4, 1.51, 5.73, 7.16, 7.36, "wood", TRIM)
    for y in (-7.01, 1.65):
        h.tube(
            (-5.57, y, 6.57), (-5.57, -2.64, 10.62), 0.082, n=6, slot="wood", color=TRIM
        )
    for x in (-1.89, 4.54):
        box(x - 0.09, x + 0.09, -9.045, -8.78, 0.29, 2.94, "wood", TRIM)
    for z in (0.94, 4.05):
        # Narrow diagonal light across the south-front corner.
        corner = Mesh()
        corner.box(-0.43, 0.43, -0.075, 0.063, z - 0.16, z + 1.78, "wood", TRIM)
        corner.box(-0.36, 0.36, -0.101, -0.061, z, z + 1.58, "glass", PANE)
        corner.box(-0.37, 0.37, -0.12, -0.096, z + 0.75, z + 0.804, "wood", TRIM)
        h.add(corner, (-3.93, -6.925, 0), -0.7854)
    if not lod:
        for x in (-0.4, 1.04):
            h.tube(
                (x, -9.16, -0.29),
                (x, -9.16, 1.24),
                0.021,
                slot="metal",
                color="#56514f",
            )
            h.tube(
                (x, -9.95, -0.4), (x, -9.95, 1.01), 0.021, slot="metal", color="#56514f"
            )
            h.tube(
                (x, -9.95, 1.01), (x, -9.16, 1.24), 0.024, slot="metal", color="#56514f"
            )
    bay = Mesh()
    bay.box(-0.443, 0.443, -0.048, 0.48, -0.41, 6.43, "clapboard", BOARD)
    bay.box(-0.48, 0.48, -0.14, 0.49, 6.38, 6.53, "wood", TRIM)
    h.add(bay, (-3.93, -6.925, 0), -0.7854)
    h.poly(
        [
            (4.58, 1.56, 6.41),
            (4.58, 5.61, 6.41),
            (4.58, 5.61, 6.66),
            (4.58, 1.56, 6.66),
        ],
        "wood",
        TRIM,
    )
    m.add(h, yaw=a)
