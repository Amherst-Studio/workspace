"""Duplex parcel. Three measured ridge levels, designed paired entries and rear workshop."""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110873_899924"]
NAME = "cloud_ma-110873_899924"
siding = ("clapboard", "#e1cf9f")
cover = ("roof_asphalt", "#807e78")
trim, accent, panel = "#f5eedb", "#425c52", "#536e61"


def build(b, lod, m, pieces):
    house = Mesh()

    def wall(start, end, height, bays, finish=siding, bottom=-0.32):
        """Openings run left to right when facing this elevation."""
        x, y = start
        dx, dy = end[0] - x, end[1] - y
        length = hypot(dx, dy)
        w = Mesh()
        box = w.box

        def face(l, r, z, t, slot, color, depth=0):
            if r - l > 0.001 and t - z > 0.001:
                w.poly(
                    [(l, depth, z), (r, depth, z), (r, depth, t), (l, depth, t)],
                    slot,
                    color,
                )

        if bottom < 0:
            face(0, length, -1.2, bottom, "concrete", "#918c81")
        last = 0
        for center, width, sill, head, kind in bays:
            l, r = center - width / 2, center + width / 2
            assert last <= l < r <= length and head < height, (start, center, height)
            face(last, l, bottom, height, *finish)
            face(l, r, bottom, sill, *finish)
            face(l, r, head, height, *finish)
            last = r
            door = kind in ("entry", "yard", "bay")
            face(
                l,
                r,
                sill,
                head,
                "wood" if door else "glass",
                accent if door else "#395366",
                0 if lod else 0.115,
            )
            if lod:
                continue
            for a in (l, r):
                box(
                    a - 0.048,
                    a + 0.048,
                    -0.082,
                    0.13,
                    sill - 0.035,
                    head + 0.04,
                    "wood",
                    trim,
                )
            box(l - 0.08, r + 0.08, -0.107, 0.14, head, head + 0.108, "wood", trim)
            box(
                l - 0.065,
                r + 0.065,
                -0.148,
                0.15,
                sill - 0.07,
                sill + 0.015,
                "stone" if door else "wood",
                trim,
            )
            if kind == "bay":
                for j in range(1, 6):
                    z = sill + (head - sill) * j / 6
                    box(
                        l + 0.05,
                        r - 0.05,
                        0.078,
                        0.116,
                        z - 0.016,
                        z + 0.016,
                        "metal",
                        "#423e37",
                    )
                for j in range(4):
                    a = l + 0.16 + j * (width - 0.19) / 4
                    face(
                        a,
                        a + width * 0.18,
                        head - 0.86,
                        head - 0.56,
                        "glass",
                        "#273a43",
                        0.067,
                    )
            elif door:
                face(
                    l + 0.14,
                    r - 0.14,
                    sill + 1.05,
                    head - 0.17,
                    "glass",
                    "#344952",
                    0.084,
                )
                box(
                    l + 0.13,
                    r - 0.13,
                    0.055,
                    0.12,
                    sill + 0.2,
                    sill + 0.85,
                    "wood",
                    panel,
                )
                box(
                    r - 0.16,
                    r - 0.115,
                    -0.054,
                    0.119,
                    sill + 0.88,
                    sill + 1.03,
                    "metal",
                    "#ba9658",
                )
                if kind != "bay":
                    box(
                        l - 0.14,
                        r + 0.14,
                        -0.58,
                        0.01,
                        -0.93,
                        sill - 0.074,
                        "concrete",
                        "#a6a398",
                    )
                box(
                    l - 0.27,
                    l - 0.12,
                    -0.17,
                    0.02,
                    sill + 1.55,
                    sill + 1.85,
                    "metal",
                    "#343533",
                )
                box(
                    l - 0.255,
                    l - 0.135,
                    -0.19,
                    -0.16,
                    sill + 1.6,
                    sill + 1.81,
                    "lit_glass",
                    "#ffdfaa",
                )
            else:
                mid = (head + sill) / 2
                box(
                    l + 0.04,
                    r - 0.04,
                    0.014,
                    0.12,
                    mid - 0.03,
                    mid + 0.03,
                    "wood",
                    trim,
                )
                for j in range(1, kind):
                    a = l + width * j / kind
                    box(
                        a - 0.024,
                        a + 0.024,
                        -0.014,
                        0.1,
                        sill + 0.01,
                        head,
                        "wood",
                        trim,
                    )
        face(last, length, bottom, height, *finish)
        box(0, length, -0.085, 0.02, height - 0.15, height, "wood", trim, skip="du")
        if not lod:
            for a in (0.064, length - 0.064):
                box(
                    a - 0.063,
                    a + 0.063,
                    -0.048,
                    0.012,
                    bottom + 0.01,
                    height - 0.16,
                    "wood",
                    trim,
                    skip="du",
                )
        house.add(w, (x, y, 0), atan2(dy, dx))

    def pitch(a, b, left, ridge, right, eave, peak, turn=False, other=None):
        # Section in the plane normal to the ridge, with a solid rake.
        roof = Mesh()
        high = other if other is not None else eave
        roof.extrude(
            [
                (left, eave),
                (ridge, peak),
                (right, high),
                (right, high - 0.16),
                (ridge, peak - 0.16),
                (left, eave - 0.16),
            ],
            a - 0.14,
            b + 0.14,
            *cover,
        )
        for u, sign in [(a, -1), (b, 1)]:
            points = [
                (u, left, eave - 0.08),
                (u, right, high - 0.08),
                (u, ridge, peak - 0.08),
            ]
            if high < eave:
                points.insert(1, (u, left, high - 0.08))
            roof.poly(points[::sign], *siding)
        if not lod:
            roof.tube(
                (a - 0.15, ridge, peak),
                (b + 0.15, ridge, peak),
                0.065,
                n=6,
                slot="metal",
                color=cover[1],
            )
        house.add(roof, yaw=1.57079632679 if turn else 0)

    pitch(-13.95, -6.3, -5.82, -2.92, 0.72, 5.24, 7.36)
    pitch(-7.45, 1.44, -3.72, -0.72, 2.98, 4.48, 6.6)
    pitch(1.44, 12.5, -2.54, 1.87, 5.62, 3.37, 6.26)
    wall(
        (-13.95, 0.58),
        (-13.95, -5.68),
        5.13,
        [
            (1.14, 1.02, 0.09, 2.22, "entry"),
            (3.12, 1.07, 0.09, 2.22, "entry"),
            (5.1, 1.02, 0.85, 2.39, 2),
        ],
    )
    wall(
        (-13.95, -5.68),
        (-6.3, -5.68),
        5.13,
        [(x, 1, 0.8, 2.35, 2) for x in (1.44, 3.8, 6.23)],
    )
    wall((-6.3, -5.68), (-6.3, -3.59), 5.13, [(1, 0.68, 1.27, 2.32, 2)])
    wall(
        (-6.3, -3.59),
        (1.65, -3.59),
        4.39,
        [
            (1.5, 1.52, 0.86, 2.23, 3),
            (4.3, 1, 0.04, 2.17, "yard"),
            (6.5, 1, 0.9, 2.2, 2),
        ],
    )
    wall((1.65, -3.59), (1.65, -2.42), 4.39, [])
    wall(
        (1.65, -2.42),
        (12.5, -2.42),
        3.28,
        [
            (2, 1.72, 0.75, 2.09, 3),
            (5, 1.3, 0.75, 2.09, 2),
            (8.6, 3, -0.18, 2.47, "bay"),
        ],
    )
    wall(
        (12.5, -2.42),
        (12.5, 5.5),
        3.28,
        [(2.2, 1.2, 0.8, 2.15, 2), (5.8, 1.88, 0.8, 2.15, 3)],
    )
    wall(
        (12.5, 5.5),
        (1.65, 5.5),
        3.28,
        [(x, 1.35, 1.13, 2.12, 2) for x in (2, 4.45, 8.8)],
    )
    wall((1.65, 5.5), (1.65, 2.86), 3.28, [(1.4, 0.92, 0.93, 2.18, 2)])
    wall(
        (1.65, 2.86),
        (-7.45, 2.86),
        4.39,
        [(x, 1.06, 0.87, 2.31, 2) for x in (1.55, 3.4, 6.7)],
    )
    wall((-7.45, 2.86), (-7.45, 0.58), 4.39, [(1, 0.77, 1.3, 2.25, 2)])
    wall(
        (-7.45, 0.58),
        (-13.95, 0.58),
        5.13,
        [(1.3, 0.96, 0.9, 2.33, 2), (4.72, 0.96, 0.9, 2.33, 2)],
    )
    # Upper sash and projecting hood over the two front doors.
    for x, y, yaw, count in [
        (-13.96, 0.58, -1.5708, 3),
        (-13.95, -5.69, 0, 3),
        (-7.45, 0.59, 3.14159, 2),
    ]:
        row = Mesh()
        for j in range(count):
            a = 1.13 + j * (2.34 if yaw == 0 else 2)
            row.box(a - 0.56, a + 0.56, -0.074, 0, 3, 4.63, "wood", trim)
            row.box(a - 0.46, a + 0.46, -0.09, -0.072, 3.1, 4.53, "glass", "#344c58")
            row.box(a - 0.48, a + 0.48, -0.12, -0.085, 3.78, 3.85, "wood", trim)
        house.add(row, (x, y, 0), yaw)
    house.box(-15.03, -13.92, -3.48, 0.34, 2.47, 2.65, "metal", accent)
    for y in (-3.31, 0.16):
        house.box(-14.93, -14.8, y, y + 0.13, -0.26, 2.49, "wood", trim)
    house.box(-11.52, -10.94, -3.33, -2.69, 6.5, 8.34, "brick", "#985442")
    house.box(-11.58, -10.88, -3.39, -2.63, 8.33, 8.49, "stone", "#988e80")
    # Close the step between unequal roof heights.
    house.box(-6.36, -6.3, -3.59, 0.58, 4.03, 5.13, *siding, skip="lfbdu")

    house.box(-3.07, -2.48, -0.95, -0.27, 5.71, 7.39, "brick", "#895343")
    house.box(-3.14, -2.41, -1.02, -0.2, 7.38, 7.54, "stone", "#988e80")
    if not lod:
        for y in (-0.54, -2.54):
            house.box(-14.09, -14.02, y - 0.48, y + 0.48, 2.25, 2.34, "wood", accent)
        for x in (-13.75, -6.54):
            house.tube(
                (x, -5.8, -0.28), (x, -5.8, 5.11), 0.056, slot="metal", color=trim
            )

    m.add(house, yaw=0.09)
