"""Midcentury Cape. Two surveyed gables, low links and designed garden room."""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110883_899992"]
NAME = "cloud_ma-110883_899992"
siding = ("clapboard", "#aebdbd")
cover = ("roof_asphalt", "#615f60")
trim, accent, panel = "#f3ede2", "#783d33", "#994534"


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

    pitch(-11.62, 0.67, -4.93, 0.22, 5.62, 3.17, 7.3, True)
    pitch(2.28, 11.92, -4.87, 0.04, 4.68, 3.04, 6.63, True)
    wall(
        (-5.48, 0.67),
        (-5.48, -11.62),
        3,
        [
            (1.55, 1.18, 0.82, 2.31, 2),
            (3.48, 1.18, 0.82, 2.31, 2),
            (6.15, 1.06, 0.12, 2.24, "entry"),
            (8.78, 1.18, 0.82, 2.31, 2),
            (10.72, 1.18, 0.82, 2.31, 2),
        ],
    )
    wall(
        (-4.54, 11.92),
        (-4.54, 2.28),
        2.96,
        [
            (2.32, 3.52, 0.02, 2.49, "bay"),
            (5.56, 0.92, -0.07, 2.05, "yard"),
            (7.87, 1.36, 1, 2.18, 2),
        ],
    )
    wall(
        (4.75, -11.62),
        (4.75, 0.67),
        3,
        [
            (1.76, 1.39, 0.86, 2.25, 2),
            (5.62, 2.73, 0.6, 2.3, 4),
            (9.4, 1.15, 0.91, 2.22, 2),
            (11, 0.85, 1.28, 2.2, 2),
        ],
    )
    wall(
        (4.75, 2.28),
        (4.75, 11.92),
        2.96,
        [
            (1.6, 1.12, 0.9, 2.1, 2),
            (4.44, 1.1, 0.08, 2.19, "yard"),
            (7.62, 1.74, 1.2, 2.23, 3),
        ],
    )
    wall(
        (-5.48, -11.62),
        (4.75, -11.62),
        3,
        [(1.41, 0.92, 0.94, 2.25, 2), (8.97, 0.96, 0.94, 2.25, 2)],
    )
    wall((4.75, 11.92), (-4.54, 11.92), 2.96, [(7.18, 1.78, 1.16, 2.13, 3)])
    for y, sign, xs in [(-11.62, -1, [-2.1, 1.37]), (11.92, 1, [-1.38, 1.24])]:
        for x in xs:
            house.box(x - 0.54, x + 0.54, y - 0.06, y + 0.06, 3.44, 4.94, "wood", trim)
            house.box(
                x - 0.45, x + 0.45, y - 0.078, y + 0.078, 3.53, 4.85, "glass", "#374955"
            )
            house.box(x - 0.47, x + 0.47, y - 0.1, y + 0.1, 4.17, 4.23, "wood", trim)
    for x0, x1, y0, y1 in [
        (-4.54, 4.71, 0.66, 2.29),
        (-2.43, 2.42, -14.31, -11.61),
        (-0.31, 4.71, 11.91, 14.74),
    ]:
        house.box(x0 - 0.08, x1 + 0.08, y0 - 0.07, y1 + 0.07, 2.72, 2.92, *cover)
        wall((x0, y1), (x0, y0), 2.75, [((y1 - y0) / 2, 1.22, 0.9, 2.14, 2)])
        wall((x1, y0), (x1, y1), 2.75, [((y1 - y0) / 2, 1.17, 0.9, 2.14, 2)])
    wall((-2.43, -14.31), (2.42, -14.31), 2.75, [(2.43, 3.89, 0.61, 2.33, 6)])
    wall(
        (4.71, 14.74),
        (-0.31, 14.74),
        2.75,
        [(1.45, 1.1, 1.22, 2.18, 2), (3.64, 1.1, 1.22, 2.18, 2)],
    )
    house.box(-5.48, -4.54, 0.58, 0.67, -1.2, 3, *siding, skip="fl")
    house.box(-6.27, -5.45, -6.43, -4.53, 2.43, 2.58, "wood", trim)
    for y in (-6.31, -4.7):
        house.tube(
            (-5.51, y, 1.94), (-6.12, y, 2.44), 0.055, n=4, slot="wood", color=trim
        )
    if not lod:
        for d in (1.55, 3.48, 8.78, 10.72):
            for y in (0.67 - d - 0.8, 0.67 - d + 0.8):
                house.box(
                    -5.54, -5.49, y - 0.12, y + 0.12, 0.84, 2.29, "wood", "#354e53"
                )

    # Long shallow east shed visible in the laser profile.
    dormer = Mesh()
    dormer.extrude(
        [(-4.85, 5.71), (0.15, 7.25), (0.15, 7.05), (-4.85, 5.51)],
        -10.95,
        -0.47,
        *cover,
    )
    dormer.extrude(
        [(-4.68, 3.18), (-0.48, 6.86), (-4.68, 5.59)], -10.84, -0.59, *siding
    )
    house.add(dormer, yaw=1.57079632679)
    wall(
        (4.76, -10.84),
        (4.76, -0.59),
        5.56,
        [(x, 1.12, 3.93, 5.17, 2) for x in (1.36, 3.27, 6.98, 8.89)],
        bottom=3.04,
    )

    if not lod:
        for y in (-11.38, 0.41):
            house.tube(
                (-5.6, y, -0.17), (-5.6, y, 2.97), 0.052, slot="metal", color=trim
            )
        house.box(-5.65, -5.47, -1.28, -0.96, 0.91, 1.41, "metal", "#898b83")
        house.tube(
            (-5.58, -1.12, -0.3),
            (-5.58, -1.12, 0.92),
            0.033,
            slot="metal",
            color="#686b66",
        )

    m.add(house, yaw=0.114)
