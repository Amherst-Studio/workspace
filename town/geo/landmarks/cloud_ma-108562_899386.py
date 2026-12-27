"""Court ranch with stepped hips. See out/research/ma-108562_899386.md for scan and design evidence."""

from math import atan2, hypot
from mesh import Mesh

IDS = ["ma-108562_899386"]
NAME = "court_ranch"


def build(b, lod, m, pieces):
    body = Mesh()
    siding, wall, trim, accent, roof = (
        "clapboard",
        "#b29976",
        "#f2e4c8",
        "#305951",
        "#615f5f",
    )
    glass = "#385566"
    stone = "#928b80"

    def face(*points, material=siding, color=wall):
        body.poly(points, material, color)

    def elevation(a, end, height, openings):
        # Local x along wall, negative y toward the viewer.
        dx, dy = end[0] - a[0], end[1] - a[1]
        length = hypot(dx, dy)
        side = Mesh()

        def panel(l, r, z, h, slot=siding, tint=wall, y=0):
            if r - l > 0.001 and h - z > 0.001:
                side.poly([(l, y, z), (r, y, z), (r, y, h), (l, y, h)], slot, tint)

        box = side.box
        cuts = {0, length}
        for x, w, z, h, n in openings:
            cuts.update([x - w / 2, x + w / 2])
        for l, r in zip(sorted(cuts), sorted(cuts)[1:]):
            base = -1.2
            for x, w, z, h, n in sorted(openings, key=lambda p: p[2]):
                if abs((l + r) / 2 - x) >= w / 2:
                    continue
                assert z >= base and h <= height
                panel(l, r, base, min(0.22, z), "concrete", stone)
                panel(l, r, max(0.22, base), z)
                base = h
            panel(l, r, base, 0.22, "concrete", stone)
            panel(l, r, max(0.22, base), height)
        box(0, length, -0.115, 0.04, height - 0.15, height, "paint", trim)
        for x, w, z, h, n in openings:
            l, r = x - w / 2, x + w / 2
            panel(
                l,
                r,
                z,
                h,
                "glass" if n > 0 else "metal_panel" if n < 0 else "wood",
                glass if n > 0 else accent,
                0.12,
            )
            if lod:
                panel(l - 0.07, r + 0.07, h, h + 0.06, "paint", trim, -0.05)
                continue
            for u in (l, r):
                box(u - 0.055, u + 0.055, -0.072, 0.128, z, h, "paint", trim)
            box(l - 0.09, r + 0.09, -0.095, 0.13, h, h + 0.085, "paint", trim)
            box(
                l - 0.09,
                r + 0.09,
                -0.14,
                0.135,
                z - 0.07,
                z,
                "concrete" if n <= 0 else "paint",
                stone if n <= 0 else trim,
            )
            if n > 0:
                for j in range(1, n):
                    u = l + w * j / n
                    box(
                        u - 0.028,
                        u + 0.028,
                        0.018,
                        0.123,
                        z + 0.01,
                        h - 0.01,
                        "paint",
                        trim,
                    )
                mid = z + (h - z) * 0.31
                box(
                    l + 0.05,
                    r - 0.05,
                    0.004,
                    0.115,
                    mid - 0.027,
                    mid + 0.027,
                    "paint",
                    trim,
                )

            elif n == 0:
                panel(l + 0.13, r - 0.13, z + 1, h - 0.16, "glass", glass, 0.093)
                for u in (l + 0.11, r - 0.11):
                    box(
                        u - 0.02,
                        u + 0.02,
                        0.05,
                        0.116,
                        z + 0.98,
                        h - 0.14,
                        "paint",
                        trim,
                    )
                for v in (z + 0.99, h - 0.15):
                    box(
                        l + 0.12,
                        r - 0.12,
                        0.048,
                        0.11,
                        v - 0.02,
                        v + 0.02,
                        "paint",
                        trim,
                    )
                box(
                    r - 0.19,
                    r - 0.14,
                    -0.035,
                    0.126,
                    z + 0.78,
                    z + 0.94,
                    "metal",
                    "#ccb073",
                )
                box(
                    l + 0.14, r - 0.14, 0.075, 0.122, z + 0.16, z + 0.69, "wood", accent
                )
                box(
                    r + 0.19,
                    r + 0.32,
                    -0.19,
                    0.02,
                    h - 0.39,
                    h - 0.14,
                    "lit_glass",
                    "#ffe4ac",
                )
                box(
                    r + 0.16, r + 0.35, -0.22, 0.03, h - 0.14, h - 0.09, "metal", accent
                )
            else:
                for j in range(1, 8):
                    v = z + j * (h - z) / 8
                    box(
                        l + 0.06,
                        r - 0.06,
                        0.07,
                        0.121,
                        v - 0.018,
                        v + 0.018,
                        "metal",
                        trim,
                    )
                for j in range(4):
                    u = l + 0.15 + j * (w - 0.2) / 4
                    panel(
                        u,
                        u + (w - 0.2) / 4 - 0.1,
                        z + 0.51 * (h - z),
                        z + 0.61 * (h - z),
                        "glass",
                        glass,
                        0.055,
                    )
        body.add(side, (*a, 0), atan2(dy, dx))

    def plane(*points):
        face(*points, material="roof_asphalt", color=roof)

    box = body.box
    elevation(
        (0, 2.2),
        (6.7, 2.2),
        3.31,
        [(1.52, 1.76, 1.2, 2.42, 2), (4.8, 2.35, 0.9, 2.42, 3)],
    )
    elevation((6.7, 2.2), (6.7, 0), 3.31, [(1, 0.91, 1.11, 2.36, 1)])
    elevation(
        (6.7, 0),
        (13.8, 0),
        3.31,
        [(1.17, 1, 0.19, 2.35, 0), (4.56, 3.87, 0.68, 2.49, 4)],
    )
    elevation(
        (13.8, 0),
        (13.8, 5.9),
        3.31,
        [(1.55, 1.86, 0.68, 2.49, 2), (4.48, 1.3, 1.47, 2.45, 2)],
    )
    elevation(
        (13.8, 5.9),
        (21.4, 5.9),
        3.31,
        [(1.24, 1, 0.05, 2.27, 0), (4.86, 4.4, 0.01, 2.51, -1)],
    )
    elevation(
        (21.4, 5.9),
        (21.4, 15.5),
        2.74,
        [(2.6, 1.69, 1.58, 2.45, 2), (6.38, 1.69, 1.58, 2.45, 2)],
    )
    elevation(
        (21.4, 15.5),
        (11.6, 15.5),
        2.74,
        [(1.55, 1.35, 1, 2.19, 2), (4.5, 1.35, 1, 2.19, 2), (7.84, 2.1, 0.74, 2.19, 3)],
    )
    elevation((11.6, 15.5), (11.6, 11.4), 2.74, [(2, 1.62, 1, 2.21, 2)])
    elevation(
        (11.6, 11.4),
        (0, 11.4),
        3.31,
        [
            (1.92, 2.6, 0.18, 2.46, 2),
            (5.5, 1.2, 1.45, 2.5, 2),
            (8.04, 1.46, 1, 2.4, 2),
            (10.3, 1.46, 1, 2.4, 2),
        ],
    )
    elevation(
        (0, 11.4),
        (0, 2.2),
        3.31,
        [(2.24, 1.35, 1.24, 2.44, 2), (6.85, 1.35, 1.24, 2.44, 2)],
    )
    # The valleys link the living room hip to the garage and low rear shed.
    A, B, C, D = (0, 2.2, 3.31), (6.7, 2.2, 3.31), (6.7, 0, 3.31), (13.8, 0, 3.31)
    E, F, G, H = (
        (13.8, 5.9, 3.31),
        (21.4, 5.9, 3.31),
        (21.4, 12.8, 3.31),
        (11.6, 12.8, 3.31),
    )
    I, J = (11.6, 11.4, 3.31), (0, 11.4, 3.31)
    P, Q, R, S = (3.8, 6.7, 5.68), (7.5, 6.7, 5.68), (10.2, 5, 5.04), (10.2, 3.55, 5.04)
    T, U, V = (13.8, 9.3, 4.35), (17.8, 9.3, 4.85), (19, 9.3, 4.85)
    for tri in [
        (A, B, Q),
        (A, Q, P),
        (A, P, J),
        (J, P, Q),
        (J, Q, I),
        (B, C, S),
        (C, D, S),
        (D, E, R),
        (D, R, S),
        (B, S, R),
        (B, R, Q),
        (Q, R, T),
        (R, E, T),
        (Q, T, I),
        (I, T, H),
        (H, T, U),
        (H, U, G),
        (U, V, G),
        (V, F, G),
        (E, F, V),
        (E, V, U),
        (E, U, T),
    ]:
        plane(*tri)
    plane(H, G, (21.4, 15.5, 2.74), (11.6, 15.5, 2.74))
    face((11.6, 11.4, 2.74), I, H, (11.6, 15.5, 2.74))
    face((21.4, 5.9, 2.74), (21.4, 15.5, 2.74), G, F)
    box(6.54, 9.09, -1.16, 0.01, 2.67, 2.85, "wood", trim)
    box(6.64, 9, -1.22, 0, -0.45, 0.16, "concrete", stone)
    for x in (6.81, 8.86):
        box(x - 0.06, x + 0.06, -1.09, -0.97, 0.16, 2.67, "wood", accent)
    box(4.8, 5.9, 7.24, 7.96, 4.72, 6.18, "brick", "#894f39")
    m.add(body, (-8.955, -9.98, 0), 0.2077)
