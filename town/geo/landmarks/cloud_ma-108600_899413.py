"""Tall court workshop with rear lean-to. See out/research/ma-108600_899413.md for scan and design evidence."""

from math import atan2, hypot
from mesh import Mesh

IDS = ["ma-108600_899413"]
NAME = "court_workshop"


def build(b, lod, m, pieces):
    body = Mesh()
    siding, wall, trim, accent, roof = (
        "board_batten",
        "#914f43",
        "#e6dac5",
        "#384449",
        "#67686b",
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
        face(*points, material="roof_seam", color=roof)

    box = body.box
    elevation(
        (0, 0),
        (18, 0),
        6.52,
        [
            (2.2, 1.08, 0.07, 2.29, 0),
            (5.94, 4.21, 0.03, 4.36, -1),
            (10.2, 2.22, 1.3, 3.11, 3),
            (14.26, 4.21, 0.03, 4.36, -1),
        ]
        + [(x, 2.29, 4.92, 6.04, 3) for x in (2.2, 5.94, 10.2, 14.26)],
    )
    elevation(
        (18, 0),
        (18, 8),
        6.06,
        [(x, 1.65, z, z + 1.31, 2) for x in (1.52, 4, 6.48) for z in (1.49, 4.24)],
    )
    elevation(
        (0, 8),
        (0, 0),
        6.06,
        [
            (1.44, 1, 0.11, 2.27, 0),
            (4, 2, 1.15, 3, 3),
            (6.63, 1.53, 1.15, 3, 2),
            (4, 4.74, 4.4, 5.73, 6),
        ],
    )
    elevation(
        (18, 10),
        (0, 10),
        3.89,
        [
            (2, 2, 1.31, 2.68, 2),
            (6, 2, 1.31, 2.68, 2),
            (10.26, 2.58, 0.1, 2.96, -1),
            (14.91, 2, 1.31, 2.68, 2),
        ],
    )
    for x in (0, 18):
        g = [(x, 0, 6.06), (x, 0, 6.52), (x, 3.58, 8.77), (x, 8, 6.06)]
        face(*(g if x == 0 else g[::-1]))
        box(x - 0.09, x + 0.09, 3, 4.16, 6.58, 7.58, "metal", accent)
        if not lod:
            for j in range(7):
                box(
                    x - 0.12,
                    x + 0.12,
                    3.07,
                    4.09,
                    6.64 + j * 0.13,
                    6.68 + j * 0.13,
                    "paint",
                    trim,
                )
        box(x - 0.048, x + 0.048, 7.98, 9.99, -1.18, 3.89, siding, wall)
        gutter = [(x, 8, 3.89), (x, 8, 4.08), (x, 10, 3.89)]
        face(*(gutter if x == 0 else gutter[::-1]))
        box(x - 0.072, x + 0.072, 8.52, 9.48, 1.42, 2.72, "paint", trim)
        box(x - 0.088, x + 0.088, 8.61, 9.39, 1.5, 2.64, "glass", glass)
    plane((0, 0, 6.52), (18, 0, 6.52), (18, 3.58, 8.77), (0, 3.58, 8.77))
    plane((0, 3.58, 8.77), (18, 3.58, 8.77), (18, 8, 6.06), (0, 8, 6.06))
    face((18, 8, 3.89), (0, 8, 3.89), (0, 8, 6.06), (18, 8, 6.06))
    plane((0, 8, 4.08), (18, 8, 4.08), (18, 10, 3.89), (0, 10, 3.89))
    for x in (6.52, 14.61):
        box(x - 0.52, x + 0.52, 2.27, 3.46, 7.8, 9.86, "metal_panel", trim)
        box(x - 0.61, x + 0.61, 2.18, 3.55, 9.86, 10.01, "metal", accent)
    for x in (0.13, 3.36, 8.54, 11.76, 17.87):
        box(x - 0.09, x + 0.09, -0.098, 0.01, 0.2, 6.36, "wood", trim)
    box(1, 3.22, -0.83, 0.04, 2.62, 2.81, "metal", accent)
    m.add(body, (-8.108, -6.331, 0), 0.1559)
