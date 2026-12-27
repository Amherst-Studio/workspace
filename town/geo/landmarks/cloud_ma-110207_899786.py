"""1930 Cape Cod. Cross ridge and low west shed measured, shingle skin and doghouse dormer sash inferred.
Survey sections from the branch scan. See out/research/ma-110207_899786.md for evidence by side.
"""

from math import radians
from mesh import Mesh

NAME = "trail_cape"
IDS = ["ma-110207_899786"]
SIDING = "wall_shingle"
ROOF_SLOT = "roof_asphalt"
WALL, TRIM, ROOF, DOOR, GLASS = ["#b39d82", "#f2e6c9", "#55555a", "#385443", "#34434c"]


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
                        -0.42 + 0.01 * k,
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
            f.box(l + 0.018, r - 0.018, -0.074, -0.008, top - 0.17, top, "paint", TRIM)
        house.add(
            f,
            (0, plane, 0) if side in "SN" else (plane, 0, 0),
            radians("SENW".index(side) * 90),
        )

    section("x", -2.78, 6.65, [(-4.79, 3.95), (4.72, 3.95), (-0.24, 7.2)])
    pitch("x", -2.96, 6.86, [(-5, 4.04), (-0.24, 7.33), (4.93, 3.95)])
    elevation(
        "N",
        4.72,
        -2.78,
        6.65,
        3.95,
        [(u, 1.27, 1, 1.37, 2) for u in (-1.74, 0.38, 2.38, 3.68, 5.68)],
    )
    elevation(
        "S",
        -4.79,
        2.45,
        6.65,
        3.95,
        [(u, 1.07, 0.92, 1.49, 2) for u in (3.35, 4.55, 5.75)],
    )
    elevation("W", -2.78, -2.22, 4.72, 3.95, [])
    elevation("E", 6.65, -4.79, 4.72, 3.95, [])
    # Shallow enclosed front gallery and paired attic windows above.
    pitch("y", -4.9, 4.86, [(6.18, 3.84), (7.6, 3.39)])
    section("y", -4.79, 4.72, [(6.63, 3.29), (7.39, 3.29), (6.63, 3.55)])
    elevation(
        "E",
        7.39,
        -4.79,
        4.72,
        3.29,
        [(2.84, 0.36, 1.03, 2.09, "door")]
        + [(y, 1.04, 0.9, 1.46, 1) for y in (-3.68, -2.51, -1.34, 0.22, 1.39)],
    )
    for y in (-1.68, 1.06):
        house.box(6.67, 6.74, y - 0.53, y + 0.53, 4.2, 5.59, "wood", TRIM)
        house.box(6.75, 6.78, y - 0.45, y + 0.45, 4.29, 5.5, "glass", GLASS)
        if not lod:
            for d in (-0.75, 0.75):
                house.box(
                    6.67, 6.76, y + d - 0.16, y + d + 0.16, 4.19, 5.58, "wood", DOOR
                )
            house.box(6.79, 6.82, y - 0.46, y + 0.46, 4.91, 4.96, "wood", TRIM)
    for side, y in [("S", -4.79), ("N", 4.72)]:
        elevation(side, y, 6.65, 7.39, 3.29, [])
    # South gable extends into the valley.
    section("y", -6.18, -0.51, [(-3.1, 4.98), (2.45, 4.98), (-0.05, 7.12)])
    pitch("y", -6.4, -0.44, [(-3.28, 5.01), (-0.05, 7.26), (2.62, 5.12)])
    elevation(
        "S",
        -6.18,
        -3.1,
        2.45,
        4.98,
        [
            (-1.96, 0.24, 1, 2.04, "door"),
            (0.36, 1, 0.92, 1.32, 2),
            (1.61, 1, 0.92, 1.32, 2),
            (-0.36, 3.46, 1.06, 1.24, 2),
        ],
    )
    elevation("W", -3.1, -6.18, -2.22, 4.98, [(-4.38, 1.27, 0.99, 1.28, 2)])
    elevation("E", 2.45, -6.18, -4.79, 4.98, [(-5.52, 1.51, 0.66, 0.93, 1)])
    section("y", -2.22, 4.72, [(-8.38, 2.25), (-2.78, 2.25), (-2.78, 3.98)])
    pitch("y", -2.37, 4.86, [(-8.59, 2.34), (-2.69, 4.14)])
    elevation(
        "W",
        -8.38,
        -2.22,
        4.72,
        2.25,
        [(y, 0.75, 1.03, 1.03, 1) for y in (-1.15, 0.33, 2.13, 3.57)],
    )
    for side, y in [("N", 4.72), ("S", -2.22)]:
        elevation(
            side,
            y,
            -8.38,
            -3.1 if side == "S" else -2.78,
            2.25,
            [(x, 0.91, 0.98, 0.94, 1) for x in (-6.99, -5.52, -4.05)],
        )
    # Narrow north cross roof interrupts the continuous main slope.
    section(
        "y",
        0.95,
        4.56,
        [(1.77, 4.21), (4.28, 4.21), (4.28, 5.86), (3, 6.68), (1.77, 5.86)],
    )
    pitch("y", 0.88, 4.73, [(1.63, 5.89), (3, 6.82), (4.43, 5.89)])
    for x in (2.52, 3.53):
        house.box(x - 0.41, x + 0.41, 4.57, 4.65, 4.63, 5.76, "paint", TRIM)
        house.box(x - 0.34, x + 0.34, 4.66, 4.68, 4.7, 5.68, "glass", GLASS)
    for y in (2.13, 3.56):
        house.box(7.41, 7.54, y - 0.066, y + 0.066, 0.18, 2.65, "wood", TRIM)
    house.box(7.4, 7.72, 1.99, 3.72, 2.67, 2.84, "paint", TRIM)
    if not lod:
        for y in (1.98, 3.71):
            house.box(8.16, 8.25, y - 0.041, y + 0.041, -0.16, 1.23, "wood", DOOR)
            house.box(7.42, 8.31, y - 0.056, y + 0.056, 1.24, 1.32, "wood", DOOR)

    # Attic grille above the west lean-to, and a continuous front handrail.
    for j in range(7):
        house.box(
            -2.89, -2.79, -0.96, 0.44, 5.06 + j * 0.108, 5.12 + j * 0.108, "wood", TRIM
        )
    if not lod:
        for y in (1.98, 3.71):
            for x in (7.6, 7.81, 8.02):
                house.box(x, x + 0.039, y - 0.024, y + 0.024, 0.24, 1.235, "wood", DOOR)
    m.add(house, yaw=radians(6.29))
