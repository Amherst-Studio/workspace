"""Forecourt repair shop. See out/research/ma-108414_899351.md for scan and design evidence."""

from math import atan2, hypot
from mesh import Mesh

IDS = ["ma-108414_899351"]
NAME = "forecourt_repair"


def build(b, lod, m, pieces):
    body = Mesh()
    siding, wall, trim, accent, roof = (
        "block",
        "#c8c4ae",
        "#35474b",
        "#974235",
        "#dedcd4",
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
                mid = z + (h - z) * 0.72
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
        face(*points, material="roof_membrane", color=roof)

    box = body.box
    # Apron slopes down to the paired lifts.
    elevation(
        (0, 0),
        (13.3, 0),
        4.68,
        [
            (1.55, 2.3, 0.71, 2.48, 3),
            (3.56, 1.05, -0.04, 2.26, 0),
            (6.6, 3.65, -0.09, 3.44, -1),
            (11, 3.65, -0.09, 3.44, -1),
        ],
    )
    elevation(
        (13.3, 0),
        (13.3, 11),
        4.2,
        [(2, 2, 2.2, 3.19, 4), (5.2, 2, 2.2, 3.19, 4), (9, 1.1, 0.09, 2.2, 0)],
    )
    elevation(
        (13.3, 11),
        (0, 11),
        4.2,
        [(2.2, 2.6, 1.9, 3, 4), (7, 2.6, 1.9, 3, 4), (11.4, 1.4, 1.25, 2.45, 2)],
    )
    elevation(
        (0, 11),
        (0, 0),
        4.2,
        [(2, 2.5, 1.7, 2.9, 4), (5.8, 2.5, 1.7, 2.9, 4), (9.3, 2, 0.71, 2.48, 3)],
    )
    plane((0, 0, 4.68), (13.3, 0, 4.68), (13.3, 11, 4.2), (0, 11, 4.2))
    face((0, 0, 4.2), (0, 0, 4.68), (0, 11, 4.2))
    face((13.3, 0, 4.2), (13.3, 11, 4.2), (13.3, 0, 4.68))
    box(-0.08, 13.38, -0.14, 0.17, 4.63, 4.89, "metal", accent)
    box(0.1, 4.43, -0.92, 0.02, 2.69, 2.86, "metal", accent)
    box(0.02, 13.28, -0.05, 0.01, 3.8, 3.98, "paint", accent)
    if not lod:
        for x in (4.46, 8.79, 13.08):
            body.tube(
                (x, -0.36, -0.3), (x, -0.36, 0.81), 0.087, slot="metal", color="#dbac42"
            )
        for j in range(9):
            box(8.95, 10.48, 10.99, 11.13, 1 + j * 0.1, 1.06 + j * 0.1, "metal", trim)
    m.add(body, (-4.998, -7.019, 0), 0.2605)
