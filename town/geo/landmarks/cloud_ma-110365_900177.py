"""Newton Lane hip, 1965 ranch with south collector bank.
Surveyed envelope. Openings and finishes designed from the setting.
"""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110365_900177"]
NAME = "cloud_ma-110365_900177"
siding, body, trim, glass, accent, relief = [
    "clapboard",
    "#b6b492",
    "#eee5d2",
    "#344954",
    "#84412f",
    "#a45a43",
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
                    z + (t - z) * 0.68 - 0.022,
                    z + (t - z) * 0.68 + 0.022,
                    "wood",
                    trim,
                )

            elif k == "door":
                panel(l + 0.15, r - 0.15, t - 0.64, t - 0.15, 0.094, "glass", glass)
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
            f.box(0, length, -0.075, 0.01, h - 0.16, h, "wood", trim)
        house.add(f, (*a, 0), atan2(dy, dx))

    # Low hipped ends converge on a ridge set south of center.
    A, B, C, D = (
        (-13.43, -5.15, 2.98),
        (13.43, -5.15, 2.98),
        (13.43, 5.08, 2.55),
        (-13.43, 5.08, 2.55),
    )
    L, R = (-9.25, -1, 4.85), (9.16, -1, 4.85)
    for face in ([A, B, R, L], [B, C, R], [C, D, L, R], [D, A, L]):
        slope(face, "#999891")
    wall(
        (-13.12, -4.77),
        (13.12, -4.77),
        3.08,
        [
            (2, 1.7, 1, 2.33, 2),
            (5.25, 1.7, 1, 2.33, 2),
            (9.9, 3.5, 0.59, 2.42, 3),
            (13, 1.08, 0.23, 2.36, "door"),
            (14, 0.48, 0.42, 2.35, 1),
            (17, 2.12, 1.06, 2.36, 2),
            (22.68, 5.3, 0.09, 2.41, "bay"),
        ],
    )
    wall(
        (13.12, -4.77),
        (13.12, 4.77),
        2.55,
        [(2, 1.46, 1.15, 2.18, 2), (6.62, 1, 0.15, 2.23, "door")],
    )
    wall(
        (13.12, 4.77),
        (-13.12, 4.77),
        2.64,
        [
            (3, 2, 1.24, 2.16, 2),
            (8, 1.9, 0.99, 2.2, 2),
            (11, 1, 0.16, 2.26, "door"),
            (14, 2.5, 0.78, 2.2, 3),
            (17, 0.8, 1.55, 2.25, 1),
            (21, 1.76, 1, 2.23, 2),
            (24, 1, 1, 2.23, 1),
        ],
    )
    wall(
        (-13.12, 4.77),
        (-13.12, -4.77),
        2.56,
        [(2, 1.9, 1.09, 2.24, 2), (7, 1.88, 1.09, 2.24, 2)],
    )
    for x in (-13.12, 13.12):
        p = [(x, -4.77, 2.55), (x, 4.77, 2.65), (x, 3.64, 3.1), (x, -4.77, 3.1)]
        house.poly(p if x > 0 else p[::-1], siding, body)
    house.box(-5.98, -5.04, 0.72, 1.94, 3.45, 5.44, "brick", "#875744")
    house.box(-6.06, -4.96, 0.64, 2.02, 5.44, 5.55, "concrete", "#b3ac9c")
    for i in range(8):
        for j in range(3):
            x, y = -3.56 + i * 1.04, -4.81 + j * 1.16

            def cell(u, v):
                return (u, v, 4.96 + 0.451 * (v + 1))

            slope(
                [cell(x, y), cell(x + 1, y), cell(x + 1, y + 1.11), cell(x, y + 1.11)],
                "#26374a",
                "glass",
                0.06,
            )
    if not lod:
        # Stone surround and a low cantilever over the sidelighted door.
        for x in (-1.43, 1.42):
            house.box(x - 0.34, x + 0.34, -4.91, -4.78, -0.17, 2.68, "stone", "#94806b")
        house.box(-1.88, 1.88, -5.95, -4.76, 2.61, 2.75, "wood", "#605043")
        house.box(-1.89, 1.89, -5.98, -4.75, 2.75, 2.81, "metal", "#857763")
        for x in (-12.83, 12.83):
            house.tube((x, -4.9, 0.07), (x, -4.9, 2.98), 0.059, n=8, color=trim)

    m.add(house, yaw=0.093)
