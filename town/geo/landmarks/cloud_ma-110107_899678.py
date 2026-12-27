"""Two-family parcel at Goffe. Lower ell measured. Designed fanlight, west entry and rear landing.
Survey sections from the branch scan. See out/research/ma-110107_899678.md for evidence by side.
"""

from math import radians
from mesh import Mesh

NAME = "goffe_corner"
IDS = ["ma-110107_899678"]
SIDING = "clapboard"
ROOF_SLOT = "roof_asphalt"
WALL, TRIM, ROOF, DOOR, GLASS = ["#9aafab", "#f2ecd9", "#777b7b", "#284e55", "#364352"]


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

    section("y", -8.8, 2.35, [(-3.56, 5.72), (4.26, 5.72), (0.31, 7.86)])
    pitch("y", -9.07, 2.53, [(-3.82, 5.78), (0.31, 7.98), (4.51, 5.73)])
    elevation(
        "S",
        -8.8,
        -3.56,
        4.26,
        5.72,
        [(-2.14, 0.22, 1.06, 2.18, "door"), (-2.13, 3.52, 0.94, 1.43, 2)]
        + [(u, z, 1, 1.45, 2) for u in (0.47, 2.86) for z in (0.93, 3.51)],
    )
    elevation(
        "W",
        -3.56,
        -8.8,
        2.35,
        5.72,
        [(-5.9, 0.36, 1.1, 2.15, "door"), (-7.4, 1.13, 0.84, 1.27, 2)]
        + [(y, 3.63, 0.92, 1.32, 2) for y in (-7.28, -4.73, -1.91, 0.93)]
        + [(y, 0.96, 1.09, 1.46, 2) for y in (-3.24, -1.81, 0.89)],
    )
    elevation(
        "E",
        4.26,
        -8.8,
        2.35,
        5.72,
        [
            (y, z, 0.91, 1.31, 1)
            for y in (-7.4, -4.23, -0.71, 0.64)
            for z in (1.13, 3.62)
        ],
    )
    elevation(
        "N",
        2.35,
        -3.56,
        4.26,
        5.72,
        [(3.22, 1.54, 0.72, 0.82, 1), (3.22, 4, 0.71, 0.83, 1)],
    )
    section("y", 2.36, 10.15, [(-3.56, 4.46), (2.21, 4.46), (-0.62, 6.31)])
    pitch("y", 2.31, 10.39, [(-3.74, 4.51), (-0.62, 6.44), (2.42, 4.51)])
    elevation(
        "N",
        10.15,
        -3.56,
        2.21,
        4.46,
        [
            (-2.49, 1.12, 0.86, 1.32, 1),
            (0.77, 0.2, 1, 2.11, "door"),
            (-0.72, 3.06, 1.09, 1.02, 1),
        ],
    )
    elevation(
        "W",
        -3.56,
        2.35,
        10.15,
        4.46,
        [(y, 1.12, 0.88, 1.37, 1) for y in (3.78, 5.26, 8.8)],
    )
    elevation(
        "E",
        2.21,
        2.36,
        10.15,
        4.46,
        [
            (3.59, 1.39, 1, 0.83, 1),
            (6.49, 1.17, 1.09, 1.23, 1),
            (8.72, 1.17, 1.09, 1.23, 1),
        ],
    )
    # Flat hood on deep side brackets, fluted surround and plate.
    house.box(-4.49, -3.58, -6.95, -4.85, 2.82, 2.99, "wood", TRIM)
    house.box(-4.56, -3.54, -7, -4.8, 3, 3.07, "metal", "#4c5956")
    for y in (-6.71, -5.09):
        house.box(-3.78, -3.59, y - 0.09, y + 0.09, 0.09, 2.81, "wood", TRIM)
        house.tube(
            (-4.31, y, 2.8), (-3.74, y, 2.27), 0.07, n=6, slot="wood", color=TRIM
        )
    house.box(-3.81, -3.58, -6.84, -4.96, 2.65, 2.795, "wood", TRIM)
    # Radial attic light in the south gable.
    import math

    for j in range(16):
        a, b = math.pi * j / 16, math.pi * (j + 1) / 16

        def arc(r, u):
            return (0.34 + r * math.cos(u), -8.84, 6.05 + r * math.sin(u))

        house.poly([arc(0, 0), arc(0.71, a), arc(0.71, b)], "glass", GLASS)
        house.poly([arc(0.71, a), arc(0.8, a), arc(0.8, b), arc(0.71, b)], "wood", TRIM)
        if j % 4 == 0 and j and not lod:
            house.tube(arc(0, 0), arc(0.71, a), 0.022, n=5, slot="wood", color=TRIM)
    house.box(-0.52, 1.2, -8.92, -8.81, 5.96, 6.04, "wood", TRIM)
    if not lod:
        for y in (-8.46, 2.01, 9.83):
            house.tube(
                (-3.68, y, 0.2),
                (-3.68, y, 4.43 if y > 3 else 5.69),
                0.049,
                n=8,
                slot="metal",
                color=TRIM,
            )
        for z in (1.65, 2.02):
            house.box(-3.49, -3.42, -6.26, -5.54, z, z + 0.035, "wood", TRIM)
        house.box(-3.514, -3.43, -5.92, -5.88, 1.35, 2.31, "wood", TRIM)

    m.add(house, yaw=radians(2.69))
