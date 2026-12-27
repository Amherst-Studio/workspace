"""Court Colonial. Two-story east block, saddle link and transverse west wing.
Surveyed envelope. Openings and finishes designed from the setting.
"""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110380_900123"]
NAME = "cloud_ma-110380_900123"
siding, body, trim, glass, accent, relief = [
    "clapboard",
    "#c3af92",
    "#ede4cd",
    "#31434b",
    "#3e5d54",
    "#547467",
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
                f.box(l - 0.68, l - 0.53, -0.16, 0, 1.69, 2.04, "metal", "#413e39")
                f.box(
                    l - 0.66,
                    l - 0.55,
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

    # North entry at the center of a five-bay composition.
    bays = (1.33, 3.52, 5.78, 8.04, 10.23)
    wall(
        (10.92, 5.32),
        (-0.63, 5.32),
        5.41,
        [(x, 1.08, 0.82, 2.48, 1) for x in bays if x != 5.78]
        + [(5.78, 1.14, 0.26, 2.4, "door")]
        + [(x, 1.03, 3.43, 4.93, 1) for x in bays],
    )
    wall(
        (-0.63, -4.39),
        (10.92, -4.39),
        6.13,
        [
            (1.75, 1.83, 0.93, 2.5, 2),
            (4.72, 1, 0.17, 2.33, "door"),
            (8.57, 3.2, 0.64, 2.52, 3),
        ]
        + [(x, 1.14, 3.51, 5.07, 1) for x in (1.8, 4.8, 7.66, 9.8)],
    )
    wall(
        (10.92, -4.39),
        (10.92, 5.32),
        5.43,
        [(x, 1.18, z, z + 1.48, 1) for x in (1.98, 7.72) for z in (0.97, 3.55)],
    )
    wall(
        (-0.63, 5.32),
        (-0.63, 3.23),
        5.43,
        [(1, 1, 1.22, 2.46, 1), (1, 1, 3.61, 4.9, 1)],
    )
    for x, d in [(-0.63, -1), (10.92, 1)]:
        house.poly(
            [(x, -4.39, 5.43), (x, 5.32, 5.43), (x, -0.28, 9.47), (x, -4.39, 6.2)][::d],
            siding,
            body,
        )
    house.poly(
        [
            (-0.63, 3.23, 2.7),
            (-0.63, -4.39, 2.7),
            (-0.63, -4.39, 5.43),
            (-0.63, 3.23, 5.43),
        ],
        siding,
        body,
    )
    slope(
        [
            (-0.85, -4.77, 5.94),
            (11.2, -4.77, 5.94),
            (11.2, -0.28, 9.55),
            (-0.85, -0.28, 9.55),
        ],
        "#756860",
    )
    slope(
        [
            (-0.85, -0.28, 9.55),
            (11.2, -0.28, 9.55),
            (11.2, 5.61, 5.21),
            (-0.85, 5.61, 5.21),
        ],
        "#72655d",
    )
    for x in (1.46, 5.07, 8.69):
        slope(
            [
                (x - 0.36, 1.9, 8.08),
                (x + 0.36, 1.9, 8.08),
                (x + 0.36, 2.82, 7.4),
                (x - 0.36, 2.82, 7.4),
            ],
            "#a6b2b7",
            "glass",
            0.13,
        )
    house.box(9.78, 10.65, -1.63, -0.87, 8.12, 10.16, "brick", "#895743")
    house.box(9.7, 10.73, -1.7, -0.8, 10.16, 10.29, "stone", "#b2a492")
    # Lower kitchen link dies into the east pitch of the transverse garage.
    slope(
        [
            (-8, -4.62, 3.35),
            (-0.6, -4.62, 3.35),
            (-0.6, -1.39, 4.97),
            (-8, -1.39, 4.97),
        ],
        "#786961",
    )
    slope(
        [(-8, -1.39, 4.97), (-0.6, -1.39, 4.97), (-0.6, 3.53, 2.65), (-8, 3.53, 2.65)],
        "#766b64",
    )
    slope(
        [
            (-12.57, -4.65, 2.53),
            (-7.82, -4.65, 5.19),
            (-7.82, 3.54, 5.19),
            (-12.57, 3.54, 2.53),
        ],
        "#73645b",
    )
    slope(
        [
            (-7.82, -4.65, 5.19),
            (-3.9, -4.65, 2.99),
            (-3.9, 3.54, 2.99),
            (-7.82, 3.54, 5.19),
        ],
        "#70615a",
    )
    wall(
        (-12.31, 3.23),
        (-12.31, -4.39),
        2.61,
        [(1.99, 1.6, 1.09, 2.32, 2), (5.68, 1.6, 1.09, 2.32, 2)],
    )
    wall(
        (-0.63, 3.23),
        (-12.31, 3.23),
        2.61,
        [(1.98, 1.48, 1.03, 2.33, 2), (7.21, 4.93, 0.09, 2.31, "bay")],
    )
    wall(
        (-12.31, -4.39),
        (-0.63, -4.39),
        2.61,
        [
            (1.39, 1, 0.16, 2.28, "door"),
            (4.53, 2.08, 0.94, 2.36, 2),
            (9.11, 2.78, 0.98, 2.33, 3),
        ],
    )
    for y, z, d in [(3.23, 2.77, -1), (-4.39, 3.44, 1)]:
        house.poly(
            [
                (-12.31, y, 2.61),
                (-0.63, y, 2.61),
                (-0.63, y, z),
                (-7.82 + (5.19 - z) / 0.56, y, z),
                (-7.82, y, 5.1),
            ][::d],
            siding,
            body,
        )
        house.box(-8.31, -7.34, y - 0.06, y + 0.06, 3.32, 4.08, "wood", trim)
        house.box(-8.22, -7.43, y - 0.077, y + 0.077, 3.41, 3.99, "glass", glass)
    if not lod:
        for x in (4.2, 6.08):
            house.box(x - 0.115, x + 0.115, 5.32, 5.55, 0.13, 2.65, "wood", trim)
            house.box(x - 0.18, x + 0.18, 5.31, 5.64, 2.53, 2.71, "wood", "#d6c9b3")
        house.box(3.81, 6.47, 5.3, 5.95, 2.71, 2.88, "wood", trim)
        house.poly(
            [(6.4, 5.89, 2.88), (3.88, 5.89, 2.88), (5.14, 5.89, 3.29)], "wood", trim
        )
        for a, b in [((3.88, 2.88), (5.14, 3.29)), ((5.14, 3.29), (6.4, 2.88))]:
            slope(
                [
                    (a[0], 5.31, a[1] + 0.08),
                    (b[0], 5.31, b[1] + 0.08),
                    (b[0], 5.95, b[1] + 0.08),
                    (a[0], 5.95, a[1] + 0.08),
                ],
                "#746963",
                "roof_asphalt",
                0.09,
            )
        for x in (0.69, 2.88, 7.4, 9.59):
            for z in (0.79, 3.42):
                for u in (x - 0.77, x + 0.77):
                    house.box(
                        u - 0.16, u + 0.16, 5.315, 5.42, z, z + 1.54, "wood", "#405047"
                    )

    m.add(house, yaw=0.026)
