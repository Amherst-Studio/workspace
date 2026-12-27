"""Twin paddock hips. Roofs from 2024 scan, openings and finishes designed."""

NAME = "cloud_toa-10170"
IDS = ["toa-10170"]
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
                box(
                    a + 0.1, d - 0.1, -0.09, -0.05, 1.35, top - 0.14, "glass", "#304140"
                )
                for t in (0.22, 1.24, top - 0.08):
                    box(a, d, -0.135, -0.094, t, t + 0.086, "wood", trim)
                w.tube(
                    (a, -0.14, 0.28),
                    (d, -0.14, 1.24),
                    0.065,
                    n=4,
                    slot="wood",
                    color=trim,
                )
        m.add(w, (x, y, 0), atan2(v - y, u - x))

    skin = "board_batten", "#904436"
    trim = "#eadcc1"
    leaf = "#52352b"

    def stall(c):
        return c, 1.65, 0.08, 2.55, "gate"

    def light(c):
        return c, 1.22, 1.45, 2.47, "glass"

    for i in (4, 10):
        wall(
            i,
            3.37,
            [stall(c) for c in (3, 10, 17, 24)] + [light(c) for c in (6.5, 13.5, 20.5)],
        )
    for i in (3, 11, 5, 9):
        wall(i, 3.37, [light(2), (6.18, 3.38, 0.05, 2.95, "gate"), light(10.35)])
    for i in (0, 2, 6, 8):
        wall(i, 3.37, [light(2.5), stall(5.5), light(8.4)])
    for i in (1, 7):
        wall(i, 3.37, [stall(2)])
    for x, y, rx, ry, z in (
        (-8.2, 0, 6.4, 13.8, 6.31),
        (8.2, 0, 6.4, 13.8, 6.31),
        (0, 0, 2.12, 2.8, 4.52),
    ):
        corners = [
            (x + a * rx, y + b * ry, 3.36)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        ridge = [(x, y + a * (ry - rx), z) for a in (-1, 1)]
        for j in range(4):
            f = [corners[j], corners[(j + 1) % 4], ridge[int(j in (1, 2))]]
            if j % 2:
                f.append(ridge[int(j == 3)])
            body.poly(f, "roof_asphalt", "#705240")
        body.box(x - rx, x + rx, y - ry, y + ry, 3.22, 3.35, "wood", trim, skip="u")
    m.add(body, yaw=-0.09285)
