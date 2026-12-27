"""Middle Street roadside Colonial. Deep gallery under a high cross gable.
Surveyed envelope. Openings and finishes designed from the setting.
"""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110144_900232"]
NAME = "cloud_ma-110144_900232"
siding, body, trim, glass, accent, relief = [
    "clapboard",
    "#d6d0bc",
    "#f0e7ce",
    "#324654",
    "#62322e",
    "#884237",
]


def build(b, lod, m, pieces):
    house = Mesh()

    def slope(points, color, slot="roof_asphalt", thickness=0.15):
        # Fascia follows the pitched perimeter, including the rakes.
        house.poly(points, slot, color)
        lower = [(x, y, z - thickness) for x, y, z in points]
        house.poly(lower[::-1], "wood", trim)
        for i in range(len(points)):
            house.poly([lower[i - 1], lower[i], points[i], points[i - 1]], "wood", trim)

    def wall(a, b, h, openings, finish=siding, tint=body):
        # Dimensions along the outside from the left corner. Cut the siding
        # at each jamb, then fill the intervals between stacked openings.
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        f = Mesh()

        def panel(l, r, z, t, y, slot, color):
            f.poly([(l, y, z), (r, y, z), (r, y, t), (l, y, t)], slot, color)

        panel(0, length, -1.2, 0.09, 0, "concrete", "#837e71")
        cuts = {0, length}
        for x, w, z, t, k in openings:
            cuts.update((x - w / 2, x + w / 2))
        left = 0
        for right in sorted(cuts)[1:]:
            bottom = 0.09
            for x, w, z, t, k in sorted(openings, key=lambda o: o[2]):
                if abs((left + right) / 2 - x) < w / 2:
                    assert z >= bottom and t < h, (a, x, z, t, h)
                    if z > bottom:
                        panel(left, right, bottom, z, 0, finish, tint)
                    bottom = t
            panel(left, right, bottom, h, 0, finish, tint)
            left = right
        for x, w, z, t, k in openings:
            l, r = x - w / 2, x + w / 2
            window = isinstance(k, int)
            panel(
                l,
                r,
                z,
                t,
                0.125,
                "glass" if window else "wood",
                glass if window else accent,
            )
            if lod:
                for j in (l, r):
                    panel(j - 0.05, j + 0.05, z, t, -0.02, "wood", trim)
                panel(l, r, t, t + 0.1, -0.02, "wood", trim)
                panel(l, r, z - 0.07, z, -0.02, "wood", trim)
                continue
            for j in (l, r):
                f.box(j - 0.046, j + 0.046, -0.066, 0.135, z, t, "wood", trim)
            f.box(l - 0.09, r + 0.09, -0.105, 0.14, t, t + 0.102, "wood", trim)
            f.box(
                l - 0.08,
                r + 0.08,
                -0.17,
                0.15,
                z - 0.07,
                z,
                "concrete" if z < 0.4 else "wood",
                trim,
            )

            if window:
                for j in range(1, k):
                    u = l + j * w / k
                    f.box(u - 0.03, u + 0.03, -0.012, 0.142, z, t, "wood", trim)
                f.box(
                    l + 0.046,
                    r - 0.046,
                    0.021,
                    0.13,
                    z + (t - z) * 0.5 - 0.022,
                    z + (t - z) * 0.5 + 0.022,
                    "wood",
                    trim,
                )
                for j in range(k):
                    u = l + (j + 0.5) * w / k
                    f.box(
                        u - 0.014, u + 0.014, 0.068, 0.121, (z + t) / 2, t, "wood", trim
                    )
                f.box(
                    l + 0.05,
                    r - 0.05,
                    0.062,
                    0.12,
                    z + 0.75 * (t - z) - 0.012,
                    z + 0.75 * (t - z) + 0.012,
                    "wood",
                    trim,
                )
            elif k == "door":
                panel(l + 0.15, r - 0.15, t - 0.83, t - 0.15, 0.094, "glass", glass)
                for j in (0.29, 0.71):
                    u = l + j * w
                    f.box(
                        u - 0.15,
                        u + 0.15,
                        0.081,
                        0.127,
                        z + 0.16,
                        z + 1.03,
                        "wood",
                        relief,
                    )
                f.box(
                    r - 0.17,
                    r - 0.11,
                    -0.008,
                    0.13,
                    z + 0.89,
                    z + 1.11,
                    "metal",
                    "#b59965",
                )
                f.box(
                    r - 0.27,
                    r - 0.12,
                    -0.052,
                    0,
                    z + 0.97,
                    z + 1.01,
                    "metal",
                    "#ac8852",
                )
                f.box(l - 0.56, l - 0.41, -0.16, 0, 1.69, 2.04, "metal", "#413e39")
                f.box(
                    l - 0.54,
                    l - 0.43,
                    -0.21,
                    -0.159,
                    1.76,
                    1.98,
                    "lit_glass",
                    "#ffe1a3",
                )
                f.box(
                    l - 0.28,
                    r + 0.28,
                    -0.91,
                    -0.01,
                    -0.32,
                    z - 0.095,
                    "concrete",
                    "#aba393",
                )
            elif k == "bay":
                for j in range(1, 6):
                    v = z + j * (t - z) / 6
                    panel(
                        l + 0.05,
                        r - 0.05,
                        v - 0.014,
                        v + 0.014,
                        0.094,
                        "metal",
                        "#514f46",
                    )
                for j in range(4):
                    u = l + (j + 0.5) * w / 4
                    panel(
                        u - w * 0.093,
                        u + w * 0.093,
                        t - 0.76,
                        t - 0.43,
                        0.085,
                        "glass",
                        glass,
                    )
                    f.box(
                        u - w * 0.09,
                        u + w * 0.09,
                        0.06,
                        0.123,
                        z + 0.25,
                        z + 0.78,
                        "wood",
                        relief,
                    )
                f.box(
                    x - 0.16,
                    x + 0.16,
                    -0.015,
                    0.13,
                    z + 0.89,
                    z + 0.94,
                    "metal",
                    "#413f3c",
                )
        if not lod:
            for j in (0.072, length - 0.072):
                f.box(j - 0.07, j + 0.07, -0.048, 0.012, 0.1, h - 0.16, "wood", trim)
            f.box(0.012, length - 0.012, -0.075, 0.01, h - 0.16, h, "wood", trim)
        house.add(f, (*a, 0), atan2(dy, dx))

    # Main longitudinal roof, short east projection and a lighter shed below.
    slope(
        [
            (-3.74, -7.68, 5.91),
            (0.68, -7.68, 8.79),
            (0.68, 7.03, 8.79),
            (-3.74, 7.03, 5.91),
        ],
        "#595655",
    )
    slope(
        [
            (0.68, -7.68, 8.79),
            (4.55, -7.68, 6.06),
            (4.55, 7.03, 6.06),
            (0.68, 7.03, 8.79),
        ],
        "#494649",
    )
    slope(
        [(0.87, -5.38, 6.16), (6.49, -5.38, 6.16), (6.49, -1, 8.77), (0.87, -1, 8.77)],
        "#555254",
    )
    slope(
        [(0.87, -1, 8.77), (6.49, -1, 8.77), (6.49, 3.47, 6.05), (0.87, 3.47, 6.05)],
        "#4e4e50",
    )
    slope(
        [(4.22, -7.61, 3.92), (8.79, -7.61, 2.91), (8.79, 7, 2.91), (4.22, 7, 3.92)],
        "#888782",
        "roof_seam",
    )
    # Continuous west return with lower, shallower roof.
    slope(
        [
            (-9.38, -5.5, 3.32),
            (-3.49, -5.5, 3.32),
            (-3.49, 0.4, 5.34),
            (-9.38, 0.4, 5.34),
        ],
        "#484648",
    )
    slope(
        [(-9.38, 0.4, 5.34), (-3.49, 0.4, 5.34), (-3.49, 7, 3.19), (-9.38, 7, 3.19)],
        "#585552",
    )
    for y, d in [(-7.42, 1), (6.82, -1)]:
        wall(
            (-3.54 if d > 0 else 4.33, y),
            (4.33 if d > 0 else -3.54, y),
            5.99,
            [(x, 1.31, z, z + 1.59, 2) for z in (0.9, 3.8) for x in (1.83, 5.94)],
        )
        house.poly(
            [(-3.54, y, 5.99), (4.33, y, 5.99), (4.33, y, 6.16), (0.68, y, 8.71)][::d],
            siding,
            body,
        )
        house.box(0.28, 1.08, y - 0.05, y + 0.05, 6.45, 7.31, "wood", trim)
        house.box(0.36, 1, y - 0.074, y + 0.074, 6.53, 7.23, "metal", "#6b6861")
    wall(
        (-3.54, 6.82),
        (-3.54, -7.42),
        5.99,
        [
            (1.66, 1.28, 4.32, 5.52, 2),
            (10.58, 1.28, 4.47, 5.55, 2),
            (13.12, 1.02, 1.13, 2.43, 1),
            (13.12, 1.02, 3.91, 5.26, 1),
        ],
    )
    wall((-9.16, -5.26), (-3.54, -5.26), 3.33, [(2.81, 4.63, 0.09, 2.51, "bay")])
    wall(
        (-3.54, 6.82),
        (-9.16, 6.82),
        3.2,
        [(1.65, 1, 0.19, 2.34, "door"), (3.99, 1.52, 1.13, 2.35, 2)],
    )
    wall(
        (-9.16, 6.82),
        (-9.16, -5.26),
        3.17,
        [(2.1, 1.48, 1, 2.34, 2), (6, 1.48, 1, 2.34, 2), (10, 1.48, 1, 2.34, 2)],
    )
    house.poly(
        [
            (-9.16, 6.82, 3.17),
            (-9.16, -5.26, 3.17),
            (-9.16, -5.26, 3.33),
            (-9.16, 0.4, 5.26),
        ],
        siding,
        body,
    )
    wall(
        (4.33, -7.42),
        (4.33, -5.14),
        6.13,
        [(1.14, 1, 0.88, 2.46, 1), (1.14, 1, 4, 5.43, 1)],
    )
    wall(
        (4.33, 3.25),
        (4.33, 6.82),
        6.13,
        [(1.84, 1.76, 0.88, 2.46, 2), (1.84, 1.76, 4, 5.43, 2)],
    )
    for y, d in [(-5.14, 1), (3.25, -1)]:
        wall(
            (4.33 if d > 0 else 6.22, y),
            (6.22 if d > 0 else 4.33, y),
            6.16,
            [(0.95, 0.84, 1.01, 2.49, 1), (0.95, 0.84, 4.01, 5.49, 1)],
        )
    wall(
        (6.22, -5.14),
        (6.22, 3.25),
        6.12,
        [
            (1.38, 1.34, 0.89, 2.59, 2),
            (4.14, 1.17, 0.25, 2.43, "door"),
            (6.97, 1.34, 0.89, 2.59, 2),
            (1.38, 1.24, 4.13, 5.69, 2),
            (4.14, 1.12, 4.13, 5.69, 1),
            (6.97, 1.24, 4.13, 5.69, 2),
        ],
    )
    house.poly(
        [(6.22, -5.14, 6.12), (6.22, 3.25, 6.12), (6.22, -1, 8.72)],
        "wall_shingle",
        "#beb5a2",
    )
    house.box(6.22, 6.31, -1.54, -0.46, 6.6, 7.68, "wood", trim)
    house.box(6.31, 6.34, -1.45, -0.55, 6.69, 7.59, "glass", glass)
    # The porch occupies the recorded east edge. Leave the stair gap clear.
    house.box(4.32, 8.59, -7.41, 6.81, -0.34, 0.169, "wood", "#988373")
    house.box(8.59, 8.94, -1.97, -0.03, -0.22, 0.09, "stone", "#aca596")
    house.box(8.22, 8.51, -7.43, 6.8, 2.57, 2.9, "wood", trim)
    posts = (-7.19, -4.86, -2.26, 0.26, 3, 4.81, 6.59)
    for y in posts:
        house.box(
            8.26, 8.47, y - 0.105, y + 0.105, 0.167, 2.57 if lod else 2.4, "wood", trim
        )
        if not lod:
            for z in (0.165, 2.4):
                house.box(
                    8.19, 8.54, y - 0.18, y + 0.18, z, z + 0.17, "wood", "#d0c6af"
                )
    if not lod:
        for a, b in zip(posts, posts[1:]):
            if a < -1 < b:
                continue
            for z in (0.31, 1.04):
                house.box(8.31, 8.43, a + 0.105, b - 0.105, z, z + 0.075, "wood", trim)
            count = int((b - a) / 0.16)
            for j in range(1, count):
                y = a + (b - a) * j / count
                house.box(8.34, 8.4, y - 0.025, y + 0.025, 0.385, 1.04, "wood", trim)
        for y in (-1.74, -0.26):
            house.box(6.19, 6.43, y - 0.082, y + 0.082, 0.18, 2.68, "wood", trim)
        house.box(6.19, 6.51, -1.93, -0.07, 2.63, 2.79, "wood", trim)
        for y in (-1.31, -0.69):
            house.box(6.34, 6.38, y - 0.02, y + 0.02, 6.69, 7.59, "wood", trim)

    m.add(house, yaw=0.131)
