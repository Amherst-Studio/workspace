"""1866 conversion. Archived west facade and south bay. Rear and north fenestration designed.
Survey sections from the branch scan. See out/research/ma-110300_899468.md for evidence by side.
"""

from math import radians
from mesh import Mesh

NAME = "middle_pediment"
IDS = ["ma-110300_899468"]
SIDING = "clapboard"
ROOF_SLOT = "roof_asphalt"
WALL, TRIM, ROOF, DOOR, GLASS = ["#f5f5f0", "#e0dfda", "#68696b", "#e8e8df", "#343b40"]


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
                for k in range(0 if side == "W" else round(z / 0.16)):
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

    # Main ridge runs east from the shuttered facade. The entrance is on the right.
    section("x", -9.01, -0.71, [(-3.68, 4.27), (4.9, 4.27), (0.08, 7.24)])
    pitch("x", -9.32, -0.64, [(-3.95, 4.28), (0.08, 7.38), (5.15, 4.27)])
    elevation(
        "W",
        -9.01,
        -3.68,
        4.9,
        4.27,
        [
            (3.19, 0.89, 1.06, 1.77, 2),
            (0.94, 0.89, 1.06, 1.77, 2),
            (-1.88, 0.35, 1.05, 2.1, "door"),
        ],
    )
    elevation(
        "S",
        -3.68,
        -9.01,
        -0.71,
        4.27,
        [(-7.47, 0.98, 0.96, 1.64, 2), (-5.36, 0.98, 0.96, 1.64, 2)],
    )
    elevation(
        "N", 4.9, -9.01, -4, 4.27, [(x, 1.13, 0.94, 1.38, 2) for x in (-7.67, -5.48)]
    )
    dark = "#2b3330"
    for y in (-0.57, 1.71):
        house.box(-9.09, -9.03, y - 0.56, y + 0.56, 3.65, 5.48, "wood", TRIM)
        house.box(-9.11, -9.1, y - 0.49, y + 0.49, 3.72, 5.41, "glass", GLASS)
        if not lod:
            for z in (4.27, 4.55, 4.84):
                house.box(-9.15, -9.12, y - 0.5, y + 0.5, z, z + 0.035, "wood", TRIM)
            for u in (y - 0.17, y + 0.17):
                house.box(-9.14, -9.115, u - 0.014, u + 0.014, 3.73, 5.4, "wood", TRIM)
    for y, z in [(3.19, 0.89), (0.94, 0.89), (-0.57, 3.65), (1.71, 3.65)]:
        for u in (y - 0.81, y + 0.81):
            house.box(-9.104, -9.028, u - 0.226, u + 0.226, z, z + 1.78, "wood", dark)
            if not lod:
                for j in range(17):
                    h = z + 0.07 + j * 0.099
                    house.box(
                        -9.13,
                        -9.11,
                        u - 0.18,
                        u + 0.18,
                        h,
                        h + 0.042,
                        "wood",
                        "#313934",
                    )
    for y in (-3.29, 4.48):
        house.box(-9.34, -9.03, y - 0.51, y + 0.51, 4.14, 4.31, "wood", TRIM)
    for j in range(5):
        w = 0.51 - j * 0.074
        house.box(
            -9.14,
            -9.06,
            0.12 - w,
            0.12 + w,
            6.27 + j * 0.101,
            6.34 + j * 0.101,
            "wood",
            "#75756d",
        )
    # Pediment with a second, narrower rake board and two square posts.
    house.box(-10.52, -9.03, -3.11, -0.65, 2.72, 2.89, "wood", TRIM)
    section(
        "x", -10.5, -9.04, [(-3.11, 2.9), (-0.65, 2.9), (-1.88, 3.51)], "wood", TRIM
    )
    pitch("x", -10.64, -8.99, [(-3.27, 2.96), (-1.88, 3.66), (-0.49, 2.96)])
    for y in (-2.88, -0.88):
        house.box(-10.36, -10.21, y - 0.075, y + 0.075, 0.13, 2.71, "wood", TRIM)
        house.box(-10.4, -10.17, y - 0.12, y + 0.12, -0.43, 0.49, "stone", "#9f9b8e")
    house.box(-10.6, -9.02, -3.05, -0.71, -0.51, 0.29, "stone", "#928878")
    house.box(-10.94, -10.61, -3.08, -0.68, -0.49, 0.125, "stone", "#847b70")
    if not lod:
        for y in (-2.02, -1.74):
            house.box(-8.96, -8.91, y - 0.018, y + 0.018, 1.31, 2.27, "wood", TRIM)
        for z in (1.63, 1.96):
            house.box(-8.97, -8.93, -2.24, -1.52, z, z + 0.034, "wood", TRIM)
    # Lower rear ridge, with a shallow south-facing sunroom.
    section("x", -0.71, 8.61, [(-2.56, 5.46), (4.12, 5.46), (0.52, 6.49)])
    pitch("x", -0.8, 8.86, [(-2.645, 5.49), (0.52, 6.63), (4.34, 5.59)])
    elevation(
        "N",
        4.12,
        0.09,
        8.61,
        5.46,
        [(x, z, 0.91, 1.34, 1) for x in (1.75, 4.58, 7.37) for z in (1.14, 3.62)],
    )
    elevation(
        "E",
        8.61,
        -2.56,
        4.12,
        5.46,
        [
            (2.84, 0.22, 1.02, 2.1, "door"),
            (-1.19, 1.06, 1.1, 1.48, 2),
            (-1.19, 3.62, 1, 1.42, 2),
            (2.21, 3.62, 1, 1.42, 2),
        ],
    )
    elevation(
        "S",
        -2.56,
        -0.71,
        8.61,
        5.46,
        [(x, 4.09, 0.84, 0.94, 1) for x in (2.19, 4.96, 7.16)],
    )
    pitch("x", -0.83, 8.8, [(-5.64, 3.32), (-2.45, 3.89)])
    section("x", -0.71, 8.61, [(-5.43, 3.2), (-2.56, 3.2), (-2.56, 3.72)])
    elevation(
        "S",
        -5.43,
        -0.71,
        8.61,
        3.2,
        [(x, 0.78, 1, 1.81, 0) for x in (1.08, 2.36, 3.64, 4.92, 6.2, 7.48)],
    )
    elevation("E", 8.61, -5.43, -2.56, 3.2, [(-4, 0.76, 1.81, 1.85, 1)])
    # Projecting two-level bays.
    for y, start, end in [(-5.27, -3.63, -0.26), (5.59, -3.99, 0.09)]:
        north = y > 0
        root = 4.12 if north else -3.67
        side = "N" if north else "S"
        elevation(
            side,
            y,
            start,
            end,
            5.84,
            [((start + end) / 2, z, 1.12, 1.59, 2) for z in (1.01, 3.74)],
        )
        for s, x in [("W", start), ("E", end)]:
            elevation(
                s,
                x,
                min(y, root),
                max(y, root),
                5.84,
                [((y + root) / 2, z, 0.74, 1.5, 1) for z in (1.08, 3.76)],
            )
        section(
            "y",
            min(y, -0.12),
            max(y, 0.12),
            [(start, 5.84), (end, 5.84), ((start + end) / 2, 6.52)],
        )
        pitch(
            "y",
            min(y - 0.14, 0),
            max(y + 0.14, 0),
            [(start - 0.15, 5.91), ((start + end) / 2, 6.67), (end + 0.15, 5.91)],
        )

    # Fill the stepped return behind the projections.
    house.box(-0.73, -0.27, -3.69, -2.55, -1.19, 5.81, SIDING, WALL)
    house.box(-3.97, -0.7, 4.09, 4.87, -1.18, 4.43, SIDING, WALL)
    for y in (-3.1, -0.66):
        house.box(-10.59, -9.015, y - 0.05, y + 0.05, 2.63, 2.715, "wood", TRIM)
    # Close the visible valley cheeks below the cross roof.
    house.box(-3.62, -0.315, -3.675, -1.45, 3.72, 5.85, SIDING, WALL)
    house.box(-3.96, -0.68, 2.34, 4.18, 4.44, 5.85, SIDING, WALL)
    house.box(-0.7, -0.27, -5.42, -3.68, -1.2, 3.17, SIDING, WALL)
    house.box(-0.66, -0.297, -5.25, -2.49, 3.18, 5.8, SIDING, WALL)
    m.add(house, yaw=radians(1))
