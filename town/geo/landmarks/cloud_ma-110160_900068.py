"""Panel Loft. Surveyed roof sections, designed elevations. See out/research/ma-110160_900068.md."""

NAME = "panel_loft"
IDS = ["ma-110160_900068"]
wall = "board_batten"
body = "#81453b"
trim = "#dfd7be"
accent = "#46584a"
roof = "#41665b"
roofslot = "roof_seam"
split = 0.62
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
                    0.1,
                    t + 0.9,
                    t + 1.09,
                    "metal",
                    "#b39558",
                )
                f.box(
                    l - 0.18, r + 0.18, -0.55, -0.01, -0.68, t - 0.07, "concrete", stone
                )
                trimbar(r + 0.14, r + 0.29, t + 1.63, t + 1.91, 0.17, "#f5d898")
                trimbar(r + 0.11, r + 0.32, t + 1.91, t + 1.98, 0.2, accent)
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

    # Loft ridge lies north of the cross shed. Clipped east aisle has its own shallow fall.
    elevation(
        (-7.75, 8.2),
        (-7.75, -3),
        6.62,
        [(x, t, 1.3, 1.6, 2) for x in (1.7, 5.6, 9.5) for t in (1.2, 4.25)],
    )
    elevation(
        (5, -3), (5, 8.2), 6.62, [(3.3, 4.5, 1.55, 1.45, 2), (8, 4.5, 1.55, 1.45, 2)]
    )
    elevation(
        (5, 8.2),
        (-7.75, 8.2),
        6.62,
        [(x, t, 1.38, 1.53, 3) for x in (1.6, 4.8, 8, 11.2) for t in (1.1, 4.12)],
    )
    elevation((-7.75, -3), (5, -3), 6.62, [])
    for x, s in [(-7.75, -1), (5, 1)]:
        face([(x, -3, 6.62), (x, 8.2, 6.62), (x, 2.25, 10.91)][::s])
        h.box(x - 0.08, x + 0.08, 1.44, 3.06, 7.36, 8.83, "wood", accent)
        for k in range(8):
            h.box(
                x - 0.115,
                x + 0.115,
                1.56,
                2.94,
                7.5 + k * 0.16,
                7.55 + k * 0.16,
                "metal",
                trim,
            )
    pitch((-8, -3.24, 6.6), (5.18, -3.24, 6.6), (5.18, 2.25, 10.91), (-8, 2.25, 10.91))
    pitch((-8, 2.25, 10.91), (5.18, 2.25, 10.91), (5.18, 8.44, 6.51), (-8, 8.44, 6.51))
    for j in range(9):
        for k in range(3):
            x = -7.5 + j * 1.36
            y = -3.05 + k * 1.32
            z = 10.99 + (y - 2.25) * 4.31 / 5.49
            face(
                [
                    (x, y, z),
                    (x + 1.31, y, z),
                    (x + 1.31, y + 1.27, z + 0.997),
                    (x, y + 1.27, z + 0.997),
                ],
                "glass",
                "#263747",
            )
    elevation((-7.75, -3), (-7.75, -8.2), 4.12, [(2.6, 1.62, 3.1, 1.1, 5)])
    elevation(
        (-7.75, -8.2),
        (5, -8.2),
        4.12,
        [
            (1.6, 1.36, 1.62, 1.45, 2),
            (6.35, 0.16, 4, 3.38, 0),
            (11, 1.36, 1.62, 1.45, 2),
        ],
    )
    face([(-7.75, -8.2, 4.12), (5, -8.2, 4.12), (-1.35, -8.2, 6.32)])
    for x, y, z, v in [(-7.92, -1.35, 4.09, 6.32), (-1.35, 5, 6.32, 4.12)]:
        pitch((x, -8.36, z), (y, -8.36, v), (y, -2.98, v), (x, -2.98, z))
    elevation((5, -8.2), (7.75, -8.2), 4.03, [(1.4, 1.75, 1.51, 0.94, 3)])
    elevation((7.75, 8.2), (5, 8.2), 4.03, [(1.36, 1.6, 1.51, 1, 3)])
    elevation(
        (7.75, -8.2),
        (7.75, 8.2),
        4.03,
        [
            (2.25, 0.16, 3.42, 3.13, 0),
            (6.55, 0.16, 3.42, 3.13, 0),
            (9.8, 1.42, 1.55, 1.25, 2),
            (12.9, 0.16, 1.12, 2.23, 0),
            (15, 1.42, 1.2, 1.25, 2),
        ],
    )
    pitch(
        (4.98, -8.31, 4.21),
        (7.95, -8.31, 3.94),
        (7.95, 8.3, 3.94),
        (4.98, 8.3, 4.21),
        "#827d71",
    )
    for y in (-7.9, -3.84, 0.48, 3.42, 6, 7.92):
        h.box(7.76, 7.92, y, y + 0.14, -0.24, 3.92, "wood", trim)
    h.box(7.72, 8.54, 3.61, 5.83, 2.71, 2.85, "metal", accent)

    m.add(h, yaw=0.083)
