"""Solar outbuilding. Surveyed offset ridge and aerial panel groups, designed agricultural openings."""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110894_899949"]
NAME = "cloud_ma-110894_899949"
siding = ("board_batten", "#944837")
cover = ("roof_seam", "#aaa9a2")
trim, accent, panel = "#e6d8ba", "#503f36", "#775744"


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

    pitch(-15.55, 15.55, -7.86, -0.92, 7.86, 3.86, 6.5)
    wall(
        (-15.55, 7.7),
        (-15.55, -7.7),
        3.8,
        [
            (2.2, 1.4, 1.3, 2.62, 3),
            (7.7, 4.6, 0.08, 3.36, "bay"),
            (12, 1.1, 0.09, 2.24, "entry"),
        ],
    )
    wall(
        (15.55, -7.7),
        (15.55, 7.7),
        3.8,
        [
            (3.3, 3.6, -0.24, 3.12, "bay"),
            (8, 1.2, 1.42, 2.6, 2),
            (11.9, 3.6, -0.21, 3.1, "bay"),
        ],
    )
    wall(
        (-15.55, -7.7),
        (15.55, -7.7),
        3.8,
        [(x, 1.62, 1.64, 2.74, 3) for x in (2, 5, 8, 11, 15.5, 20, 23, 26, 29)],
    )
    wall(
        (15.55, 7.7),
        (-15.55, 7.7),
        3.8,
        [
            (4, 4.3, -0.16, 3.22, "bay"),
            (9, 1.1, -0.1, 2, "yard"),
            (13, 1.45, 1.55, 2.6, 3),
            (17, 1.45, 1.55, 2.6, 3),
            (22, 4.4, 0.03, 3.35, "bay"),
            (27.5, 1.6, 1.4, 2.62, 3),
        ],
    )
    for bank in (-14.3, -7.05, 0.35, 7.6):
        for j in range(1 if lod else 6):
            x = bank + j * 1.1
            w = 6.55 if lod else 1.06
            for y in (-6.82, -4.54):
                house.poly(
                    [
                        (u, v, 6.61 + (v + 0.92) * 2.64 / 6.94)
                        for u, v in [
                            (x, y),
                            (x + w, y),
                            (x + w, y + 2.23),
                            (x, y + 2.23),
                        ]
                    ],
                    "metal_panel",
                    "#273548",
                )
    if not lod:
        for x in (-15.55, 15.55):
            for j in range(7):
                z = 4.28 + j * 0.105
                house.box(x - 0.09, x + 0.09, -1.64, -0.2, z, z + 0.073, "wood", accent)
        for j in range(1, 62):
            x = -15.5 + j * 0.5
            house.tube(
                (x, -0.92, 6.5),
                (x, 7.83, 3.87),
                0.024,
                n=5,
                slot="metal",
                color="#807f77",
            )

    if not lod:
        house.box(-16.27, -15.51, -5.15, -3.46, 2.47, 2.58, "metal", trim)
        for y in (-4.99, -3.64):
            house.tube(
                (-15.6, y, 1.96),
                (-16.15, y, 2.48),
                0.043,
                n=5,
                slot="metal",
                color=accent,
            )
        for x in (-15.31, -0.2, 15.31):
            for y in (-7.81, 7.81):
                house.tube(
                    (x, y, -0.6), (x, y, 3.76), 0.068, n=7, slot="metal", color=trim
                )
        for y in (-7.81, 7.81):
            house.box(-15.6, 15.6, y - 0.09, y + 0.09, 3.61, 3.78, "metal", trim)

    m.add(house, yaw=0.099)
