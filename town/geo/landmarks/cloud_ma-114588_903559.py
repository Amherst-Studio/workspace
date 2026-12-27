"""McGuirk parking annex. Roofs from 2024 scan, openings and finishes designed."""

NAME = "cloud_ma-114588_903559"
IDS = ["ma-114588_903559"]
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
                0.034,
                0.06,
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

    skin = "brick", "#934f3e"
    trim = "#d5c9b5"
    leaf = "#28404a"

    def strip(x):
        return x, 2.25, 2.27, 3.25, "glass"

    def entry(x):
        return x, 2.04, 0, 2.26, "entry"

    wall(1, 3.99, [entry(4), strip(8), strip(12.2), strip(16.4), entry(20.4)])
    wall(3, 3.99, [strip(3), strip(7), entry(12.2), strip(17.4), strip(21.4)])
    wall(0, 3.99, [strip(2.6), strip(8.25)])
    wall(2, 3.99, [entry(3), strip(8)])
    box = body.box
    box(-5.48, 5.48, -12.27, 12.27, 3.93, 4.03, "roof_membrane", "#deddd6")
    for x, y, Z, r in ((0.32, 2.18, 6.02, 1), (-1.84, -9.48, 4.98, 0.51)):
        box(x - r, x + r, y - r, y + r, 4, Z, "metal_panel", "#adaea7")
        box(
            x - r - 0.09,
            x + r + 0.09,
            y - r - 0.09,
            y + r + 0.09,
            Z,
            Z + 0.08,
            "metal",
            "#62676a",
        )
        if not lod:
            for j in range(6):
                box(
                    x - r + 0.1,
                    x + r - 0.1,
                    y - r - 0.06,
                    y - r,
                    Z - 0.8 + j * 0.115,
                    Z - 0.74 + j * 0.115,
                    "metal",
                    "#495257",
                )
    for y in (-8.2, 8.2):
        box(-6.99, -5.32, y - 1.84, y + 1.84, 2.76, 2.96, "metal_panel", "#63363b")
        for k in (-1.62, 1.62):
            box(-6.85, -6.72, y + k - 0.07, y + k + 0.07, -0.23, 2.76, "metal", leaf)
    m.add(body, yaw=-0.18964)
