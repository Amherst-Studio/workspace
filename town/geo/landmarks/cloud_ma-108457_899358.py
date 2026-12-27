"""Twin dormer Cape. See out/research/ma-108457_899358.md for scan and design evidence."""

from math import atan2, hypot
from mesh import Mesh

IDS = ["ma-108457_899358"]
NAME = "twin_dormer_cape"


def build(b, lod, m, pieces):
    body = Mesh()
    siding, wall, trim, accent, roof = (
        "clapboard",
        "#c5c9bb",
        "#f4efdf",
        "#823831",
        "#605d5a",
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
                mid = z + (h - z) * 0.5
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
                for u in (l + w / 3, r - w / 3):
                    box(
                        u - 0.015,
                        u + 0.015,
                        0.062,
                        0.119,
                        z + 0.06,
                        h - 0.06,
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
        (0, 0),
        (10, 0),
        3.62,
        [
            (1, 1, 0.95, 2.49, 1),
            (2.65, 1, 0.95, 2.49, 1),
            (5, 1.06, 0.32, 2.48, 0),
            (7.35, 1, 0.95, 2.49, 1),
            (9, 1, 0.95, 2.49, 1),
        ],
    )
    elevation(
        (10, 9),
        (0, 9),
        3.84,
        [
            (1, 1.1, 1, 2.4, 1),
            (3.5, 1.8, 1.34, 2.46, 2),
            (6, 1, 0.18, 2.31, 0),
            (8.5, 1.4, 0.97, 2.4, 2),
        ],
    )
    elevation((0, 9), (0, 0), 3.62, [(2, 1, 1, 2.45, 1), (7, 1, 1, 2.45, 1)])
    face((10, 0, 3.18), (10, 9, 3.18), (10, 9, 3.62), (10, 0, 3.62))
    for x in (0, 10):
        g = [(x, 0, 3.62), (x, 4.45, 7.25), (x, 9, 3.84), (x, 9, 3.62)]
        face(*(g if x == 0 else g[::-1]))
        for y in (3.37, 5.48):
            box(x - 0.05, x + 0.05, y - 0.51, y + 0.51, 4.06, 5.48, "paint", trim)
            box(x - 0.064, x + 0.064, y - 0.42, y + 0.42, 4.15, 5.39, "glass", glass)
            box(x - 0.08, x + 0.08, y - 0.43, y + 0.43, 4.74, 4.8, "paint", trim)
    plane((0, 0, 3.62), (10, 0, 3.62), (10, 4.45, 7.25), (0, 4.45, 7.25))
    plane((0, 4.45, 7.25), (10, 4.45, 7.25), (10, 9, 3.84), (0, 9, 3.84))
    for x in (2.55, 6.71):
        box(x - 0.87, x + 0.87, 1, 3.2, 4.4, 5.89, siding, wall)
        face((x - 0.87, 1, 5.89), (x + 0.87, 1, 5.89), (x, 1, 6.57))
        for u in (x - 0.97, x + 0.97):
            l, r = sorted([(u, 5.82), (x, 6.57)])
            plane(
                (l[0], 0.84, l[1]),
                (r[0], 0.84, r[1]),
                (r[0], 3.69, r[1]),
                (l[0], 3.69, l[1]),
            )
        box(x - 0.56, x + 0.56, 0.91, 1.04, 4.56, 5.86, "paint", trim)
        box(x - 0.47, x + 0.47, 0.89, 0.94, 4.65, 5.77, "glass", glass)
        box(x - 0.48, x + 0.48, 0.86, 0.9, 5.18, 5.24, "paint", trim)
    # Low enclosed east sunroom
    elevation((10, 0), (12.6, 0), 3.18, [(1.3, 2, 0.87, 2.44, 3)])
    elevation(
        (12.6, 0),
        (12.6, 9),
        3.18,
        [(2, 2.7, 0.87, 2.44, 4), (5.3, 2.7, 0.87, 2.44, 4), (7.87, 1, 0.03, 2.14, 0)],
    )
    elevation((12.6, 9), (10, 9), 3.18, [(1.3, 1.3, 1.1, 2.44, 2)])
    plane((10, 0, 3.8), (12.6, 0, 3.18), (12.6, 9, 3.18), (10, 9, 3.8))
    face((10, 0, 3.18), (12.6, 0, 3.18), (10, 0, 3.8))
    face((10, 9, 3.18), (10, 9, 3.8), (12.6, 9, 3.18))
    box(5.24, 6.12, 5.6, 6.39, 5.6, 7.59, "brick", "#885240")
    box(5.17, 6.19, 5.54, 6.45, 7.59, 7.72, "concrete", stone)
    for j in range(3):
        box(
            4.05,
            5.95,
            -1.43 + j * 0.32,
            -1.11 + j * 0.32 if j < 2 else 0,
            -0.5,
            0.01 + 0.14 * j,
            "concrete",
            stone,
        )
    for x in (4.29, 5.92):
        box(x - 0.07, x + 0.07, -0.23, -0.01, 0.31, 2.65, "paint", trim)
    box(4.1, 6.1, -0.28, 0.02, 2.66, 2.9, "paint", trim)
    m.add(body, (-4.549, -6.283, 0), 0.3245)
