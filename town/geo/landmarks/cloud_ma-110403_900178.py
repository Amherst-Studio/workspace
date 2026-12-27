"""Newton Lane, 1966 ranch. Lower west garage pitch and dark roof repair.
Surveyed envelope. Openings and finishes designed from the setting.
"""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110403_900178"]
NAME = "cloud_ma-110403_900178"
siding, body, trim, glass, accent, relief = [
    "wall_shingle",
    "#849799",
    "#e4daca",
    "#273e48",
    "#e1cdac",
    "#b7a68b",
]


def build(b, lod, m, pieces):
    house = Mesh()

    def slope(points, color, slot="roof_asphalt", thickness=0.15):
        # Fascia follows the pitched perimeter, including the rakes.
        house.poly(points, slot, color)
        lower = [(x, y, z - thickness) for x, y, z in points]
        house.poly(lower[::-1], "wood", trim)
        for i in range(len(points)):
            if points[i - 1][0] == points[i][0] == -3.3:
                continue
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
                    z + (t - z) * 0.38 - 0.022,
                    z + (t - z) * 0.38 + 0.022,
                    "wood",
                    trim,
                )

            elif k == "door":
                for j in range(3):
                    panel(
                        l + 0.15,
                        r - 0.15,
                        t - 0.38 - 0.24 * j,
                        t - 0.19 - 0.24 * j,
                        0.094,
                        "glass",
                        glass,
                    )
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
                f.box(l - 0.34, l - 0.19, -0.16, 0, 1.69, 2.04, "metal", "#413e39")
                f.box(
                    l - 0.32,
                    l - 0.21,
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
                    z - 0.075,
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

    # Garage and living wing share the ridge line but not the south pitch.
    for l, r, h, z in [(-11.14, -3.3, 4.47, 2.78), (-3.3, 11.14, 4.65, 3.0)]:
        slope(
            [(l, -4.95, z), (r, -4.95, z), (r, -0.86, h), (l, -0.86, h)],
            "#474649" if l < -4 else "#636268",
        )
        slope(
            [(l, -0.86, h), (r, -0.86, h), (r, 4.89, 2.46), (l, 4.89, 2.46)], "#55565a"
        )
        wall(
            (max(l, -10.84), -4.6),
            (min(r, 10.84), -4.6),
            z,
            [(3.46, 4.94, 0.09, 2.3, "bay")]
            if l < -4
            else [
                (2.5, 3.29, 0.64, 2.29, 4),
                (5.49, 1.04, 0.24, 2.35, "door"),
                (8.09, 1.18, 1.24, 2.33, 1),
                (11.78, 2.1, 1.05, 2.33, 2),
            ],
            "brick" if l < -4 else siding,
            "#905d48" if l < -4 else body,
        )
    for y, z1, z2 in [(-4.95, 2.78, 3), (4.89, 2.46, 2.46)]:
        step = [
            (-3.3, y, z1 - 0.15),
            (-3.3, -0.86, 4.32),
            (-3.3, -0.86, 4.65),
            (-3.3, y, z2),
        ]
        house.poly(step[::-1] if y < 0 else step, "wood", trim)
    wall(
        (10.84, 4.6),
        (-10.84, 4.6),
        2.45,
        [
            (2, 1.7, 0.96, 2.19, 2),
            (5, 1.1, 1.39, 2.18, 1),
            (8, 2.12, 1, 2.16, 3),
            (11.3, 1, 0.15, 2.26, "door"),
            (13.43, 1.54, 1.13, 2.16, 2),
            (18, 2.18, 1.26, 2.15, 3),
        ],
    )
    wall(
        (10.84, -4.6),
        (10.84, 4.6),
        2.45,
        [(2.28, 1.2, 0.96, 2.16, 1), (6.9, 1.2, 0.96, 2.16, 1)],
    )
    wall(
        (-10.84, 4.6),
        (-10.84, -4.6),
        2.45,
        [(1.55, 1, 0.14, 2.24, "door"), (5.63, 2.68, 1.44, 2.1, 3)],
        "brick",
        "#905d48",
    )
    for x, z, h in [(-10.84, 2.78, 4.47), (10.84, 3, 4.65)]:
        p = [(x, -4.6, 2.45), (x, 4.6, 2.45), (x, -0.86, h - 0.1), (x, -4.6, z + 0.07)]
        house.poly(p if x > 0 else p[::-1], "clapboard", "#d0c4ac")
        house.box(x - 0.05, x + 0.05, -1.29, -0.42, 3.1, 3.68, "metal", "#4f504a")
        if not lod:
            for i in range(5):
                house.box(
                    x - 0.08,
                    x + 0.08,
                    -1.3,
                    -0.41,
                    3.11 + i * 0.11,
                    3.15 + i * 0.11,
                    "wood",
                    trim,
                )
    house.box(-7.3, -6.67, -2.42, -1.76, 3.54, 4.91, "brick", "#875542")
    house.box(-7.37, -6.6, -2.49, -1.69, 4.91, 5.04, "stone", "#aaa297")
    if not lod:
        for x in (0.98, 3.39):
            house.box(x - 0.08, x + 0.08, -5.61, -5.45, -0.21, 2.56, "wood", "#ede1cd")
            house.box(x - 0.16, x + 0.16, -5.69, -5.37, -0.26, 0.53, "brick", "#85513d")
        slope(
            [
                (0.65, -5.93, 2.6),
                (3.72, -5.93, 2.6),
                (3.72, -4.59, 2.82),
                (0.65, -4.59, 2.82),
            ],
            "#514e48",
        )
        for x in (4.59, 6.77, 7.16, 9.85):
            house.box(x - 0.17, x + 0.17, -4.72, -4.61, 1.15, 2.37, "wood", "#394f53")

    m.add(house, yaw=0.06)
