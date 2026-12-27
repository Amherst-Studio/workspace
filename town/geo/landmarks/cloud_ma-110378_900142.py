"""Newton Lane court workshop. Long eaves and four glazed vehicle bays.
Surveyed envelope. Openings and finishes designed from the setting.
"""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110378_900142"]
NAME = "cloud_ma-110378_900142"
siding, body, trim, glass, accent, relief = [
    "board_batten",
    "#777b68",
    "#e4ddc6",
    "#263842",
    "#484e43",
    "#5c6559",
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
                    z + (t - z) * 0.61 - 0.022,
                    z + (t - z) * 0.61 + 0.022,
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

    # Slight diagonal in the crown, with a deeper north slope.
    s, n = -5.08, 5.08
    l, r = -11.64, 11.64
    a, b = (-11.94, -0.94, 8.13), (11.94, -0.55, 8.14)
    slope([(-11.94, -5.45, 4.6), (11.94, -5.45, 4.4), b, a], "#705b4f")
    slope([a, b, (11.94, 5.46, 3.84), (-11.94, 5.46, 3.52)], "#524c48")
    wall(
        (l, s),
        (r, s),
        4.58,
        [
            (3.49, 3.84, 0.09, 3.39, "bay"),
            (8.2, 3.84, 0.09, 3.39, "bay"),
            (13.04, 3.84, 0.09, 3.39, "bay"),
            (17.4, 3.1, 0.09, 2.94, "bay"),
            (20.29, 1, 0.13, 2.26, "door"),
            (21.93, 1.32, 1.16, 2.3, 2),
        ],
    )
    wall(
        (r, n),
        (l, n),
        3.7,
        [(x, 2.48, 1.46, 2.85, 3) for x in (2.65, 7.03, 11.6, 16.18, 20.54)],
    )
    for x, y, z, top, sign in [(l, -0.94, 3.74, 4.83, -1), (r, -0.55, 4, 4.61, 1)]:
        wall(
            (x, -sign * 5.08),
            (x, sign * 5.08),
            3.7,
            [(2.33, 1.57, 1.26, 2.64, 2), (7.86, 1.57, 1.26, 2.64, 2)],
        )
        g = [(x, s, 3.7), (x, n, 3.7), (x, n, z), (x, y, 8.07), (x, s, top)]
        house.poly(g[::sign], siding, body)
        house.box(x, x + sign * 0.101, y - 1.06, y + 1.06, 4.42, 6.18, "wood", trim)
        for u in (-0.5, 0.5):
            house.box(
                x + sign * 0.095,
                x + sign * 0.132,
                y + u - 0.44,
                y + u + 0.44,
                4.54,
                6.06,
                "glass",
                glass,
            )
            if not lod:
                house.box(
                    x + sign * 0.123,
                    x + sign * 0.16,
                    y + u - 0.44,
                    y + u + 0.44,
                    5.28,
                    5.34,
                    "wood",
                    trim,
                )
    # Follow the differing surveyed eaves above the frieze.
    house.poly([(l, s, 4.58), (r, s, 4.58), (r, s, 4.65), (l, s, 4.85)], siding, body)
    house.poly([(r, n, 3.7), (l, n, 3.7), (l, n, 3.75), (r, n, 4.06)], siding, body)
    if not lod:
        for x in (-10.76, -5.76, -1.03, 3.72, 7.78, 11.16):
            house.box(
                x - 0.118, x + 0.118, -5.25, -5.09, -0.14, 4.39, "wood", "#d3c5a7"
            )
            house.box(
                x - 0.165, x + 0.165, -5.32, -5.075, -0.18, 0.55, "stone", "#908574"
            )
        for x in (-8.15, -3.44, 1.4, 5.76):
            house.tube(
                (x, -5.08, 4.1),
                (x, -5.59, 4.1),
                0.041,
                n=6,
                slot="metal",
                color="#383d38",
            )
            house.lathe(
                [(0.26, 3.91), (0.09, 4.06), (0.04, 4.13)],
                n=12,
                center=(x, -5.59),
                slot="metal",
                color="#363e3a",
            )
        for x in (-10.9, -6.82, -2.26, 2.27, 6.77, 10.9):
            house.box(x - 0.06, x + 0.06, 5.08, 5.21, -0.16, 3.53, "wood", "#b9b49f")
        house.box(-11.85, -11.63, -0.21, 0.27, 1.12, 1.87, "metal", "#888b83")
        house.tube(
            (-11.71, 0, 0), (-11.71, 0, 1.12), 0.045, n=6, slot="metal", color="#727570"
        )

    m.add(house, yaw=0.034)
