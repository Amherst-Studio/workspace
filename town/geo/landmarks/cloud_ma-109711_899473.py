"""Green roof over the West Street court. Loft, wagon doors and battens inferred.
Survey sections from the branch scan. See out/research/ma-109711_899473.md for evidence by side.
"""

from math import radians
from mesh import Mesh

NAME = "west_court_barn"
IDS = ["ma-109711_899473"]
SIDING = "board_batten"
ROOF_SLOT = "roof_seam"
WALL, TRIM, ROOF, DOOR, GLASS = ["#964c38", "#e5d6b7", "#577669", "#48594c", "#35434a"]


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
                        a - 0.31,
                        c + 0.31,
                        -0.96 - 0.29 * k,
                        -0.01 if not k else -0.97 - 0.29 * (k - 1),
                        -0.42,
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

    # Offset ridge above the wagon floor. North wall faces the paved court.
    section(
        "x",
        -9.47,
        9.47,
        [(-4.17, 4.23), (4.17, 4.23), (4.17, 4.28), (-1, 7.39), (-4.17, 5.49)],
    )
    pitch("x", -9.72, 9.72, [(-4.46, 5.41), (-1, 7.51), (4.36, 4.28)])
    elevation(
        "S",
        -4.17,
        -9.47,
        9.47,
        4.23,
        [(x, 2.67, 1.12, 0.89, 2) for x in (-7.6, -4.1, -0.6, 2.9, 6.4)],
    )
    elevation(
        "E",
        9.47,
        -4.17,
        4.17,
        4.23,
        [(2.73, 0.21, 1.02, 2.15, "door"), (-1, 2, 1.38, 1.17, 2)],
    )
    elevation("W", -9.47, -4.17, 4.17, 4.23, [(2.81, 1.58, 0.88, 1.2, 1)])
    elevation(
        "N",
        4.17,
        -9.47,
        9.47,
        4.23,
        [(-7.78, 0.22, 1, 2.13, "door"), (7.84, 1.37, 1.38, 1.25, 2)],
    )
    for x in (-9.48, 9.48):
        house.box(x - 0.045, x + 0.045, -1.69, -0.31, 4.58, 5.94, "wood", DOOR)
        if not lod:
            for j in range(10):
                house.box(
                    x - 0.076,
                    x + 0.076,
                    -1.61,
                    -0.39,
                    4.67 + 0.12 * j,
                    4.72 + 0.12 * j,
                    "wood",
                    TRIM,
                )
    # Paired sliding leaves under a continuous iron track.
    for x, y, angle in [
        (-9.47, -0.8, -90),
        (-4.4, 4.17, 180),
        (0.05, 4.17, 180),
        (4.5, 4.17, 180),
    ]:
        bay = Mesh()
        bay.box(-1.89, 1.89, -0.12, -0.015, 0.04, 3.71, "board_batten", "#74392c")
        bay.box(-2.07, 2.07, -0.22, -0.02, 3.78, 3.93, "metal", "#383d39")
        for u in (-1.86, 0, 1.86):
            bay.box(u - 0.055, u + 0.055, -0.16, -0.13, 0.07, 3.7, "wood", TRIM)
        if not lod:
            for u in (-1.78, 0.08):
                for z in (0.13, 2.57, 3.53):
                    bay.box(u, u + 1.7, -0.17, -0.125, z, z + 0.09, "wood", TRIM)
                bay.box(u + 0.1, u + 1.6, -0.15, -0.122, 2.77, 3.41, "glass", GLASS)
                for k in range(1, 4):
                    bay.box(
                        u + 0.1 + 0.375 * k,
                        u + 0.14 + 0.375 * k,
                        -0.18,
                        -0.151,
                        2.78,
                        3.4,
                        "wood",
                        TRIM,
                    )
                bay.tube(
                    (u, -0.16, 0.24),
                    (u + 1.69, -0.16, 2.55),
                    0.066,
                    n=6,
                    slot="wood",
                    color=TRIM,
                )
        house.add(bay, (x, y, 0), radians(angle))
    if not lod:
        for j in range(47):
            x = -9.2 + j * 0.4
            house.box(x, x + 0.042, -4.204, -4.174, 0.22, 2.55, "wood", "#a45940")
        for j in range(38):
            x = -9.4 + j * 0.505
            for y, z in [(-4.46, 5.41), (4.36, 4.28)]:
                house.tube(
                    (x, -1, 7.52),
                    (x, y, z + 0.01),
                    0.023,
                    n=5,
                    slot="metal",
                    color=ROOF,
                )

    m.add(house, yaw=radians(3.27))
