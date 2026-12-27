"""Bowditch Lodge. Roofs from 2024 scan, openings and finishes designed."""

NAME = "cloud_toa-10203"
IDS = ["toa-10203"]
from mesh import Mesh
from math import atan2, hypot


def build(b, lod, m, pieces):
    body = Mesh()
    ring = b["ring"]

    def wall(i, h, openings):
        x, y = ring[i]
        u, v = ring[(i + 1) % len(ring)]
        L = hypot(u - x, v - y)
        w = Mesh()
        box = w.box
        # Split the siding around recessed lights and door leaves.
        cuts = sorted(
            {-2.2, 0.32, h}
            | {z for _, _, lo, hi, _ in openings for z in (lo, hi) if z < h}
        )
        for low, high in zip(cuts, cuts[1:]):
            left = 0
            for right, end in sorted(
                [
                    (c - width / 2, c + width / 2)
                    for c, width, z, t, _ in openings
                    if z <= low < t
                ]
            ) + [(L, L)]:
                if right > left:
                    mat = ("concrete", "#90897f") if high <= 0.32 else skin
                    w.poly(
                        [
                            (left, 0, low),
                            (right, 0, low),
                            (right, 0, high),
                            (left, 0, high),
                        ],
                        *mat,
                    )
                left = end
        box(-0.05, L + 0.05, -0.11, 0.02, h - 0.17, h, "paint", trim, skip="ud")
        if not lod:
            for post in (0.07, L - 0.07):
                box(
                    post - 0.07,
                    post + 0.07,
                    -0.068,
                    0.01,
                    0.3,
                    h - 0.18,
                    "paint",
                    trim,
                    skip="ud",
                )
        for center, width, z, top, kind in openings:
            a = center - width / 2
            d = center + width / 2
            door = kind != "glass"
            box(
                a,
                d,
                -0.049 if z > 5 else 0.034,
                -0.025 if z > 5 else 0.06,
                z,
                top,
                "wood" if door else "glass",
                leaf if door else "#385567",
            )
            if lod:
                continue
            for edge in (a, d):
                box(edge - 0.055, edge + 0.055, -0.145, 0.05, z, top, "paint", trim)
            box(a - 0.1, d + 0.1, -0.16, 0.055, top, top + 0.105, "paint", trim)
            box(a - 0.09, d + 0.09, -0.21, 0.054, z - 0.085, z, "stone", trim)
            if not door:
                box(
                    a,
                    d,
                    -0.097,
                    -0.05,
                    (z + top) / 2 - 0.025,
                    (z + top) / 2 + 0.025,
                    "paint",
                    trim,
                )
                for j in range(1, round(width / 0.55)):
                    t = a + width * j / round(width / 0.55)
                    box(t - 0.022, t + 0.022, -0.112, -0.06, z, top, "paint", trim)
            else:
                box(
                    d - 0.21,
                    d - 0.17,
                    -0.16,
                    -0.05,
                    z + 0.89,
                    z + 1.18,
                    "metal",
                    "#c1b491",
                )
                box(
                    a - 0.1,
                    d + 0.1,
                    -0.62,
                    -0.22,
                    z - 0.18,
                    z - 0.08,
                    "concrete",
                    "#afa599",
                )
                box(
                    a - 0.3,
                    a - 0.16,
                    -0.21,
                    -0.04,
                    z + 1.79,
                    z + 2.05,
                    "lit_glass",
                    "#ffe4ac",
                )
                for j in range(1, 5 if width > 3 else 3):
                    t = a + width * j / (5 if width > 3 else 3)
                    box(
                        t - width * 0.087,
                        t + width * 0.087,
                        -0.08,
                        -0.05,
                        z + 1.28,
                        z + 1.97,
                        "glass",
                        "#60808b",
                    )
                box(
                    a + 0.09, d - 0.09, -0.091, -0.037, z + 0.13, z + 1.1, "paint", leaf
                )
                box(
                    center - 0.024, center + 0.024, -0.11, -0.095, z, top, "metal", trim
                )
        m.add(w, (x, y, 0), atan2(v - y, u - x))

    skin = "wall_shingle", "#806d52"
    trim = "#efe1c1"
    leaf = "#284b42"

    def sash(c):
        return c, 1.54, 1, 2.65, "glass"

    def door(c):
        return c, 1.19, 0.28, 2.52, "entry"

    wall(2, 4.48, [sash(1.68), sash(4), door(7), sash(10.6)])
    wall(6, 4.76, [door(2.35), sash(5.3), sash(8), sash(12.2), sash(15), sash(17.55)])
    for i in (0, 1, 3, 4):
        wall(i, 4.78, [door(1.6) if i == 0 else sash(1.6)])
    for i in (5, 7):
        wall(
            i,
            4.78,
            [sash(1.68), sash(4.8), sash(7.87), (4.8, 1.2, 5.24, 6.52, "glass")],
        )
    box = body.box
    for a, d, y, Y, z, Z in [
        (-10, 9.95, -3.86, 1.15, 4.73, 8.18),
        (-10, 9.95, 1.15, 6.3, 8.18, 4.59),
        (-6.67, 6.42, -7.2, -3.38, 4.43, 5.02),
    ]:
        body.extrude(
            [(y, z - 0.15), (Y, Z - 0.15), (Y, Z), (y, z)],
            a,
            d,
            "roof_asphalt",
            "#545552",
        )
    for x in (-9.56, 9.38):
        body.extrude([(-3.7, 4.72), (5.99, 4.72), (1.15, 8.1)], x, x + 0.12, *skin)
    for x in (-6.5, 6.1):
        body.extrude([(-7, 4.4), (-3.6, 4.4), (-3.6, 4.91)], x, x + 0.1, *skin)
    box(-0.67, 1.81, -8.16, -6.87, 2.88, 3.07, "wood", leaf)
    for x in (-0.54, 1.58):
        box(x, x + 0.14, -8.03, -7.87, -0.22, 2.88, "wood", trim)
    for a, d, y, Y in [(-9.33, -6.51, -5.44, -3.66), (3.76, 8.57, 5.95, 7.06)]:
        box(a, d, y, Y, 0.09, 0.26, "wood", "#654837")
        edge = y if y < 0 else Y
        box(a, d, edge - 0.05, edge + 0.05, 1.14, 1.23, "wood", trim)
        for j in range(11):
            x = a + (d - a) * j / 10
            box(
                x - 0.04,
                x + 0.04,
                edge - 0.04,
                edge + 0.04,
                -2 if j % 5 == 0 else 0.26,
                1.14,
                "wood",
                leaf,
            )
    for step in range(2):
        box(
            -0.41,
            1.53,
            -8.48 + step * 0.34,
            -8.14 + step * 0.34,
            -0.08,
            0.11 + step * 0.09,
            "stone",
            "#9f9587",
        )
    m.add(body, yaw=0.922235)
