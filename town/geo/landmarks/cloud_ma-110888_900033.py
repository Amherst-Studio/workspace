"""East Commons cottage. Scanned intersecting ridges, designed recessed entry and yard glazing."""

from math import atan2, hypot
from mesh import Mesh


IDS = ["ma-110888_900033"]
NAME = "cloud_ma-110888_900033"
siding = ("clapboard", "#c5b490")
cover = ("roof_asphalt", "#746c65")
trim, accent, panel = "#f5f0df", "#394c54", "#506471"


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

    pitch(-6.5, 6.78, -1.12, 2.92, 7.5, 3.4, 6.98)
    pitch(-8.72, 2.54, -6.01, -3.83, 5.67, 5.01, 6.94, True, other=3.24)
    pitch(-5.63, -1.93, -8.68, -5.9, -0.95, 3.23, 4.72)
    # Cropped western return respects the gap to the adjoining roof.
    wall(
        (6.78, 7.36),
        (-6.5, 7.36),
        3.32,
        [
            (1.75, 2.44, 0.61, 2.46, 3),
            (5.32, 1.1, -0.03, 2.17, "entry"),
            (6.47, 0.58, 0.47, 2.17, 1),
            (10.13, 4.63, -0.01, 2.56, "bay"),
        ],
    )
    wall(
        (-6.5, 7.36),
        (-6.5, -1),
        3.32,
        [(2.1, 1.43, 1.33, 2.31, 2), (5.86, 1.95, 1.33, 2.31, 3)],
    )
    wall(
        (6.78, -1),
        (6.78, 7.36),
        3.32,
        [
            (1.73, 1.12, 0.74, 2.4, 2),
            (3.28, 1.12, 0.74, 2.4, 2),
            (6.64, 1.57, 1.17, 2.33, 2),
        ],
    )
    wall((-5.65, -8.58), (-1.96, -8.58), 3.14, [(1.82, 2.63, 0.72, 2.41, 3)])
    wall(
        (-1.96, -8.58),
        (5.84, -8.58),
        3.23,
        [
            (1.45, 1.1, 0.07, 2.22, "yard"),
            (3, 1.2, 0.42, 2.22, 1),
            (5.86, 2.21, 0.69, 2.4, 3),
        ],
    )
    wall(
        (-5.65, -1),
        (-5.65, -8.58),
        3.14,
        [(1.6, 0.87, 1.26, 2.33, 1), (5.4, 1.67, 0.7, 2.39, 2)],
    )
    wall(
        (5.84, -8.58),
        (5.84, -1),
        4.98,
        [(1.86, 2.1, 0.72, 2.42, 3), (5.77, 1.1, 1.33, 2.41, 2)],
    )
    wall((-6.5, -1), (-5.65, -1), 3.32, [])
    wall((5.84, -1), (6.78, -1), 3.32, [])
    # Gabled portico with square stone plinths
    pitch(7.27, 8.59, -2.38, -0.9, 0.58, 2.64, 3.82, True)
    for x in (-0.38, 2.09):
        house.box(x - 0.16, x + 0.16, 8.15, 8.47, -0.115, 0.57, "stone", "#938373")
        house.box(x - 0.09, x + 0.09, 8.22, 8.4, 0.56, 2.61, "wood", trim)
        house.box(x - 0.13, x + 0.13, 8.18, 8.44, 2.31, 2.52, "wood", trim)
    house.box(-0.51, 2.25, 7.39, 8.54, -0.58, -0.125, "concrete", "#ada490")
    for j in range(6):
        z = 4.3 + j * 0.12
        house.box(3.3, 4.24, -8.81, -8.7, z, z + 0.085, "metal", trim)

    if not lod:
        for x in (-5.93, -1.37):
            house.box(x - 0.075, x + 0.075, 7.37, 7.5, 0.24, 2.51, "wood", accent)
        for x in (-5.46, -4.34, -3.22, -2.1):
            house.box(x - 0.44, x + 0.44, 7.27, 7.32, 0.38, 1.02, "metal_panel", panel)
        for x in (-6.27, 6.59):
            house.tube(
                (x, 7.47, -0.21), (x, 7.47, 3.27), 0.058, slot="metal", color=trim
            )

    m.add(house, yaw=0.22)
