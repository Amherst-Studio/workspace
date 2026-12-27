"""1905 house. Measured stepped rear gambrel-like break. Designed Tuscan hood, paired lights and service entry.
Survey sections from the branch scan. See out/research/ma-110016_899676.md for evidence by side.
"""

from math import radians
from mesh import Mesh

NAME = "russell_front_gable"
IDS = ["ma-110016_899676"]
SIDING = "clapboard"
ROOF_SLOT = "roof_asphalt"
WALL, TRIM, ROOF, DOOR, GLASS = ["#d7cbac", "#f9f1db", "#696964", "#71372d", "#344654"]


def build(b, lod, m, pieces):
    house = Mesh()

    def section(axis, start, end, profile, slot=SIDING, color=WALL):
        # Vertical section in increasing transverse coordinates.
        part = Mesh()
        if axis == "x":
            part.extrude(profile, start, end, slot, color)
        else:
            part.extrude([(-x, z) for x, z in profile], start, end, slot, color)
        house.add(part, yaw=radians(0 if axis == "x" else 90))

    def pitch(axis, start, end, line, finish=ROOF):
        section(
            axis,
            start,
            end,
            line + [(u, z - 0.14) for u, z in reversed(line)],
            ROOF_SLOT,
            finish,
        )

    def elevation(side, plane, left, right, top, openings):
        # Stations increase east or north. Work in the viewer's frame.
        sign = 1 if side in "SE" else -1
        f = Mesh()

        def face(a, b, z, t, d, slot, color):
            if b > a and t > z:
                f.poly([(a, d, z), (b, d, z), (b, d, t), (a, d, t)], slot, color)

        holes = []
        for x, z, w, h, kind in openings:
            x *= sign
            a, c = x - w / 2, x + w / 2
            t = z + h
            holes.append((a, c, z, t))
            door = kind == "door"
            if lod:
                face(a, c, z, t, 0, "paint", TRIM)
                face(
                    a + 0.075,
                    c - 0.075,
                    z + 0.075,
                    t - 0.075,
                    -0.02,
                    "wood" if door else "glass",
                    DOOR if door else GLASS,
                )
                continue
            # Recessed leaves and panes, with solid jambs across the wall depth.
            face(a, c, z, t, 0.12, "wood" if door else "glass", DOOR if door else GLASS)
            for u in (a, c - 0.066):
                f.box(u, u + 0.066, -0.055, 0.13, z, t, "paint", TRIM)
            f.box(a - 0.045, c + 0.045, -0.092, 0.14, t, t + 0.105, "wood", TRIM)
            f.box(
                a - 0.06,
                c + 0.06,
                -0.14,
                0.15,
                z - 0.068,
                z,
                "stone" if door else "paint",
                TRIM,
            )
            if door:
                face(a + 0.16, c - 0.16, z + 0.97, t - 0.18, 0.10, "glass", GLASS)
                for u in (a + 0.13, x + 0.045):
                    f.box(
                        u,
                        u + w / 2 - 0.175,
                        0.078,
                        0.115,
                        z + 0.14,
                        z + 0.81,
                        "wood",
                        DOOR,
                    )
                f.box(
                    c - 0.16,
                    c - 0.10,
                    -0.025,
                    0.115,
                    z + 0.86,
                    z + 0.97,
                    "metal",
                    "#b28952",
                )
                f.box(
                    a - 0.31,
                    a - 0.16,
                    -0.18,
                    -0.015,
                    t - 0.42,
                    t - 0.12,
                    "metal",
                    "#403934",
                )
                face(
                    a - 0.29,
                    a - 0.18,
                    t - 0.38,
                    t - 0.16,
                    -0.19,
                    "lit_glass",
                    "#ffdf9f",
                )
                for k in range(round(z / 0.16)):
                    f.box(
                        a - 0.31 - 0.01 * k,
                        c + 0.31 + 0.01 * k,
                        -0.96 - 0.29 * k,
                        -0.01 if not k else -0.97 - 0.29 * (k - 1),
                        -0.42 + 0.01 * k + 0.001 * a,
                        z - 0.07 - 0.155 * k,
                        "stone",
                        "#999387",
                    )
            else:
                f.box(
                    a + 0.066,
                    c - 0.066,
                    0.025,
                    0.13,
                    z + h * 0.51,
                    z + h * 0.51 + 0.055,
                    "paint",
                    TRIM,
                )
                for k in range(1, kind + 1):
                    u = a + w * k / (kind + 1)
                    f.box(
                        u - 0.018,
                        u + 0.018,
                        0.051,
                        0.117,
                        z + 0.01,
                        t - 0.01,
                        "paint",
                        TRIM,
                    )
        l, r = sorted((sign * left, sign * right))
        face(l, r, -1.25, 0.18, 0, "stone", "#847e74")
        levels = sorted({0.18, top} | {h[j] for h in holes for j in (2, 3)})
        for z, t in zip(levels, levels[1:]):
            start = l
            for a, c, low, high in sorted(holes):
                if low <= z and t <= high:
                    face(start, a, z, t, 0, SIDING, WALL)
                    start = c
            face(start, r, z, t, 0, SIDING, WALL)
        if not lod:
            for u in (l + 0.02, r - 0.125):
                f.box(u, u + 0.105, -0.042, -0.006, 0.19, top - 0.02, "paint", TRIM)
            f.box(l, r, -0.074, -0.008, top - 0.17, top, "paint", TRIM)
        house.add(
            f,
            (0, plane, 0) if side in "SN" else (plane, 0, 0),
            radians("SENW".index(side) * 90),
        )

    section("y", -9.94, -0.28, [(-4.69, 5.8), (4.69, 5.8), (4.69, 6.36), (0.86, 8.48)])
    pitch("y", -10.27, -0.24, [(-4.98, 5.85), (0.86, 8.61), (4.96, 6.36)])
    elevation(
        "S",
        -9.94,
        -4.69,
        4.69,
        5.8,
        [
            (2.85, 0.37, 1.11, 2.15, "door"),
            (0, 4, 1.05, 1.41, 2),
            (-2.92, 4, 1.05, 1.41, 2),
            (2.92, 4, 1.05, 1.41, 2),
        ]
        + [(x, 1, 1.04, 1.67, 1) for x in (-3.35, -2.07, -0.48, 0.8)],
    )
    for side, x, bays in [
        ("W", -4.69, (-8.61, -5.83, -2.21)),
        ("E", 4.69, (-8.4, -6.95, -3.7, -1.38)),
    ]:
        elevation(
            side,
            x,
            -9.94,
            -0.28,
            5.8,
            [(y, z, 0.91, 1.39, 1) for y in bays for z in (1.13, 3.93)],
        )
    # High wall behind the two steps of the ell.
    elevation("N", -0.28, -4.69, 4.69, 5.8, [(3.51, 3.91, 0.88, 1.36, 1)])
    section(
        "y",
        -0.28,
        4.43,
        [
            (-4.68, 3.11),
            (2.75, 3.11),
            (2.35, 4.08),
            (2.28, 5.65),
            (-0.91, 6.49),
            (-2.7, 5.73),
            (-2.78, 3.93),
        ],
    )
    pitch(
        "y",
        -0.31,
        4.56,
        [
            (-4.89, 2.99),
            (-2.78, 4.03),
            (-2.72, 5.86),
            (-0.91, 6.62),
            (2.34, 5.8),
            (2.42, 4.13),
            (2.96, 3.02),
        ],
    )
    section("y", 4.43, 9.94, [(-4.68, 3.03), (2.75, 3.03), (-0.12, 5.75)])
    pitch("y", 4.4, 10.12, [(-4.93, 2.98), (-0.12, 5.88), (2.91, 3.03)])
    elevation(
        "N",
        9.94,
        -4.68,
        2.75,
        3.03,
        [
            (-3.44, 1, 0.8, 1.35, 1),
            (-0.87, 0.22, 1, 2.07, "door"),
            (1.63, 1.29, 0.86, 1, 1),
        ],
    )
    elevation(
        "W",
        -4.68,
        -0.28,
        9.94,
        3.11,
        [(y, 1.12, 0.86, 1.24, 1) for y in (1.04, 2.69, 6.24, 7.46, 8.68)],
    )
    elevation(
        "E",
        2.75,
        -0.28,
        9.94,
        3.11,
        [(1.72, 0.23, 1, 2.07, "door"), (5.48, 1.07, 0.96, 1.2, 1)],
    )
    # Covered strip along the drive, with slender posts and a raised skirt.
    pitch("y", 0.15, 9.98, [(2.36, 3.35), (4.82, 2.76)], "#595955")
    house.box(2.765, 4.68, 0.13, 9.92, -0.7, 0.14, "wood", "#867766")
    for y in (0.48, 3.51, 6.56, 9.65):
        house.box(4.39, 4.54, y - 0.07, y + 0.07, 0.15, 2.75, "wood", TRIM)
    for x in (1.9, 3.8):
        house.tube(
            (x, -11.14, 0.07),
            (x, -11.14, 2.83),
            0.109,
            0.085,
            n=10,
            slot="wood",
            color=TRIM,
        )
        house.box(x - 0.16, x + 0.16, -11.31, -10.98, -0.4, 0.52, "stone", "#a69982")
    house.box(1.62, 4.08, -11.44, -9.95, 2.79, 2.99, "paint", TRIM)
    pitch("y", -11.56, -9.88, [(1.5, 3.11), (2.85, 3.69), (4.2, 3.11)])
    section("y", -11.43, -9.97, [(1.62, 3), (4.08, 3), (2.85, 3.56)], "wood", TRIM)
    if not lod:
        for x in (-0.4, 0.4):
            house.box(x - 0.29, x + 0.29, -10.01, -9.95, 6.38, 7.18, "glass", GLASS)
            for z in (6.31, 7.18):
                house.box(x - 0.35, x + 0.35, -10.08, -9.96, z, z + 0.065, "wood", TRIM)
        for j in range(4):
            house.box(
                2.49 + j * 0.22, 2.52 + j * 0.22, -9.89, -9.82, 1.36, 2.34, "wood", DOOR
            )

    house.box(1.03, 1.65, 4.41, 5.02, 4.78, 7.02, "brick", "#855345")
    m.add(house, yaw=radians(2.39))
