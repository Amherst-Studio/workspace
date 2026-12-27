"""Middle Street field barn. Offset saltbox and shorter threshing ell.
Surveyed envelope. Openings and finishes designed from the setting.
"""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110112_900235"]
NAME = "cloud_ma-110112_900235"
siding, body, trim, glass, accent, relief = [
    "board_batten",
    "#864a39",
    "#c1ab89",
    "#263437",
    "#66342a",
    "#7c4834",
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
            else:
                f.box(x - 0.045, x + 0.045, -0.04, 0.13, z, t, "wood", trim)
                for u in (l + 0.06, r - 0.06):
                    f.tube(
                        (u, 0.032, z + 0.14),
                        (x, 0.032, t - 0.14),
                        0.072,
                        n=4,
                        slot="wood",
                        color=trim,
                    )
                    f.box(
                        (x + u) / 2 - 0.12,
                        (x + u) / 2 + 0.12,
                        -0.03,
                        0.13,
                        z + 1,
                        z + 1.08,
                        "metal",
                        "#383734",
                    )
                f.box(
                    l - 0.28,
                    r + 0.28,
                    -0.134,
                    -0.075,
                    t + 0.13,
                    t + 0.21,
                    "metal",
                    "#443d34",
                )
        if not lod:
            for j in (0.072, length - 0.072):
                f.box(j - 0.07, j + 0.07, -0.048, 0.012, 0.1, h - 0.16, "wood", trim)
            f.box(0.012, length - 0.012, -0.075, 0.01, h - 0.16, h, "wood", trim)
        house.add(f, (*a, 0), atan2(dy, dx))

    def range_roof(l, r, s, n, y, h, low, high, c1, c2):
        slope([(l, s, low), (r, s, low), (r, y, h), (l, y, h)], c1, "roof_seam")
        slope([(l, y, h), (r, y, h), (r, n, high), (l, n, high)], c2, "roof_seam")
        house.box(l, r, y - 0.08, y + 0.08, h - 0.04, h + 0.055, "metal", "#766258")
        if not lod:
            for i in range(1, int((r - l) / 0.63)):
                x = l + i * 0.63
                for a, b in [(s, low), (n, high)]:
                    house.tube(
                        (x, a, b), (x, y, h), 0.019, n=4, slot="metal", color="#765950"
                    )

    range_roof(
        -10.32, 4.08, -10.12, 6.52, -0.61, 8.69, 2.39, 4.01, "#935b4d", "#82726b"
    )
    range_roof(3.81, 14, 1.08, 9.45, 4.47, 7.05, 4.46, 3.13, "#a29b90", "#785248")

    # End walls above the continuous lower boards.
    def end(x, s, n, z, y, h, e, reverse=False):
        pts = [(x, s, z), (x, n, z), (x, n, e), (x, y, h)]
        house.poly(pts[::-1] if reverse else pts, siding, body)

    end(-10.07, -9.91, 6.32, 2.44, -0.61, 8.6, 4.06, True)
    end(4.07, -9.91, 6.32, 2.44, -0.61, 8.6, 4.06)
    wall(
        (-10.07, -9.91),
        (4.07, -9.91),
        2.44,
        [
            (2, 0.94, 0.86, 1.83, 2),
            (4, 0.94, 0.86, 1.83, 2),
            (8.3, 2.8, 0.11, 2.09, "slide"),
            (12, 0.95, 0.88, 1.85, 2),
        ],
    )
    wall(
        (-10.07, 6.32),
        (-10.07, -9.91),
        2.44,
        [
            (2.4, 1.48, 0.81, 1.98, 3),
            (6, 1.48, 0.81, 1.98, 3),
            (13, 1.12, 0.87, 1.93, 2),
        ],
    )
    wall(
        (3.81, 6.32),
        (-10.07, 6.32),
        4.06,
        [
            (2, 1, 0.18, 2.29, "door"),
            (5, 1.4, 1.56, 2.65, 3),
            (8, 1.4, 1.56, 2.65, 3),
            (11, 1.4, 1.56, 2.65, 3),
        ],
    )
    wall(
        (4.07, -9.91),
        (4.07, 1.31),
        2.44,
        [
            (1.63, 1.07, 0.13, 2.21, "door"),
            (5, 1.4, 0.92, 2.01, 2),
            (8.49, 3.1, 0.09, 2.17, "slide"),
        ],
    )
    wall(
        (4.07, 1.31),
        (13.77, 1.31),
        4.49,
        [
            (2.63, 3.77, 0.1, 3.51, "slide"),
            (6.24, 1.4, 1.34, 2.58, 2),
            (8.21, 1.4, 1.34, 2.58, 2),
        ],
    )
    wall(
        (13.77, 9.23),
        (3.81, 9.23),
        3.19,
        [(2.5, 2, 0.92, 2.04, 3), (7, 1.09, 0.15, 2.28, "door")],
    )
    wall((3.81, 9.23), (3.81, 6.32), 3.19, [(1.46, 1.18, 1.2, 2.13, 2)])
    wall(
        (13.77, 1.31),
        (13.77, 9.23),
        3.19,
        [(3.52, 4.1, 0.09, 2.87, "slide"), (6.56, 0.95, 1.12, 2.14, 2)],
    )
    house.poly(
        [
            (13.77, 1.31, 3.19),
            (13.77, 9.23, 3.19),
            (13.77, 4.47, 7),
            (13.77, 1.31, 4.5),
        ],
        siding,
        body,
    )
    house.poly(
        [
            (3.825, 9.23, 3.19),
            (3.825, 2.8, 3.19),
            (3.825, 2.8, 5.72),
            (3.825, 4.47, 6.98),
        ],
        siding,
        body,
    )
    # Loft hatches and iron track on the high gables.
    for x, y, z, d in [
        (4.07, -1.48, 4.25, 1),
        (-10.07, -0.8, 4.5, -1),
        (13.77, 4.53, 3.68, 1),
    ]:
        house.box(x, x + d * 0.09, y - 0.95, y + 0.95, z, z + 1.77, "wood", "#512f25")
        if not lod:
            for u in (-0.96, 0, 0.96):
                house.box(
                    x + d * 0.07,
                    x + d * 0.15,
                    y + u - 0.049,
                    y + u + 0.049,
                    z,
                    z + 1.77,
                    "wood",
                    trim,
                )
            house.box(
                x + d * 0.05,
                x + d * 0.2,
                y - 1.32,
                y + 1.32,
                z + 1.81,
                z + 1.92,
                "metal",
                "#3e3632",
            )
            for u in (-0.91, 0.91):
                house.tube(
                    (x + d * 0.16, y, z + 0.08),
                    (x + d * 0.16, y + u, z + 1.68),
                    0.055,
                    n=4,
                    slot="wood",
                    color=trim,
                )

    m.add(house, yaw=0.107)
