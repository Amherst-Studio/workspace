"""Late sixties Cape. Surveyed cross projections, designed parking entry and end picture window."""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110882_899855"]
NAME = "cloud_ma-110882_899855"
siding = ("wall_shingle", "#a68c73")
cover = ("roof_asphalt", "#70605a")
trim, accent, panel = "#e6e1d2", "#2f5145", "#3f6351"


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

    pitch(-13.13, 6.47, -5.11, -0.07, 5.36, 3.59, 6.97)
    pitch(6.47, 13.9, -5.11, -1.69, 3.49, 3.12, 6.06)
    pitch(-6.08, -0.77, 5.45, 8.39, 11.54, 3.31, 6.14, True)
    pitch(3.01, 6.36, 3.22, 5.69, 8.27, 3.17, 4.99, True)
    wall(
        (-13.13, 5.24),
        (-13.13, -5),
        3.51,
        [
            (1.59, 1.21, 0.68, 2.23, 2),
            (3.81, 1.08, -0.09, 2.04, "entry"),
            (7.43, 3.45, 0.47, 2.32, 4),
        ],
    )
    wall((-13.13, -5), (-11.42, -5), 3.51, [(0.87, 0.7, 1.22, 2.23, 1)])
    wall((-11.42, -5), (-11.42, -6.08), 3.22, [])
    wall(
        (-11.42, -6.08),
        (-5.57, -6.08),
        3.22,
        [(1.41, 1.46, 0.78, 2.37, 2), (4.44, 1.46, 0.78, 2.37, 2)],
    )
    wall((-5.57, -6.08), (-5.57, -5), 3.22, [])
    wall(
        (-5.57, -5),
        (6.47, -5),
        3.51,
        [
            (1.75, 1.67, 0.8, 2.28, 2),
            (4.81, 1.07, 0.12, 2.26, "entry"),
            (7.56, 1, 0.92, 2.29, 2),
            (10.18, 2.16, 0.92, 2.29, 3),
        ],
    )
    wall(
        (6.47, -5),
        (13.9, -5),
        3.03,
        [(1.56, 1.87, 0.99, 2.29, 2), (5.02, 3.33, 0.04, 2.56, "bay")],
    )
    wall(
        (13.9, -5),
        (13.9, 0.63),
        3.03,
        [(1.62, 0.91, 1.19, 2.11, 2), (4.06, 0.91, 1.19, 2.11, 2)],
    )
    wall((13.9, 0.63), (17.16, 0.63), 2.68, [(1.62, 2, 0.86, 2.18, 3)])
    wall((17.16, 0.63), (17.16, 3.37), 2.68, [(1.4, 1.04, 0.04, 2.14, "yard")])
    wall(
        (17.16, 3.37),
        (6.47, 3.37),
        3.03,
        [
            (1.58, 1.91, 0.86, 2.18, 3),
            (5.82, 1.67, 1.02, 2.22, 2),
            (9, 1.18, 1.18, 2.22, 2),
        ],
    )
    house.box(13.85, 17.24, 0.52, 3.47, 3, 3.15, *cover)
    house.box(13.88, 17.16, 0.63, 3.37, 2.64, 3.02, *siding, skip="bl")
    wall((6.47, 3.37), (6.47, 5.24), 3.51, [(0.89, 0.75, 1.16, 2.18, 1)])
    wall(
        (6.47, 5.24),
        (-3.32, 5.24),
        3.51,
        [
            (1.6, 1.3, 0.98, 2.24, 2),
            (4.48, 1, 0.13, 2.24, "yard"),
            (7.55, 2.31, 0.81, 2.24, 3),
        ],
    )
    wall((-3.32, 5.24), (-3.32, 6.36), 3.08, [])
    wall((-3.32, 6.36), (-8.15, 6.36), 3.08, [(2.4, 3.61, 0.8, 2.27, 5)])
    wall((-8.15, 6.36), (-8.15, 5.24), 3.08, [])
    wall(
        (-8.15, 5.24),
        (-13.13, 5.24),
        3.51,
        [(1.23, 0.94, 0.9, 2.2, 2), (3.45, 0.94, 0.9, 2.2, 2)],
    )
    for y in (-1.47, 1.33):
        house.box(-13.22, -13.12, y - 0.55, y + 0.55, 3.78, 5.11, "wood", trim)
        house.box(-13.24, -13.21, y - 0.45, y + 0.45, 3.88, 5.01, "glass", "#384956")
        house.box(-13.27, -13.23, y - 0.47, y + 0.47, 4.42, 4.49, "wood", trim)
    house.box(-2.18, 0.64, -6.22, -4.98, 2.47, 2.65, "metal", accent)
    for x in (-2.01, 0.36):
        house.box(x, x + 0.12, -6.11, -5.99, -0.41, 2.47, "wood", trim)
    house.box(1.21, 2.06, -2.09, -1.37, 5.26, 7.46, "brick", "#915b48")
    house.box(1.16, 2.11, -2.14, -1.32, 7.45, 7.61, "stone", "#958979")

    # Cedar eyebrow on knee braces, street-facing gable.
    house.box(-13.86, -13.11, 0.49, 2.39, 2.23, 2.37, "wood", trim)
    for y in (0.62, 2.25):
        house.tube(
            (-13.16, y, 1.7), (-13.76, y, 2.24), 0.062, n=4, slot="wood", color=accent
        )
    if not lod:
        for x in (-10.02, -6.97):
            house.box(x - 0.85, x + 0.85, -6.31, -6.1, 0.53, 0.74, "wood", accent)
            for dx in (-0.59, 0.59):
                house.box(
                    x + dx - 0.05, x + dx + 0.05, -6.25, -6.07, 0.37, 0.55, "wood", trim
                )
        house.box(-9.11, -7.69, -6.14, -6.07, 3.91, 4.98, "wood", trim)
        house.box(-9, -7.8, -6.16, -6.13, 4, 4.89, "glass", "#354352")
        house.box(-8.44, -8.36, -6.19, -6.15, 3.99, 4.91, "wood", trim)

    m.add(house, yaw=0.52)
