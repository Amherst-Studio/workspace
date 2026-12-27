"""East Queen. Surveyed roof sections, designed elevations. See out/research/ma-110145_900150.md."""

NAME = "east_queen"
IDS = ["ma-110145_900150"]
wall = "clapboard"
body = "#b9c3a3"
trim = "#f8e7c4"
accent = "#743e43"
roof = "#656469"
roofslot = "roof_asphalt"
split = 0.57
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

    # Street block has a taller, wider section than the middle range.
    elevation(
        (13.5, -4.7),
        (13.5, 3.6),
        5.94,
        [
            (1.49, 0.86, 1.03, 1.86, 2),
            (2.88, 0.86, 1.03, 1.86, 2),
            (4.31, 0.86, 1.03, 1.86, 2),
            (6.55, 0.25, 1.17, 2.38, 0),
            (1.48, 3.76, 1.06, 1.74, 2),
            (3.01, 3.76, 1.06, 1.74, 2),
            (4.85, 3.76, 1.06, 1.74, 2),
            (6.65, 3.76, 1.06, 1.74, 2),
        ],
        0.25,
    )
    for x, s in [(13.5, 1), (5.75, -1)]:
        face(
            [(x, -4.7, 5.94), (x, 3.6, 5.94), (x, -0.92, 8.93)][::s],
            "wall_shingle",
            "#8a5953",
        )
    for y, v, z, u in [(-4.94, -0.92, 5.96, 8.93), (-0.92, 3.84, 8.93, 5.84)]:
        pitch((5.66, y, z), (13.81, y, z), (13.81, v, u), (5.66, v, u))
    elevation(
        (5.75, -4.7),
        (13.5, -4.7),
        6.12,
        [(x, t, 1.12, 1.74, 2) for x in (1.5, 4.63, 6.21) for t in (0.88, 3.8)],
    )
    elevation(
        (13.5, 3.6),
        (5.75, 3.6),
        5.98,
        [(x, t, 1.08, 1.71, 2) for x in (1.24, 3.84, 6.42) for t in (0.94, 3.74)],
    )
    elevation((5.75, 3.6), (5.75, -4.7), 5.94, [])
    h.box(13.48, 13.71, -4.81, 3.68, 5.79, 6.06, "wood", trim)
    h.box(13.49, 13.66, -4.72, 3.65, 3.12, 3.24, "wood", accent)
    for y in (-1.49, -0.37):
        h.box(13.51, 13.62, y - 0.51, y + 0.51, 6.34, 7.69, "wood", trim)
        for v in (6.71, 7.32):
            h.box(13.62, 13.66, y - 0.42, y + 0.42, v - 0.28, v + 0.28, "glass", glass)
    for j in range(16):
        y = -4.5 + j * 0.51
        h.box(13.51, 13.77, y, y + 0.13, 5.64, 5.78, "wood", accent)
    # Small covered landing, turned posts and sawn braces.
    h.box(13.45, 14.73, 0.32, 3.46, 2.98, 3.09, "wood", trim)
    h.box(13.42, 14.81, 0.23, 3.55, 3.09, 3.18, "metal", accent)
    h.box(13.54, 14.7, 0.31, 3.45, -0.48, 0.178, "stone", stone)
    for y in (0.57, 3.18):
        for bot, top, r, q in [
            (0.17, 0.94, 0.105, 0.105),
            (0.94, 1.17, 0.14, 0.068),
            (1.17, 2.38, 0.068, 0.085),
            (2.38, 2.59, 0.085, 0.135),
            (2.59, 2.98, 0.091, 0.091),
        ]:
            h.tube(
                (14.45, y, bot),
                (14.45, y, top),
                r,
                q,
                n=8,
                slot="wood",
                color=trim,
                caps=False,
            )
        h.tube(
            (14.45, y, 2.49),
            (14.45, y + (0.5 if y < 1 else -0.5), 2.98),
            0.052,
            n=6,
            slot="wood",
            color=accent,
        )
    # Narrower centre with apron roofs on each side.
    elevation(
        (-1.7, -3.18),
        (5.75, -3.18),
        6.12,
        [(x, 3.95, 1.06, 1.68, 2) for x in (1.55, 3.68, 5.81)],
    )
    elevation(
        (5.75, 2.57),
        (-1.7, 2.57),
        6.12,
        [(x, 3.94, 1.06, 1.66, 2) for x in (2.18, 5.24)],
    )
    elevation((-1.7, 2.57), (-1.7, -3.18), 6.12, [(2.77, 5.21, 1.25, 0.72, 2)])
    face([(-1.7, 2.57, 6.12), (-1.7, -3.18, 6.12), (-1.7, -0.61, 8.16)])
    for y, v, z, u in [(-3.32, -0.61, 6.06, 8.16), (-0.61, 2.75, 8.16, 6.04)]:
        pitch((-1.86, y, z), (5.79, y, z), (5.79, v, u), (-1.86, v, u))
    elevation(
        (-1.7, -4.7),
        (5.75, -4.7),
        3.38,
        [(1.46, 0.16, 1.04, 2.21, 0), (4.83, 0.76, 3.27, 1.78, 4)],
    )
    elevation(
        (5.75, 3.6),
        (-1.7, 3.6),
        2.74,
        [(1.43, 0.99, 1.36, 1.24, 2), (4.55, 0.99, 2.94, 1.24, 3)],
    )
    elevation((-1.7, -3.18), (-1.7, -4.7), 3.38, [])
    pitch(
        (-1.84, -4.85, 3.36), (5.75, -4.85, 3.36), (5.75, -3.09, 4), (-1.84, -3.09, 4)
    )
    pitch(
        (-1.84, 2.54, 3.02), (5.75, 2.54, 3.02), (5.75, 3.74, 2.72), (-1.84, 3.74, 2.72)
    )
    # Low west workshop and stepped neck.
    elevation(
        (-14.4, 4.6),
        (-14.4, -3.1),
        2.59,
        [(1.43, 0.84, 1.63, 1.25, 2), (4.89, 0.16, 3.67, 2.14, 0)],
    )
    elevation(
        (-14.4, -3.1),
        (-6.9, -3.1),
        2.59,
        [(x, 0.92, 1.58, 1.24, 2) for x in (1.99, 5.42)],
    )
    elevation(
        (-6.3, 4.6),
        (-14.4, 4.6),
        2.59,
        [(x, 1.05, 1.48, 1.05, 2) for x in (1.38, 4, 6.67)],
    )
    elevation((-6.9, -3.1), (-6.9, -2.2), 2.59, [])
    elevation((-6.3, 3.6), (-6.3, 4.6), 2.59, [])
    face([(-14.4, 4.6, 2.59), (-14.4, -3.1, 2.59), (-14.4, 0.15, 3.99)])
    for y, v, z, u in [(-3.25, 0.15, 2.54, 3.99), (0.15, 4.74, 3.99, 2.55)]:
        pitch((-14.55, y, z), (-6.26, y, z), (-6.26, v, u), (-14.55, v, u))
    elevation(
        (-6.9, -2.2),
        (-1.7, -2.2),
        2.92,
        [(1.56, 0.16, 1, 2.1, 0), (3.89, 0.92, 1.62, 1.28, 2)],
    )
    elevation((-1.7, 3.6), (-6.3, 3.6), 2.74, [(2.32, 0.98, 2.87, 1.27, 3)])
    pitch(
        (-6.96, -2.31, 2.91),
        (-1.63, -2.31, 2.91),
        (-1.63, 0.06, 4.05),
        (-6.96, 0.06, 4.05),
    )
    pitch(
        (-6.96, 0.06, 4.05),
        (-1.63, 0.06, 4.05),
        (-1.63, 3.71, 2.72),
        (-6.96, 3.71, 2.72),
    )
    # Short secondary ridge in the link below the central gable.
    for y, v, z, u in [(-2.2, -0.57, 3.14, 5.03), (-0.57, 1.22, 5.03, 3.68)]:
        pitch((-4.58, y, z), (-1.69, y, z), (-1.69, v, u), (-4.58, v, u))
    face([(-4.565, 1.22, 3.68), (-4.565, -2.2, 3.14), (-4.565, -0.57, 5.03)])
    face([(-1.7, -3.18, 3.38), (-1.7, -4.7, 3.38), (-1.7, -3.18, 3.98)])
    for y in (0.57, 3.18):
        for z in (0.91, 1.14, 2.36, 2.56):
            h.tube(
                (14.45, y, z),
                (14.45, y, z + 0.06),
                0.145,
                n=8,
                slot="wood",
                color=accent,
            )

    m.add(h, yaw=0.153)
