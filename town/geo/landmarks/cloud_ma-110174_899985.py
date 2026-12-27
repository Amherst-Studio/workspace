"""Conventional 1987 house. Three roof systems from survey. Inferred recessed porch, carriage bays and casements.
Survey sections from the branch scan. See out/research/ma-110174_899985.md for evidence by side.
"""

from math import radians
from mesh import Mesh

NAME = "middle_curved_drive"
IDS = ["ma-110174_899985"]
SIDING = "clapboard"
ROOF_SLOT = "roof_asphalt"
WALL, TRIM, ROOF, DOOR, GLASS = ["#b8b7ab", "#f6f1e5", "#656467", "#82392b", "#304654"]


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
            f.box(l, r, -0.074, -0.008, top - 0.17, top, "paint", TRIM)
        house.add(
            f,
            (0, plane, 0) if side in "SN" else (plane, 0, 0),
            radians("SENW".index(side) * 90),
        )

    # The southern wing has a full second storey beneath a transverse ridge.
    section("x", -5.87, 5.88, [(-12.55, 5.83), (-4.11, 5.83), (-8.79, 7.91)])
    pitch("x", -6.12, 6.13, [(-12.82, 6.01), (-8.79, 8.04), (-3.91, 5.77)])
    for side, x in [("E", 5.88), ("W", -5.87)]:
        bays = (-11.39, -10.26, -7.07, -5.94) if side == "E" else (-11.1, -8.53, -5.71)
        elevation(
            side,
            x,
            -12.55,
            -4.11,
            5.83,
            [(y, z, 0.9, 1.4, 0) for y in bays for z in (0.91, 3.77)],
        )
    elevation(
        "S",
        -12.55,
        -5.87,
        5.88,
        5.83,
        [(x, z, 1.07, 1.37, 1) for x in (-4.58, -1.52, 1.52, 4.58) for z in (1, 3.82)],
    )
    elevation("N", -4.11, -5.87, 5.88, 5.83, [(4.05, 4.29, 1.05, 0.91, 1)])
    # Centre ridge carries a broad rear shed dormer and two street dormers.
    section("y", -4.1, 5.61, [(-6.8, 3.21), (2.48, 3.21), (-1.92, 6.83)])
    pitch("y", -4.22, 5.69, [(-7.03, 3.15), (-1.92, 6.97), (2.72, 3.23)])
    elevation(
        "W",
        -6.8,
        -2.49,
        5.61,
        3.21,
        [(y, 1.19, 0.89, 1.12, 0) for y in (-1.61, -0.51, 0.59, 3.23, 4.44)],
    )
    elevation("W", -5.87, -4.11, -2.49, 3.21, [(-3.3, 1.12, 0.72, 1.08, 0)])
    elevation("S", -2.49, -6.8, -5.87, 3.21, [])
    elevation("N", 5.61, -6.8, -4.35, 3.21, [(-5.48, 1.34, 0.85, 0.86, 0)])
    elevation(
        "E",
        2.48,
        -4.11,
        5.14,
        3.21,
        [
            (1.1, 0.37, 1.12, 2.11, "door"),
            (-2.84, 0.89, 1.31, 1.55, 1),
            (-1.27, 0.89, 1.31, 1.55, 1),
            (3.65, 1.13, 1.18, 1.28, 1),
        ],
    )
    section("y", -3.66, 1.43, [(-5.49, 3.42), (-1.99, 6.72), (-5.49, 5.54)])
    pitch("y", -3.8, 1.57, [(-5.63, 5.63), (-2.06, 6.87)])
    for y in (-2.92, -1.63, -0.34, 0.95):
        house.box(-5.57, -5.50, y - 0.44, y + 0.44, 4.02, 5.31, "wood", TRIM)
        house.box(-5.60, -5.58, y - 0.36, y + 0.36, 4.1, 5.23, "glass", GLASS)
    for y in (-2.7, 2.55):
        section(
            "x",
            -1.44,
            2.15,
            [(y - 1, 3.81), (y + 1, 3.81), (y + 1, 5.69), (y, 6.43), (y - 1, 5.69)],
        )
        pitch("x", -1.57, 2.37, [(y - 1.14, 5.74), (y, 6.57), (y + 1.14, 5.74)])
        house.box(2.16, 2.23, y - 0.52, y + 0.52, 4.31, 5.58, "wood", TRIM)
        house.box(2.24, 2.28, y - 0.44, y + 0.44, 4.39, 5.5, "glass", GLASS)
        house.box(2.29, 2.33, y - 0.45, y + 0.45, 4.91, 4.96, "wood", TRIM)
    # Street porch. Leave an opening in the rail at the stair.
    pitch("y", -4.16, 5.29, [(1.66, 4.12), (5.06, 3.31)], "#515755")
    house.box(2.5, 4.89, -4.08, 5.13, -1, 0.25, "wood", "#a49580")
    for y in (-3.85, -1.97, -0.11, 2.32, 4.91):
        house.box(4.61, 4.79, y - 0.09, y + 0.09, 0.26, 3.2, "wood", TRIM)
        house.box(4.57, 4.83, y - 0.13, y + 0.13, 0.27, 0.64, "wood", "#dad5c3")
    for a, c in [(-3.83, -0.12), (2.33, 4.9)]:
        house.box(4.62, 4.78, a, c, 1.19, 1.27, "wood", TRIM)
        if not lod:
            for j in range(int((c - a) / 0.155)):
                y = a + 0.1 + j * 0.155
                house.box(4.68, 4.72, y, y + 0.042, 0.32, 1.18, "wood", TRIM)
    house.box(4.91, 5.26, 0.02, 2.17, -0.52, 0.13, "stone", "#938b7a")
    # North ridge with rear half-storey under a long sloping cap.
    section("y", 4.03, 12.81, [(-4.35, 3.16), (6.69, 3.16), (1.45, 7.76)])
    pitch("y", 3.91, 13.02, [(-4.57, 3.03), (1.45, 7.88), (6.89, 3.27)])
    section("y", 5.92, 11.28, [(-3.46, 3.9), (1.18, 7.46), (-3.46, 6.02)])
    pitch("y", 5.83, 11.38, [(-3.55, 6.17), (1.22, 7.65)])
    elevation(
        "W",
        -4.35,
        5.61,
        12.81,
        3.16,
        [(7.18, 0.2, 1, 2.11, "door"), (10.56, 1.21, 1.29, 1.05, 1)],
    )
    elevation(
        "N",
        12.81,
        -4.35,
        6.69,
        3.16,
        [(u, 1.3, 1.26, 1.09, 1) for u in (-2.94, 0.77, 4.84)],
    )
    elevation("S", 5.14, 2.48, 6.69, 3.16, [(5.74, 1.29, 0.85, 1.04, 1)])
    elevation("E", 6.69, 5.14, 12.81, 3.16, [])
    for y in (7.16, 10.78):
        house.box(6.7, 6.77, y - 1.54, y + 1.54, 0.03, 2.67, "wood", TRIM)
        if not lod:
            for k in range(4):
                u = y - 1.38 + k * 0.71
                house.box(6.78, 6.8, u, u + 0.61, 2, 2.48, "glass", GLASS)
                for z in (0.17, 0.77, 1.37):
                    house.box(6.78, 6.81, u, u + 0.61, z, z + 0.49, "wood", "#dad9cd")
        house.box(-3.55, -3.48, y - 0.6, y + 0.6, 4.53, 5.8, "wood", TRIM)
        house.box(-3.58, -3.56, y - 0.52, y + 0.52, 4.61, 5.72, "glass", GLASS)
    for x in (0.58, 2.19):
        house.box(x - 0.61, x + 0.61, 12.82, 12.9, 4.1, 5.67, "wood", TRIM)
        house.box(x - 0.53, x + 0.53, 12.91, 12.93, 4.18, 5.59, "glass", GLASS)

    # Glazed sidelights brighten the deep porch.
    for y in (0.32, 1.88):
        house.box(2.5, 2.56, y - 0.118, y + 0.118, 0.59, 2.44, "wood", TRIM)
        house.box(2.57, 2.59, y - 0.081, y + 0.081, 0.68, 2.35, "glass", GLASS)
    m.add(house, yaw=radians(5.69))
