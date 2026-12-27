"""Turn of the century house with stepped rear ell. See out/research/ma-108756_899223.md for scan and design evidence."""

from math import atan2, hypot
from mesh import Mesh

IDS = ["ma-108756_899223"]
NAME = "curve_ell"


def build(b, lod, m, pieces):
    body = Mesh()
    siding, wall, trim, accent, roof = (
        "clapboard",
        "#e0c597",
        "#f7f0da",
        "#394d44",
        "#826954",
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
                mid = z + (h - z) * 0.55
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
                box(
                    x - 0.018,
                    x + 0.018,
                    0.055,
                    0.119,
                    mid + 0.04,
                    h - 0.055,
                    "wood",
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
    # High gable and lower enclosed west aisle
    elevation((2.2, 0), (4.1, 0), 3.39, [(0.95, 0.98, 0.21, 2.4, 0)])
    elevation(
        (4.1, 0),
        (10.9, 0),
        5.93,
        [(x, 1.06, z, z + 1.76, 1) for x in (1.16, 3.43, 5.7) for z in (0.84, 3.75)],
    )
    elevation(
        (10.9, 0),
        (10.9, 8),
        7.06,
        [(x, 1.09, z, z + 1.76, 1) for x in (1.46, 4, 6.54) for z in (0.84, 3.75)],
    )
    elevation((2.2, 4.3), (2.2, 0), 3.39, [(2.28, 2.51, 0.88, 2.43, 3)])
    elevation((0, 4.3), (2.2, 4.3), 3.42, [(1.06, 1.23, 0.98, 2.46, 2)])
    elevation(
        (0, 8.8),
        (0, 4.3),
        3.42,
        [(1.29, 1.06, 0.06, 2.27, 0), (3.28, 1.22, 1, 2.45, 2)],
    )
    elevation((2.6, 8.8), (0, 8.8), 3.42, [(1.38, 1, 0.97, 2.48, 1)])
    elevation(
        (2.6, 18.3),
        (2.6, 8.8),
        3.35,
        [
            (1.37, 1, 0.95, 2.41, 1),
            (3.28, 1, 0.95, 2.41, 1),
            (6.38, 1.85, 1.22, 2.41, 2),
            (8.26, 1, 0.95, 2.41, 1),
        ],
    )
    elevation(
        (10.9, 8),
        (10.9, 18.3),
        4.27,
        [
            (1.14, 1.06, 0.24, 2.4, 0),
            (3.52, 1.3, 0.92, 2.6, 2),
            (6, 1.3, 0.92, 2.6, 2),
            (8.8, 1.06, 1.19, 2.6, 1),
        ],
    )
    elevation(
        (10.9, 18.3),
        (2.6, 18.3),
        3.35,
        [(1.36, 1.16, 1, 2.41, 1), (3.91, 1.16, 1, 2.41, 1), (6.66, 1.16, 1, 2.41, 1)],
    )
    for y in (0, 8):
        g = [(4.1, y, 5.93), (10.9, y, 5.93), (10.9, y, 7.06), (8.13, y, 8.79)]
        face(*(g if not y else g[::-1]))
    face((10.9, 8, 3.35), (4.1, 8, 3.35), (4.1, 8, 5.93), (10.9, 8, 5.93))
    face((4.1, 0, 3.35), (4.1, 0, 5.93), (4.1, 8, 5.93), (4.1, 8, 3.35))
    plane((4.1, 0, 5.93), (8.13, 0, 8.79), (8.13, 8, 8.79), (4.1, 8, 5.93))
    plane((8.13, 0, 8.79), (10.9, 0, 7.06), (10.9, 8, 7.06), (8.13, 8, 8.79))
    for y in (1.44, 3.87, 6.3):
        box(4.03, 4.12, y - 0.58, y + 0.58, 4.17, 5.54, "wood", trim)
        box(4.01, 4.08, y - 0.48, y + 0.48, 4.27, 5.44, "glass", glass)
        box(3.99, 4.05, y - 0.49, y + 0.49, 4.83, 4.9, "wood", trim)
    box(7.61, 8.65, -0.08, 0.04, 6.52, 7.61, "wood", trim)
    for j in range(8):
        box(7.71, 8.55, -0.11, -0.06, 6.62 + j * 0.11, 6.69 + j * 0.11, "metal", accent)
    # West cross wing
    plane((2.2, 0, 3.39), (4.1, 0, 4.12), (4.1, 4.3, 4.12), (2.2, 4.3, 3.39))
    face((2.2, 0, 3.39), (4.1, 0, 3.39), (4.1, 0, 4.12))
    plane((0, 4.3, 3.42), (4.1, 4.3, 3.42), (4.1, 6.42, 4.84), (0, 6.42, 4.84))
    plane((0, 6.42, 4.84), (4.1, 6.42, 4.84), (4.1, 8.8, 3.42), (0, 8.8, 3.42))
    face((0, 4.3, 3.42), (0, 6.42, 4.84), (0, 8.8, 3.42))
    face((4.1, 4.3, 3.42), (2.2, 4.3, 3.42), (4.1, 4.3, 4.12))
    # Shorter north ridge drops again behind the kitchen
    for start, end, peak in ((8, 14, 6.56), (14, 18.3, 5.76)):
        plane(
            (2.6, start, 3.35), (8.05, start, peak), (8.05, end, peak), (2.6, end, 3.35)
        )
        plane(
            (8.05, start, peak),
            (10.9, start, 4.27),
            (10.9, end, 4.27),
            (8.05, end, peak),
        )
    face((10.9, 14, 4.27), (8.05, 14, 5.76), (8.05, 14, 6.56))
    face((8.05, 14, 5.76), (2.6, 14, 3.35), (8.05, 14, 6.56))
    face((10.9, 18.3, 3.35), (2.6, 18.3, 3.35), (8.05, 18.3, 5.76), (10.9, 18.3, 4.27))
    box(7.4, 8.54, 18.27, 18.38, 3.69, 4.87, "wood", trim)
    box(7.51, 8.43, 18.33, 18.4, 3.81, 4.75, "glass", glass)
    box(2.07, 4.24, -1.28, 0.01, 2.78, 2.96, "wood", accent)
    box(2.04, 4.24, -1.32, 0, -0.46, 0.18, "stone", stone)
    box(2.05, 4.23, -1.65, -1.32, -0.45, 0.02, "stone", stone)
    for x in (2.26, 4.04):
        box(x - 0.08, x + 0.08, -1.18, -1.02, 0.37, 2.57, "wood", trim)
        for z in (0.18, 2.55):
            box(x - 0.12, x + 0.12, -1.22, -0.98, z, z + 0.22, "paint", trim)
    box(10.89, 11.98, 8.29, 10.05, -0.35, 0.21, "stone", stone)
    box(10.9, 12.1, 8.27, 10.07, 2.65, 2.82, "metal", accent)
    # Louver above the kitchen ridge and rain leader beside the side entry
    box(7.52, 8.65, 7.98, 8.09, 6.89, 7.91, "wood", trim)
    if not lod:
        for j in range(7):
            box(
                7.64, 8.53, 8.07, 8.14, 7 + j * 0.115, 7.08 + j * 0.115, "metal", accent
            )
        box(10.91, 11.01, 8.09, 8.19, 0.15, 4.17, "metal", trim)
        body.tube(
            (10.96, 8.14, 0.16), (11.27, 8.14, 0.08), 0.055, slot="metal", color=trim
        )
    m.add(body, (-6.178, -9.014, 0), 0.0168)
