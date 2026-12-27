"""Likely Burke Way. Measured stepped ridges, inferred duplex, designed entries and lap siding.
Survey geometry and evidence by elevation in out/research/ma-110535_899974.md.
"""

NAME = "cloud_ma-110535_899974"
IDS = ["ma-110535_899974"]
SIDING, COLOR, ROOF, DOOR, PANEL = (
    "clapboard",
    "#a9b5ae",
    "#837f75",
    "#394963",
    "#556579",
)
from math import atan2, hypot
from mesh import Mesh

TRIM = "#eee9d9"
IRON = "#384044"
GLASS = "#526879"


def build(b, lod, m, pieces):
    h = Mesh()

    def wall(start, end, height, openings, finish=SIDING, tone=COLOR):
        # Work along the outside edge, with reveals extending into the plan.
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = hypot(dx, dy)
        w = Mesh()

        def panel(a, b, z, t, y, slot, col):
            if b > a and t > z:
                w.poly([(a, y, z), (b, y, z), (b, y, t), (a, y, t)], slot, col)

        def bar(a, b, z, t, d=0.065, col=TRIM, slot="wood", back=0.085):
            w.box(a, b, -d, back, z, t, slot, col, skip="bdu" if slot == "wood" else "")

        upper = [q for q in openings if q[2] > 3]
        ceiling = 2.85 if upper else height
        panel(0, length, -1.2, 0.1, 0, "concrete", "#958f82")
        last = 0
        floor = 0.1
        for x, width, sill, head, kind in sorted(
            openings, key=lambda q: (q[2] > 3, q[0])
        ):
            if sill > 3 and floor < 1:
                panel(last, length, floor, ceiling, 0, finish, tone)
                last = 0
                floor, ceiling = ceiling, height
            a, c = x - width / 2, x + width / 2
            assert a >= last and c <= length and head <= height, (
                start,
                x,
                last,
                length,
            )
            panel(last, a, floor, ceiling, 0, finish, tone)
            panel(a, c, floor, sill, 0, finish, tone)
            panel(a, c, head, ceiling, 0, finish, tone)
            last = c
            door = kind == "door"
            glass = "#405362" if int(2 * x) % 3 == 0 else GLASS
            if lod:
                panel(
                    a,
                    c,
                    sill,
                    head,
                    0,
                    "wood" if door else "glass",
                    DOOR if door else glass,
                )
                panel(a - 0.07, c + 0.07, head, head + 0.09, -0.02, "wood", TRIM)
                if not door:
                    panel(x - 0.04, x + 0.04, sill, head, -0.02, "wood", TRIM)
                continue
            for left in [a - 0.07, c]:
                bar(left, left + 0.07, sill, head)
            bar(a - 0.085, c + 0.085, head, head + 0.092, 0.085)
            bar(
                a - 0.09,
                c + 0.09,
                sill - 0.06,
                sill,
                0.13,
                TRIM if not door else IRON,
                "metal",
            )
            if door:
                bar(a, c, sill, head, -0.048, DOOR, "wood", 0.11)
                panel(a + 0.13, c - 0.13, 1.25, head - 0.15, 0.03, "glass", glass)
                for z in [1.23, 1.58, head - 0.15]:
                    bar(a + 0.12, c - 0.12, z, z + 0.031, -0.012, TRIM, "wood", 0.043)
                for u in [a + 0.11, x - 0.016, c - 0.14]:
                    bar(u, u + 0.032, 1.24, head - 0.14, -0.009, TRIM, "wood", 0.04)
                for u in [a + 0.11, x + 0.04]:
                    bar(u, u + 0.31, 0.29, 0.91, -0.018, PANEL, "wood", 0.05)
                bar(c - 0.13, c - 0.07, 0.94, 1.14, 0.006, IRON, "metal", 0.05)
                bar(c - 0.23, c - 0.08, 1.02, 1.05, 0.075, "#be985d", "metal", 0.01)
                bar(c + 0.16, c + 0.3, 1.62, 1.94, 0.09, IRON, "metal")
                bar(
                    c + 0.17,
                    c + 0.29,
                    1.68,
                    1.88,
                    0.155,
                    "#ffe6b3",
                    "lit_glass",
                    -0.086,
                )
                bar(a - 0.29, c + 0.29, -0.25, 0.09, 1.04, "#b4afa3", "concrete", 0)
            else:
                panel(a, c, sill, head, 0.07, "glass", glass)
                for u in [a, c - 0.04]:
                    bar(u, u + 0.04, sill, head, 0.013)
                for z in [sill, head - 0.04]:
                    bar(a + 0.04, c - 0.04, z, z + 0.04, 0.013)
                mid = (sill + head) / 2
                bar(a + 0.04, c - 0.04, mid - 0.028, mid + 0.028, 0.022)
                for j in range(1, kind):
                    u = a + width * j / kind
                    bar(u - 0.035, u + 0.035, sill, head, 0.032)
                if sill > 3:
                    bar(a - 0.12, c + 0.12, head + 0.092, head + 0.15, 0.11, "#f6f3df")
        panel(last, length, floor, ceiling, 0, finish, tone)
        if not lod:
            for u in [0.012, length - 0.112]:
                bar(u, u + 0.1, 0.1, height, 0.045)
            bar(0.1, length - 0.1, height - 0.105, height, 0.055)
        h.add(w, (*start, 0), atan2(dy, dx))

    def roof(start, end, profile):
        # Closed roof section in metres from the local centreline.
        x, y = start
        dx, dy = end[0] - x, end[1] - y
        r = Mesh()
        r.extrude(
            profile + [(u, z - 0.13) for u, z in profile[::-1]],
            0,
            hypot(dx, dy),
            "roof_asphalt",
            ROOF,
        )
        if not lod:
            for u, z in (profile[0], profile[-1]):
                r.box(
                    -0.01,
                    hypot(dx, dy) + 0.01,
                    u - 0.035,
                    u + 0.035,
                    z - 0.17,
                    z + 0.01,
                    "metal",
                    TRIM,
                )
        h.add(r, (x, y, 0), atan2(dy, dx))

    def gable(start, end, base, rise, peak=0.5):
        x, y = start
        dx, dy = end[0] - x, end[1] - y
        h.poly(
            [(*start, base), (*end, base), (x + peak * dx, y + peak * dy, rise)],
            SIDING,
            COLOR,
        )

    # Low cross wing. The little northwest return sits under a shallow lean-to.
    A = (2.52, 3.68)
    B = (2.52, 8.41)
    C = (-6.24, 8.41)
    D = (-6.24, 6.19)
    E = (-7.95, 6.19)
    F = (-7.95, -6.06)
    G = (-3.56, -6.06)
    H = (-3.56, -7.47)
    I = (6.91, -7.47)
    J = (6.91, -3.62)
    K = (9.57, -3.62)
    L = (9.57, 3.68)
    wall(A, B, 2.64, [(2.68, 1.28, 0.84, 2.1, 2)])
    wall(
        B,
        C,
        2.64,
        [
            (1.62, 1.67, 0.78, 2.12, 2),
            (4.5, 0.97, 0.1, 2.16, "door"),
            (6.96, 1.26, 1, 2.1, 1),
        ],
    )
    gable(B, C, 2.64, 4.94)
    wall(C, D, 2.64, [(1, 0.76, 1.35, 2, 1)])
    wall(D, E, 2.45, [(0.8, 0.67, 1.4, 2, 1)])
    wall(
        E,
        F,
        2.5,
        [
            (1.7, 1.01, 1.01, 2.13, 1),
            (5.8, 1.7, 0.84, 2.1, 2),
            (9.62, 1.14, 0.83, 2.11, 1),
        ],
    )
    gable((-7.95, 3.12), F, 2.5, 4.94)
    wall(F, G, 2.55, [(2.25, 2.45, 0.61, 2.08, 3)])
    wall(G, H, 2.55, [(0.65, 0.48, 1.22, 1.96, 1)])
    h.poly([(*G, 2.55), (*H, 2.55), (*H, 2.79), (*G, 3.1)], SIDING, COLOR)
    h.poly([(*D, 2.45), (*E, 2.45), (*D, 2.72)], SIDING, COLOR)
    wall(
        H,
        (2.52, -7.47),
        2.79,
        [(1.71, 1.46, 0.86, 2.11, 2), (4.51, 1, 0.1, 2.18, "door")],
    )
    # North-south ridge cut by the west gable. Coordinates across it run westward.
    roof((-1.86, -1.52), (-1.86, 8.66), [(-4.62, 2.62), (0, 4.96), (4.62, 2.62)])
    roof((-8.21, -1.51), (2.55, -1.51), [(-4.78, 2.49), (0, 4.95), (4.86, 2.45)])
    roof((-3.79, -1.51), (2.53, -1.51), [(-6.24, 2.81), (-3.29, 3.37)])
    roof((-6.12, 2.67), (-6.12, 6.4), [(-0.14, 2.78), (2.05, 2.45)])
    # Stepped two-storey end and its projecting smaller gable.
    wall(
        (2.52, -7.47),
        I,
        5.16,
        [
            (0.95, 1, 0.1, 2.18, "door"),
            (3.11, 1.37, 0.82, 2.15, 2),
            (2.21, 1.96, 3.41, 4.78, 2),
        ],
    )
    gable((2.52, -7.47), I, 5.16, 6.42)
    wall(I, J, 5.16, [(1.94, 1.05, 1.08, 2.12, 1), (1.94, 1.05, 3.55, 4.79, 1)])
    wall(J, K, 5.32, [(1.34, 1.21, 0.76, 2.15, 1), (1.34, 1.21, 3.49, 4.8, 1)])
    wall(
        K,
        L,
        5.32,
        [
            (1.74, 1.48, 0.86, 2.12, 2),
            (5.63, 1.12, 1.25, 2.1, 1),
            (2, 1.19, 3.5, 4.74, 1),
            (5.38, 1.19, 3.5, 4.74, 1),
        ],
    )
    wall(
        L,
        A,
        5.32,
        [
            (1.67, 1.65, 0.81, 2.1, 2),
            (5.18, 1, 0.1, 2.17, "door"),
            (1.9, 1.31, 3.52, 4.83, 2),
            (5.22, 1.31, 3.52, 4.83, 2),
        ],
    )
    gable(L, A, 5.32, 7.25)
    gable((2.52, -3.62), K, 5.32, 7.25)
    h.poly(
        [
            (2.52, 3.68, 2.54),
            (2.52, -7.47, 2.54),
            (2.52, -7.47, 5.16),
            (2.52, 3.68, 5.32),
        ],
        SIDING,
        COLOR,
    )
    roof((6.04, -3.84), (6.04, 3.95), [(-3.78, 5.31), (0, 7.27), (3.75, 5.3)])
    roof((4.715, -7.78), (4.715, -2.45), [(-2.39, 5.15), (0, 6.42), (2.39, 5.15)])
    h.box(-0.24, 4.52, -8.76, -7.42, 2.39, 2.55, "roof_seam", "#576367")
    for x in [0.01, 2.22, 4.27]:
        h.box(x - 0.075, x + 0.075, -8.61, -8.46, -0.16, 2.39, "wood", TRIM)
        if not lod:
            for s in [-1, 1]:
                h.tube(
                    (x, -8.54, 1.99),
                    (x + s * 0.32, -8.54, 2.39),
                    0.053,
                    n=4,
                    slot="wood",
                    color=TRIM,
                )
            h.box(x - 0.12, x + 0.12, -8.66, -8.41, -0.24, 0.41, "stone", "#887769")
    if not lod:
        for y in [-3.24, 3.31]:
            h.box(9.56, 9.69, y, y + 0.088, 0.14, 5.36, "metal", TRIM)
        for x in [-1.86, 4.72, 6.04]:
            z = 4.16 if x < 0 else 5.6 if x < 5 else 6.32
            y = 8.44 if x < 0 else -7.5 if x < 5 else 3.71
            for j in range(5):
                h.box(
                    x - 0.27,
                    x + 0.27,
                    y - 0.03,
                    y + 0.03,
                    z + j * 0.066,
                    z + 0.04 + j * 0.066,
                    "metal",
                    IRON,
                )
    m.add(h, yaw=0.706242)
