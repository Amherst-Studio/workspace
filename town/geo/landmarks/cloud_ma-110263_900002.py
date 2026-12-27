"""Garden Cross. Surveyed roof sections, designed elevations. See out/research/ma-110263_900002.md."""

NAME = "garden_cross"
IDS = ["ma-110263_900002"]
wall = "brick"
body = "#a16a52"
trim = "#eee2ca"
accent = "#305468"
roof = "#47484c"
roofslot = "roof_asphalt"
split = 0.32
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

    # Off-centre ridge. The projecting west gable overlaps the main slope.
    for a, c, z, u in [(-4.81, 0.89, 3.02, 5.82), (0.89, 5.27, 5.82, 3.65)]:
        pitch((a, -9.08, z), (c, -9.08, u), (c, 9, u), (a, 9, z))
    elevation(
        (5.1, -8.9),
        (5.1, 8.8),
        3.7,
        [
            (1.73, 1.14, 1.78, 1.1, 2),
            (5.26, 1.14, 1.78, 1.1, 2),
            (8.15, 0.16, 0.99, 2.12, 0),
            (10.6, 1.45, 2.24, 0.78, 3),
            (15, 0.71, 3.68, 1.58, 4),
        ],
    )
    for y, s in [(-8.9, 1), (8.8, -1)]:
        face(
            [(-4.6, y, 3.14), (5.1, y, 3.14), (5.1, y, 3.7), (0.89, y, 5.82)][::s],
            "wall_shingle",
            trim,
        )
        for k in range(7):
            h.box(
                0.23,
                1.55,
                y - 0.08,
                y + 0.08,
                4.08 + k * 0.106,
                4.134 + k * 0.106,
                "metal",
                accent,
            )
    elevation(
        (5.1, 8.8),
        (-4.6, 8.8),
        3.14,
        [
            (2.2, 1.25, 1.7, 0.97, 2),
            (5.16, 0.16, 1, 2.17, 0),
            (7.52, 1.07, 1.9, 1.13, 2),
        ],
    )
    elevation(
        (-4.6, -8.9),
        (5.1, -8.9),
        3.14,
        [(2.3, 0.98, 2, 1.37, 2), (6.66, 0.98, 2, 1.37, 2)],
    )
    elevation((-4.6, 8.8), (-4.6, 4.1), 3.14, [(2.35, 0.82, 3.12, 1.53, 3)])
    elevation(
        (-4.6, -2),
        (-4.6, -8.9),
        3.14,
        [(1.86, 1.09, 1.87, 1.29, 2), (5.06, 1.09, 1.87, 1.29, 2)],
    )
    elevation((-4.6, 4.1), (-5.9, 4.1), 3.22, [])
    elevation((-5.9, -2), (-4.6, -2), 3.42, [])
    elevation(
        (-5.9, 4.1),
        (-5.9, -2),
        3.22,
        [(2.25, 0.16, 1.12, 2.16, 0), (4.64, 0.58, 2.31, 1.79, 3)],
    )
    face(
        [(-5.9, 4.1, 3.22), (-5.9, -2, 3.22), (-5.9, -2, 3.42), (-5.9, 0.43, 4.96)],
        "board_batten",
        accent,
    )
    for y, v, z, u in [(-2.16, 0.43, 3.36, 4.96), (0.43, 4.25, 4.96, 3.18)]:
        pitch((-6.16, y, z), (-0.71, y, z), (-0.71, v, u), (-6.16, v, u))
    h.box(-6.99, -5.87, 0.79, 3.62, 2.63, 2.77, "wood", trim)
    h.box(-6.98, -6.86, 0.81, 3.6, 2.54, 2.67, "wood", accent)
    for k in range(5):
        y = 2.84 + k * 0.155
        h.box(-6.82, -6.69, y, y + 0.077, -0.12, 2.63, "wood", accent)
    h.box(-6.93, -5.92, 0.84, 3.56, -0.32, 0.075, "concrete", stone)
    for j in range(3):
        for k in range(9):
            x = 1.14 + j * 1.28
            y = -7.48 + k * 1.64
            z = 5.91 - (x - 0.89) * 2.17 / 4.38
            face(
                [
                    (x, y, z),
                    (x + 1.23, y, z - 0.609),
                    (x + 1.23, y + 1.59, z - 0.609),
                    (x, y + 1.59, z),
                ],
                "glass",
                "#233142",
            )
    # Cheek boards close the two short returns at the roof intersection.
    face(
        [(-5.9, -2, 3.42), (-4.6, -2, 3.42), (-4.6, -2, 3.46), (-5.9, -2, 3.46)],
        "wood",
        trim,
    )
    face(
        [(-4.6, 4.1, 3.22), (-5.9, 4.1, 3.22), (-5.9, 4.1, 3.26), (-4.6, 4.1, 3.26)],
        "wood",
        trim,
    )
    h.box(-6.07, -5.88, -1.52, 3.32, 3.56, 3.65, "wood", trim)

    m.add(h, yaw=0.048)
