"""Cross gable at the south court. See out/research/ma-108599_899389.md for scan and design evidence."""

from math import atan2, hypot
from mesh import Mesh

IDS = ["ma-108599_899389"]
NAME = "trail_cross_gable"


def build(b, lod, m, pieces):
    body = Mesh()
    siding, wall, trim, accent, roof = (
        "wall_shingle",
        "#788880",
        "#ebdcbb",
        "#563d31",
        "#555458",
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
                mid = z + (h - z) * 0.68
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
        (0, 0),
        (8.3, 0),
        3.8,
        [
            (1.32, 1.46, 1.01, 2.61, 2),
            (3.82, 2.37, 0.81, 2.61, 3),
            (6.78, 1.12, 0.2, 2.39, 0),
        ],
    )
    elevation((8.3, 0), (8.3, 1.5), 3.8, [(0.75, 0.62, 1.51, 2.52, 1)])
    elevation((8.3, 1.5), (9.8, 1.5), 4.66, [(0.74, 0.77, 1.26, 2.57, 1)])
    elevation(
        (9.8, 1.5),
        (9.8, 13.4),
        3.8,
        [
            (1.41, 1.46, 1, 2.6, 2),
            (4.91, 2.33, 0.97, 2.6, 3),
            (8.01, 1.14, 1.46, 2.6, 1),
            (10.43, 1.14, 1.46, 2.6, 1),
        ],
    )
    elevation(
        (9.8, 13.4),
        (0, 13.4),
        3.8,
        [(1.9, 2, 1.3, 2.51, 2), (4.23, 1, 0.18, 2.37, 0), (7.14, 2.6, 0.95, 2.54, 3)],
    )
    elevation(
        (0, 13.4),
        (0, 0),
        3.8,
        [
            (1.8, 1.5, 1, 2.6, 2),
            (4.31, 1.5, 1, 2.6, 2),
            (7.1, 1.06, 0.11, 2.33, 0),
            (10.9, 3.35, 0.81, 2.61, 4),
        ],
    )
    # Clipped corner under the right end of the south pitch
    plane((0, 0, 3.8), (8.3, 0, 3.8), (8.3, 1.5, 4.66), (0, 1.5, 4.66))
    plane((0, 1.5, 4.66), (9.8, 1.5, 4.66), (9.8, 6.32, 7.46), (0, 6.32, 7.46))
    plane((0, 6.32, 7.46), (9.8, 6.32, 7.46), (9.8, 10.3, 4.93), (0, 10.3, 4.93))
    plane((0, 10.3, 4.93), (9.8, 10.3, 4.93), (9.8, 13.4, 3.8), (0, 13.4, 3.8))
    face((8.3, 0, 3.8), (8.3, 1.5, 3.8), (8.3, 1.5, 4.66))
    face((0, 0, 3.8), (0, 6.32, 7.46), (0, 10.3, 4.93), (0, 13.4, 3.8))
    face(
        (9.8, 1.5, 3.8),
        (9.8, 13.4, 3.8),
        (9.8, 10.3, 4.93),
        (9.8, 6.32, 7.46),
        (9.8, 1.5, 4.66),
    )
    for x in (0, 9.8):
        for y in (5.56, 7.21):
            box(x - 0.06, x + 0.06, y - 0.59, y + 0.59, 4.15, 5.94, "paint", trim)
            box(x - 0.08, x + 0.08, y - 0.49, y + 0.49, 4.25, 5.84, "glass", glass)
            box(x - 0.1, x + 0.1, y - 0.51, y + 0.51, 5.26, 5.32, "paint", trim)
    box(1.14, 5.45, 0.23, 3.8, 3.91, 5.91, siding, wall)
    face((1.14, 0.23, 5.91), (5.45, 0.23, 5.91), (3.34, 0.23, 7.16))
    for u in (0.96, 5.63):
        l, r = sorted([(u, 5.65), (3.34, 7.16)])
        plane(
            (l[0], 0.07, l[1]),
            (r[0], 0.07, r[1]),
            (r[0], 5.77, r[1]),
            (l[0], 5.77, l[1]),
        )
    for x in (2.64, 4.04):
        box(x - 0.63, x + 0.63, 0.14, 0.26, 4.33, 5.93, "wood", trim)
        box(x - 0.54, x + 0.54, 0.11, 0.17, 4.43, 5.83, "glass", glass)
        box(x - 0.55, x + 0.55, 0.09, 0.12, 5.32, 5.39, "wood", trim)
    for j in range(4):
        box(
            5.48,
            8.08,
            -1.94 + j * 0.31,
            -1.63 + j * 0.31 if j < 3 else 0,
            -0.65,
            -0.28 + 0.15 * j,
            "stone",
            stone,
        )
    for x in (5.76, 7.81):
        box(x - 0.19, x + 0.19, -0.96, -0.56, 0.17, 1.03, "brick", "#875444")
        box(x - 0.12, x + 0.12, -0.87, -0.65, 1.03, 2.81, "wood", trim)
    box(5.29, 8.26, -1.24, 0.02, 2.81, 3.03, "wood", accent)
    m.add(body, (-2.52, -7.96, 0), 0.3069)
