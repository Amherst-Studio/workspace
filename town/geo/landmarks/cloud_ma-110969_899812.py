"""Linked gable house. Measured roof sections in street coordinates.
Openings, finishes and entry details are interpretations. See out/research/ma-110969_899812.md.
"""

import math
from mesh import Mesh

NAME = "linked_gable_house"
IDS = ["ma-110969_899812"]


def build(b, lod, m, pieces):
    house = Mesh()
    siding, body, trim, door = "clapboard", "#d5c8a8", "#faf1db", "#354d5b"
    outline = [
        (11.8, 7.1),
        (3.9, 7.1),
        (3.9, 2.8),
        (1.1, 2.8),
        (1.1, 4.5),
        (-9.3, 4.5),
        (-9.3, -7.6),
        (1.4, -7.6),
        (1.4, 0.5),
        (4.4, 0.5),
        (4.4, -1.1),
        (11.8, -1.1),
    ]
    xs = sorted({x for x, y in outline} | set([-8.6, -4.35, 0.35, 1.53, 3.75, 7.55]))
    ys = sorted({y for x, y in outline} | set([-6.7, -4.4, -3, 1.25]))

    def height(x, y):
        return (
            min(
                5.38 + 1.25 * (y + 7.6),
                max(8.42 - 0.47 * abs(x + 4.35), 8.06 - 0.86 * abs(y + 4.4)),
            )
            if x <= 1.4
            else (
                max(3.37, 7.06 - 0.99 * abs(x - 7.55))
                if x >= 3.9
                else 4.5 - 0.57 * abs(y - 1.25)
            )
        )

    def inside(x, y):
        return (
            sum(
                a > x and min(c, d) <= y < max(c, d)
                for (a, c), (_, d) in zip(outline, outline[1:] + outline[:1])
            )
            % 2
        )

    # Cut the planes at the eaves, ridges and changes of pitch.
    for l, r in zip(xs, xs[1:]):
        for f, t in zip(ys, ys[1:]):
            x, y = (l + r) / 2, (f + t) / 2
            if not inside(x, y):
                continue
            corners = [(l, f), (r, f), (r, t), (l, t)]
            roof = [(u, v, height(u, v)) for u, v in corners]
            material, shade = ("roof_asphalt", "#545457")

            # Split crossing pitches along the diagonal closest to the survey profile.
            def residual(j):
                return abs(height(x, y) - (roof[j][2] + roof[j + 2][2]) / 2)

            if residual(1) < residual(0):
                roof = roof[1:] + roof[:1]
            for j in (0, 2):
                house.poly([roof[j], roof[j + 1], roof[(j + 2) % 4]], material, shade)
            for j, (u, v, z) in enumerate(roof):
                a, c, h = roof[(j + 1) % 4]
                if inside((u + a) / 2 + (c - v) * 0.001, (v + c) / 2 + (u - a) * 0.001):
                    continue
                house.poly(
                    [(u, v, 2.23), (a, c, 2.23), (a, c, h - 0.14), (u, v, z - 0.14)],
                    siding,
                    body,
                )
                house.poly(
                    [(u, v, z - 0.14), (a, c, h - 0.14), (a, c, h), (u, v, z)],
                    "paint",
                    trim,
                )
                if not lod:
                    house.tube(
                        (u, v, z - 0.075),
                        (a, c, h - 0.075),
                        0.091,
                        n=6,
                        caps=False,
                        color=trim,
                    )

    def wall(edge, bays, upper=()):
        """Bays measured along each counterclockwise edge, looking in."""
        x, y = outline[edge]
        a, c = outline[(edge + 1) % len(outline)]
        span = math.hypot(a - x, c - y)
        w = Mesh()

        def panel(l, r, bottom, top, depth, slot, color):
            if r - l > 0.001 and top - bottom > 0.001:
                w.poly(
                    [
                        (l, depth, bottom),
                        (r, depth, bottom),
                        (r, depth, top),
                        (l, depth, top),
                    ],
                    slot,
                    color,
                )

        panel(0, span, -1.2, 0.04, 0, "concrete", "#89857b")
        cursor = 0
        for center, width, kind in bays:
            l, r = center - width / 2, center + width / 2
            low, high = {
                "entry": (0.10, 2.22),
                "barn": (0.14, 2.32),
                "sash": (0.83, 2.16),
                "light": (1.42, 2.13),
                "shop": (0.58, 2.22),
            }[kind]
            assert l > cursor and r < span, (edge, l, r, span)
            panel(cursor, l, 0.04, 2.23, 0, siding, body)
            panel(l, r, 0.04, low, 0, siding, body)
            panel(l, r, high, 2.23, 0, siding, body)
            cursor = r
            leaf = kind in ("entry", "barn")
            panel(
                l,
                r,
                low,
                high,
                0.075,
                "wood" if leaf else "glass",
                door if leaf else "#385364",
            )
            if lod:
                continue
            for k in (l, r):
                w.box(
                    k - 0.052,
                    k + 0.052,
                    -0.075,
                    0.105,
                    low + 0.041,
                    high - 0.041,
                    "paint",
                    trim,
                )
            for k in (low, high):
                w.box(
                    l - 0.08,
                    r + 0.08,
                    -0.14,
                    0.09,
                    k - 0.04,
                    k + 0.042,
                    "paint" if k != low or not leaf else "concrete",
                    trim,
                )
            if leaf:
                w.box(
                    l - 0.14,
                    r + 0.14,
                    -0.52,
                    0.023,
                    -0.45,
                    low - 0.035,
                    "concrete",
                    "#a39e90",
                )
                w.box(
                    r - 0.19, r - 0.147, -0.065, 0.084, 0.89, 1.13, "metal", "#b4955e"
                )
                if kind == "entry":
                    panel(l + 0.16, r - 0.16, 1.28, 2.04, 0.05, "glass", "#33495a")
                    for z in (0.36, 1.06, 1.62, 2.03):
                        w.box(
                            l + 0.13, r - 0.13, 0.012, 0.072, z, z + 0.05, "wood", door
                        )
                    w.box(
                        center - 0.025,
                        center + 0.025,
                        0.01,
                        0.06,
                        1.27,
                        2.05,
                        "wood",
                        door,
                    )
                    w.box(
                        r + 0.13,
                        r + 0.29,
                        -0.18,
                        0.024,
                        1.72,
                        1.98,
                        "lit_glass",
                        "#f0d49d",
                    )
                    w.box(
                        r + 0.10, r + 0.32, -0.21, 0.028, 1.98, 2.04, "metal", "#363534"
                    )
                else:
                    for z in (0.57, 1.02, 1.47, 1.91):
                        w.box(
                            l + 0.06, r - 0.06, 0.023, 0.07, z, z + 0.045, "wood", trim
                        )
                    for p in (l + 0.46, center, r - 0.46):
                        w.box(
                            p - 0.32,
                            p + 0.32,
                            -0.015,
                            0.065,
                            1.54,
                            1.84,
                            "glass",
                            "#567581",
                        )
            else:
                for k in range(1, 3):
                    p = l + width * k / 3
                    w.box(p - 0.019, p + 0.019, -0.012, 0.08, low, high, "paint", trim)
                z = low + (high - low) * 0.5
                w.box(l, r, -0.038, 0.065, z - 0.033, z + 0.033, "paint", trim)
        panel(cursor, span, 0.04, 2.23, 0, siding, body)
        for p, z, width, h in upper:
            w.box(
                p - width / 2 - 0.08,
                p + width / 2 + 0.08,
                -0.072,
                0.01,
                z - 0.08,
                z + h + 0.08,
                "paint",
                trim,
            )
            panel(p - width / 2, p + width / 2, z, z + h, -0.08, "glass", "#394e58")
            if not lod:
                w.box(p - 0.024, p + 0.024, -0.12, -0.08, z, z + h, "paint", trim)
                w.box(
                    p - width / 2,
                    p + width / 2,
                    -0.13,
                    -0.08,
                    z + h * 0.48,
                    z + h * 0.53,
                    "paint",
                    trim,
                )
        if not lod:
            w.box(0.009, 0.105, -0.048, 0.016, 0.098, 2.23, "paint", trim)
            w.box(0.012, span - 0.012, -0.046, 0.012, 0.045, 0.096, "paint", trim)
        house.add(w, (x, y, 0), math.atan2(c - y, a - x))

    wall(
        0,
        [(1.6, 1.2, "sash"), (4.12, 1.2, "sash"), (6.65, 1, "light")],
        [(4.25, 3.82, 1.1, 1.29)],
    )
    wall(1, [(2, 1.41, "light")])
    wall(2, [(1.4, 1.76, "sash")])
    wall(3, [(0.85, 0.7, "light")])
    rear = [
        (1.6, 1.22, "sash"),
        (4.37, 1.54, "light"),
        (6.67, 1, "sash"),
        (8.9, 1, "sash"),
    ]
    wall(4, rear, [(p, 3.64, 1.14, 1.42) for p, _, _ in rear])
    wall(
        5,
        [(1.7, 1.2, "sash"), (4, 1.2, "sash"), (7, 1.4, "light"), (10, 1.7, "sash")],
        [(p, 3.7, 1.25, 1.48) for p in (1.7, 4, 7, 10)],
    )
    wall(
        6,
        [
            (1.52, 1.28, "sash"),
            (3.23, 1.28, "sash"),
            (5.3, 1.18, "entry"),
            (7.43, 1.28, "sash"),
            (9.14, 1.28, "sash"),
        ],
        [(p, 3.48, 1.26, 1.43) for p in (1.58, 3.23, 5.3, 7.43, 9.14)],
    )
    wall(
        7,
        [(1.7, 1.3, "sash"), (4, 1.3, "sash"), (6.7, 1.2, "light")],
        [(p, 3.68, 1.2, 1.4) for p in (1.7, 4, 6.7)],
    )
    wall(8, [(0.83, 0.96, "entry"), (2.17, 1.01, "sash")])
    wall(9, [(0.8, 0.8, "light")])
    wall(10, [(2, 3.14, "barn"), (5.55, 3.14, "barn")], [(3.2, 3.64, 1.5, 1.32)])
    wall(11, [(1.7, 1.28, "light"), (4, 1.28, "light"), (6.42, 1.28, "light")])
    house.box(-5.42, -2.58, -9, -7.58, 2.56, 2.76, "wood", trim)
    house.box(-5.24, -2.76, -9.17, -8.12, -0.4, 0.054, "stone", "#aaa293")
    for p in (-5.12, -2.88):
        house.tube((p, -8.8, 0.31), (p, -8.8, 2.57), 0.119, 0.089, n=10, color=trim)
        house.box(p - 0.16, p + 0.16, -8.96, -8.64, 0.054, 0.31, "paint", trim)

    m.add(house, yaw=0.4424)
