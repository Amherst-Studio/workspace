"""Twin Dormers. Surveyed roof sections, designed elevations. See out/research/ma-110161_900094.md."""

NAME = "twin_dormers"
IDS = ["ma-110161_900094"]
wall = "wall_shingle"
body = "#8c9caa"
trim = "#faf5e4"
accent = "#924733"
roof = "#68676b"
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

    # Asymmetric Cape section and two pale east dormers.
    elevation(
        (5, -1),
        (5, 11.3),
        3.62,
        [
            (2.45, 0.76, 1.28, 1.56, 2),
            (4.7, 0.76, 1.15, 1.56, 2),
            (6.48, 0.17, 1.04, 2.15, 0),
            (8.25, 0.76, 1.15, 1.56, 2),
            (10.55, 0.76, 1.28, 1.56, 2),
        ],
    )
    elevation(
        (5, 11.3),
        (-3.5, 11.3),
        3.62,
        [
            (1.8, 0.78, 1.15, 1.57, 2),
            (4.1, 0.78, 1.15, 1.57, 2),
            (6.83, 0.78, 1.15, 1.57, 2),
        ],
    )
    elevation(
        (-3.5, 11.3),
        (-3.5, -1),
        5.45,
        [(x, t, 1.25, 1.36, 2) for x in (1.65, 4.33, 8, 10.6) for t in (0.94, 3.42)],
    )
    for y, s in [(11.3, -1), (-1, 1)]:
        face([(-3.5, y, 3.62), (5, y, 3.62), (0.94, y, 7.08), (-3.5, y, 5.45)][::s])
    elevation((-3.5, -1), (5, -1), 3.62, [])
    pitch(
        (-3.67, -1.1, 5.41),
        (0.94, -1.1, 7.08),
        (0.94, 11.46, 7.08),
        (-3.67, 11.46, 5.41),
    )
    pitch(
        (0.94, -1.1, 7.08), (5.23, -1.1, 3.53), (5.23, 11.46, 3.53), (0.94, 11.46, 7.08)
    )
    for y in (1.53, 8.54):
        elevation(
            (4.88, y - 0.94),
            (4.88, y + 0.94),
            5.76,
            [(0.94, 4.04, 1.06, 1.44, 2)],
            3.68,
        )
        face(
            [(4.88, y - 0.94, 5.76), (4.88, y + 0.94, 5.76), (4.88, y, 6.49)],
            "wood",
            trim,
        )
        for s in [-1, 1]:
            v = y + s * 0.94
            face([(4.88, v, 3.69), (4.88, v, 5.76), (2.45, v, 5.76)][::-s])
            a, c = sorted([y, y + s * 1.06])
            z = 6.49 - abs(a - y) * 0.74
            u = 6.49 - abs(c - y) * 0.74
            pitch((1.53, a, z), (5.03, a, z), (5.03, c, u), (1.53, c, u))
    # Side entry into the yard and lower south ell.
    elevation(
        (3.2, -11.9),
        (3.2, -1),
        2.61,
        [(2.1, 0.91, 1.62, 1.2, 2), (5, 0.16, 1, 2.08, 0), (8.4, 0.86, 2.12, 1.27, 3)],
    )
    elevation(
        (-3.8, -11.9),
        (3.2, -11.9),
        2.61,
        [(1.7, 0.85, 1.16, 1.34, 2), (5.3, 0.85, 1.16, 1.34, 2)],
    )
    elevation(
        (-3.8, -1),
        (-3.8, -11.9),
        2.61,
        [(1, 1.16, 1.14, 0.94, 2), (7, 0.8, 1.44, 1.36, 2), (9.5, 0.8, 1.44, 1.36, 2)],
    )
    face([(-3.8, -11.9, 2.61), (3.2, -11.9, 2.61), (-0.13, -11.9, 5.65)])
    for a, c, z, u in [(-3.94, -0.13, 2.54, 5.65), (-0.13, 3.34, 5.65, 2.54)]:
        pitch((a, -12.06, z), (c, -12.06, u), (c, -0.96, u), (a, -0.96, z))
    elevation((-6.8, -3.1), (-6.8, -6.3), 2.84, [(1.6, 0.16, 1, 2.1, 0)])
    for y, s in [(-3.1, -1), (-6.3, 1)]:
        elevation(
            (-5.3 - s * 1.5, y), (-5.3 + s * 1.5, y), 2.84, [(1.5, 0.9, 1.96, 1.29, 3)]
        )
    pitch(
        (-6.94, -6.45, 2.85),
        (-2.59, -6.45, 2.85),
        (-2.59, -2.96, 3.38),
        (-6.94, -2.96, 3.38),
    )
    for x, y, w, z in [(5, 5.48, 2.02, 2.58), (3.2, -6.9, 1.58, 2.42)]:
        h.box(x - 0.03, x + 0.73, y - w / 2, y + w / 2, z, z + 0.12, "wood", trim)
        for v in [y - w / 2 + 0.1, y + w / 2 - 0.17]:
            h.tube(
                (x, v, z - 0.46), (x + 0.61, v, z), 0.055, n=6, slot="wood", color=trim
            )
    for x, y, z in [(-1.3, 11.3, 4.48), (1.2, 11.3, 4.48), (-0.25, -11.9, 3.61)]:
        h.box(
            x - 0.55, x + 0.55, y - 0.055, y + 0.055, z - 0.71, z + 0.71, "wood", trim
        )
        for k in (-1, 1):
            for t in (-1, 1):
                h.box(
                    x + k * 0.23 - 0.208,
                    x + k * 0.23 + 0.208,
                    y - 0.075,
                    y + 0.075,
                    z + t * 0.32 - 0.29,
                    z + t * 0.32 + 0.29,
                    "glass",
                    glass,
                )
    face([(-6.8, -3.1, 2.84), (-6.8, -6.3, 2.84), (-6.8, -3.1, 3.37)])
    face(
        [
            (-2.62, -3.1, 2.84),
            (-6.8, -3.1, 2.84),
            (-6.8, -3.1, 3.37),
            (-2.62, -3.1, 3.37),
        ]
    )
    face([(-3.8, -1, -1.2), (-3.8, -1, 2.61), (-3.5, -1, 2.61), (-3.5, -1, -1.2)])

    m.add(h, yaw=0.082)
