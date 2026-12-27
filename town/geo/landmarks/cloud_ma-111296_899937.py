"""Blue cross cape. Measured roof sections in street coordinates.
Openings, finishes and entry details are interpretations. See out/research/ma-111296_899937.md.
"""

import math
from mesh import Mesh

NAME = "blue_cross_cape"
IDS = ["ma-111296_899937"]


def build(b, lod, m, pieces):
    house = Mesh()
    siding, body, trim, door = "clapboard", "#899fa6", "#f3ebd9", "#853e34"
    outline = [
        (-2.9, -4.9),
        (-2.9, -5.8),
        (5.2, -5.8),
        (5.2, -4.3),
        (7.9, -4.3),
        (7.9, 4.1),
        (4.9, 4.1),
        (4.9, 5.6),
        (-5.8, 5.6),
        (-5.8, 4.1),
        (-8.1, 4.1),
        (-8.1, -2.4),
        (-6.9, -2.4),
        (-6.9, -4.9),
    ]
    xs = sorted({x for x, y in outline} | set([-4, -1, 0, 1.25, 2.4, 3.7]))
    ys = sorted({y for x, y in outline} | set([-3.1, -1.8, -0.45, 1, 2.4, 3.6]))

    def height(x, y):
        return max(3.36, 6.34 - 0.744 * abs(y + 0.45), 6.25 - 0.78 * abs(x - 1.25))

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
                    panel(l + 0.16, r - 0.16, 1.65, 2.04, 0.05, "glass", "#33495a")
                    for z in (0.32, 0.96, 1.56, 2.03):
                        w.box(
                            l + 0.13, r - 0.13, 0.012, 0.072, z, z + 0.05, "wood", door
                        )
                    w.box(
                        center - 0.025,
                        center + 0.025,
                        0.01,
                        0.06,
                        1.64,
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
                    for k in range(1, 12):
                        p = l + width * k / 12
                        w.box(
                            p - 0.016,
                            p + 0.016,
                            0.025,
                            0.08,
                            low,
                            high,
                            "wood",
                            trim if k == 6 else door,
                        )
                    for k in (l + 0.08, r - 0.08):
                        w.tube(
                            (k, 0.002, 0.26),
                            (center, 0.002, 2.18),
                            0.052,
                            n=4,
                            color=trim,
                        )
            else:
                for k in range(1, 2):
                    p = l + width * k / 2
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

    wall(0, [])
    wall(
        1,
        [(1.15, 1.25, "sash"), (4.16, 1.09, "entry"), (6.97, 1.25, "sash")],
        [(4.15, 3.51, 1.02, 1.27)],
    )
    wall(2, [(0.75, 0.61, "light")])
    wall(3, [(1.35, 1.58, "sash")])
    wall(
        4,
        [(1.4, 1.07, "sash"), (4.15, 1.07, "sash"), (7, 1.07, "sash")],
        [(3.9, 3.58, 1, 1.23)],
    )
    wall(5, [(1.5, 1.52, "light")])
    wall(6, [])
    wall(
        7,
        [(1.35, 1.3, "sash"), (3, 1.3, "sash"), (6.1, 1.68, "light"), (9, 1.7, "sash")],
        [(3.65, 3.5, 1.15, 1.31)],
    )
    wall(8, [])
    wall(9, [(1.15, 1.2, "sash")])
    wall(10, [(1.47, 1.31, "sash"), (4.78, 1.31, "sash")], [(4.53, 3.72, 1, 1.1)])
    wall(11, [])
    wall(12, [(1.25, 0.83, "light")])
    wall(13, [(1.2, 1.25, "sash"), (2.8, 1.25, "sash")])
    house.box(-4.76, -4, -0.37, 0.53, 5, 6.97, "brick", "#955744")
    house.box(-4.83, -3.93, -0.44, 0.6, 6.97, 7.09, "stone", "#ad9f8e")
    for p in (-2.62, -0.88, 3.2, 4.94):
        house.box(p - 0.145, p + 0.145, -5.88, -5.79, 0.78, 2.24, "wood", "#2f4847")
    for p in (0.57, 1.95):
        house.box(p - 0.076, p + 0.076, -5.97, -5.78, 0.09, 2.38, "wood", trim)
    house.box(0.34, 2.18, -6.15, -5.78, 2.35, 2.49, "paint", trim)

    m.add(house, yaw=-2.5988)
