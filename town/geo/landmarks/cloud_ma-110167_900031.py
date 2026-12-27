"""Orchard Hip. Surveyed roof sections, designed elevations. See out/research/ma-110167_900031.md."""

NAME = "orchard_hip"
IDS = ["ma-110167_900031"]
wall = "clapboard"
body = "#b7ad85"
trim = "#f0e9d8"
accent = "#883f29"
roof = "#645d56"
roofslot = "roof_asphalt"
split = 0.72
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

    # Broad southern bay, narrower bedroom wing. Both hips die into the same ridge.
    elevation(
        (-4.8, 12.8),
        (-4.8, -2.8),
        2.84,
        [
            (2, 0.9, 1.5, 1.24, 2),
            (5, 0.9, 1.5, 1.24, 2),
            (8, 1.42, 1, 0.66, 2),
            (11, 0.16, 1, 2.1, 0),
            (13.6, 1.1, 1.9, 1, 2),
        ],
    )
    elevation((-4.8, -2.8), (-5.8, -2.8), 2.84, [])
    elevation(
        (-5.8, -2.8),
        (-5.8, -11.7),
        2.84,
        [(2.8, 0.75, 3, 1.44, 3), (7, 1.25, 1.3, 0.82, 2)],
    )
    elevation(
        (-5.8, -11.7),
        (5.8, -11.7),
        2.84,
        [(2, 1.25, 1.4, 0.82, 2), (5.8, 0.78, 2.7, 1.4, 3), (9.7, 0.78, 1.4, 1.4, 2)],
    )
    elevation(
        (5.8, -11.7),
        (5.8, -2.8),
        2.84,
        [(2.3, 0.78, 2, 1.46, 2), (6, 0.56, 3.7, 1.68, 4)],
    )
    elevation((5.8, -2.8), (4.8, -2.8), 2.84, [])
    elevation(
        (4.8, -2.8),
        (4.8, 12.8),
        2.84,
        [
            (1.72, 0.16, 1.04, 2.13, 0),
            (2.84, 0.48, 0.46, 1.81, 1),
            (5.3, 0.89, 2.3, 1.33, 2),
            (9.5, 1.18, 1.82, 1, 2),
            (13.45, 1.18, 1.82, 1, 2),
        ],
    )
    elevation(
        (4.8, 12.8), (-4.8, 12.8), 2.84, [(2.5, 1.2, 1.7, 1, 2), (7, 1.2, 1.7, 1, 2)]
    )
    south = (0, -6.9, 4.94)
    north = (0, 7.5, 4.94)
    for s in (-1, 1):
        edge = [
            (s * 6, -11.9, 2.71),
            (s * 6, -2.6, 2.71),
            (s * 5, -2.6, 2.71),
            (s * 5, 13, 2.71),
            north,
            south,
        ]
        face(edge[::s], roofslot, roof)
        for a, b in [(edge[0], edge[1]), (edge[2], edge[3])]:
            h.box(a[0] - 0.04, b[0] + 0.04, a[1], b[1], 2.59, 2.72, "wood", trim)
    face([(-6, -11.9, 2.71), (6, -11.9, 2.71), south], roofslot, roof)
    face([(5, 13, 2.71), (-5, 13, 2.71), north], roofslot, roof)
    h.box(0.95, 1.77, 1, 1.73, 4, 5.61, "brick", "#904c39")
    h.box(0.89, 1.83, 0.94, 1.79, 5.61, 5.72, "stone", stone)
    h.box(4.74, 5.72, -2.48, 0.18, 2.46, 2.6, "wood", accent)
    for y in (-2.31, 0.02):
        h.box(5.43, 5.54, y, y + 0.11, -0.25, 2.46, "wood", trim)

    m.add(h, yaw=0.146)
