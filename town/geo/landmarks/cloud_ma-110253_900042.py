"""West Pediment. Surveyed roof sections, designed elevations. See out/research/ma-110253_900042.md."""

NAME = "west_pediment"
IDS = ["ma-110253_900042"]
wall = "clapboard"
body = "#eae6d6"
trim = "#fff9eb"
accent = "#284942"
roof = "#898888"
roofslot = "roof_asphalt"
split = 0.5
from math import atan2, hypot
from mesh import Mesh


def build(b, lod, m, pieces):
    h = Mesh()
    glass = "#354e5b"
    stone = "#918979"

    def face(points, material=wall, colour=body):
        h.poly(points, material, colour)

    def elevation(a, b, z, openings, base=0.16):
        """Opening schedule in viewer's coordinates: centre, sill, width, height, divisions."""
        f = Mesh()
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)

        def panel(l, r, bottom, top, y=0, slot=wall, col=body):
            if top - bottom > 0.001 and r - l > 0.001:
                f.poly(
                    [(l, y, bottom), (r, y, bottom), (r, y, top), (l, y, top)],
                    slot,
                    col,
                )

        def trimbar(l, r, bot, top, depth=0.09, c=trim):
            f.box(l, r, -depth, 0.01, bot, top, "paint", c)

        panel(0, length, -1.2, base, 0, "stone", stone)
        cuts = sorted(
            {0, length, *[x + s * w / 2 for x, t, w, v, n in openings for s in (-1, 1)]}
        )
        for l, r in zip(cuts, cuts[1:]):
            low = base
            for x, t, w, v, n in sorted(openings, key=lambda q: q[1]):
                if abs((l + r) / 2 - x) < w / 2:
                    panel(l, r, low, t)
                    low = t + v
            panel(l, r, low, z)
        for x, t, w, v, n in openings:
            l, r = x - w / 2, x + w / 2
            u = t + v
            panel(l, r, t, u, 0.105, "glass" if n else "wood", glass if n else accent)
            if lod:
                continue
            for edge in (l, r):
                f.box(
                    edge - 0.045,
                    edge + 0.045,
                    -0.075,
                    0.115,
                    t + 0.02,
                    u - 0.015,
                    "wood",
                    trim,
                )
            f.box(
                l - 0.09,
                r + 0.09,
                -0.145,
                0.13,
                t - 0.065,
                t + 0.02,
                "stone" if not n else "wood",
                trim,
            )
            f.box(l - 0.08, r + 0.08, -0.105, 0.12, u - 0.015, u + 0.095, "wood", trim)
            if n:
                for j in range(1, n):
                    p = l + j * w / n
                    f.box(
                        p - 0.024,
                        p + 0.024,
                        0.024,
                        0.11,
                        t + 0.02,
                        u - 0.015,
                        "wood",
                        trim,
                    )
                f.box(
                    l + 0.045,
                    r - 0.045,
                    0.012,
                    0.106,
                    t + v * split - 0.026,
                    t + v * split + 0.026,
                    "wood",
                    trim,
                )
            else:
                f.box(
                    l + 0.13,
                    r - 0.13,
                    0.065,
                    0.1,
                    t + v * 0.52,
                    u - 0.17,
                    "glass",
                    glass,
                )
                for j in range(1, 4):
                    p = l + 0.13 + (w - 0.26) * j / 4
                    f.box(
                        p - 0.018,
                        p + 0.018,
                        0.04,
                        0.09,
                        t + v * 0.52 + 0.01,
                        u - 0.18,
                        "wood",
                        accent,
                    )
                for p in [l + w * 0.27, r - w * 0.27]:
                    f.box(
                        p - w * 0.18,
                        p + w * 0.18,
                        0.068,
                        0.1,
                        t + 0.14,
                        t + v * 0.43,
                        "wood",
                        accent,
                    )
                f.box(
                    r - 0.135,
                    r - 0.09,
                    -0.04,
                    0.092,
                    t + 0.9,
                    t + 1.09,
                    "metal",
                    "#b39558",
                )
                f.box(
                    l - 0.18, r + 0.18, -0.55, -0.01, -0.68, t - 0.07, "concrete", stone
                )
                trimbar(r + 0.14, r + 0.29, t + 1.63, t + 1.91, 0.26, "#f5d898")
                trimbar(r + 0.11, r + 0.32, t + 1.91, t + 1.98, 0.29, accent)
        if not lod:
            trimbar(0.012, 0.11, base + 0.01, z - 0.15)
            trimbar(length - 0.11, length - 0.012, base + 0.02, z - 0.16)
            trimbar(0.005, length - 0.005, z - 0.14, z, 0.12)
        h.add(f, (*a, 0), atan2(dy, dx))

    def pitch(a, b, c, d, col=roof):
        face([a, b, c, d], roofslot, col)
        if not lod:
            for p, q in [(a, b), (b, c), (c, d), (d, a)]:
                face([p, (*p[:2], p[2] - 0.12), (*q[:2], q[2] - 0.12), q], "wood", trim)

    # Greek Revival street gable. Deep cornice and broad flat pilasters below the pediment.
    elevation(
        (-15.4, 3.3),
        (-15.4, -4.5),
        5.97,
        [
            (1.64, 0.16, 1.12, 2.27, 0),
            (3.94, 0.73, 1.15, 1.83, 2),
            (6.28, 0.73, 1.15, 1.83, 2),
        ]
        + [(x, 3.55, 1.15, 1.68, 2) for x in (1.64, 3.94, 6.28)],
    )
    for y in (-4.49, 2.92, 0.54, 2.51):
        w = 0.36 if y < 0 or y > 2.8 else 0.28
        z = 5.53 if w > 0.3 else 2.69
        h.box(-15.58, -15.35, y, y + w, -0.25, z, "wood", trim)
        for t in (0.1, z - 0.17):
            h.box(-15.63, -15.38, y - 0.065, y + w + 0.065, t, t + 0.16, "wood", trim)
    h.box(-15.83, -15.36, 0.32, 2.99, 2.7, 2.92, "wood", trim)
    h.box(-15.53, -15.41, 1.02, 2.29, 2.49, 2.67, "glass", glass)
    h.box(-15.62, -15.38, -4.61, 3.41, 5.55, 5.93, "wood", trim)
    for x, s in [(-15.4, -1), (-6.2, 1)]:
        face([(x, -4.5, 5.97), (x, 3.3, 5.97), (x, -1.4, 8.3)][::s])
        h.box(x - 0.06, x + 0.06, -1.95, -0.85, 6.4, 7.28, "wood", trim)
        for k in range(6):
            h.box(
                x - 0.09,
                x + 0.09,
                -1.85,
                -0.95,
                6.52 + k * 0.11,
                6.58 + k * 0.11,
                "metal",
                accent,
            )
    for y, v, z, u in [(-4.78, -1.4, 5.81, 8.3), (-1.4, 3.58, 8.3, 5.85)]:
        pitch((-15.76, y, z), (-6.05, y, z), (-6.05, v, u), (-15.76, v, u))
    elevation(
        (-15.4, -4.5),
        (-6.2, -4.5),
        5.97,
        [(x, t, 1.06, 1.72, 2) for x in (1.3, 3.53, 5.69, 7.92) for t in (0.78, 3.54)],
    )
    elevation(
        (-6.2, 3.3),
        (-15.4, 3.3),
        5.97,
        [(x, t, 1.16, 1.72, 2) for x in (1.9, 4.6, 7.3) for t in (0.78, 3.54)],
    )
    elevation(
        (-6.2, -4.5),
        (-6.2, 3.3),
        5.97,
        [(0.93, 1.04, 0.87, 1.52, 2), (0.93, 3.65, 0.87, 1.52, 2)],
    )
    # Long service range. The dark connector ends at the change of roofing.
    for x, a, c in [(-6.2, 4.6, "#58565a"), (4.6, 16.9, "#928f89")]:
        pitch((x, -2.78, 3.61), (a, -2.78, 3.61), (a, -0.59, 5.31), (x, -0.59, 5.31), c)
        pitch((x, -0.59, 5.31), (a, -0.59, 5.31), (a, 3.46, 3.18), (x, 3.46, 3.18), c)
    elevation(
        (-6.2, -2.6),
        (16.9, -2.6),
        3.72,
        [
            (1.9, 0.16, 1.05, 2.13, 0),
            (4.55, 0.95, 1.32, 1.44, 2),
            (7.1, 0.95, 1.32, 1.44, 2),
            (9.6, 0.95, 1.32, 1.44, 2),
            (13.5, 0.16, 3.27, 2.54, 0),
            (18.1, 0.16, 3.27, 2.54, 0),
            (21.6, 1.2, 1.21, 1.16, 2),
        ],
    )
    elevation(
        (16.9, 3.3),
        (-6.2, 3.3),
        3.28,
        [(x, 1.12, 1.55, 1.28, 2) for x in (2, 5.1, 9.5, 15.4, 18.1, 21.5)]
        + [(12.4, 0.16, 1, 2.14, 0)],
    )
    elevation(
        (16.9, -2.6),
        (16.9, 3.3),
        3.28,
        [(1.56, 1.23, 1.36, 1.2, 2), (4.34, 1.23, 1.36, 1.2, 2)],
    )
    face(
        [
            (16.915, -2.6, 3.28),
            (16.915, 3.3, 3.28),
            (16.915, -0.59, 5.31),
            (16.915, -2.6, 3.72),
        ]
    )
    h.box(-5.55, -3.1, -3.36, -2.57, 2.59, 2.76, "wood", accent)
    for x in (7.3, 11.9):
        h.box(x - 0.04, x + 0.04, -2.69, -2.61, 0.22, 2.67, "wood", trim)

    m.add(h, yaw=0.051)
