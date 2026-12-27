"""Amity condominiums. Surveyed hips and roof breaks, town-photo porches,
sashes and dormers. Rear deck joinery and service elevations inferred."""

from math import pi
from mesh import Mesh

NAME = "amity_condominiums"
IDS = ["toa-9695"]
TRIM = "#faf7ef"
WALL = "#e7e3ce"
ROOF = "#bbad90"
STONE = "#a69b8a"
DOOR = "#893f23"
IRON = "#504b49"


def hip(m, x0, x1, y0, y1, h, ridge, crest):
    """Opposite eaves and ends terminate on the same line segment."""
    a, b, c, d = (x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)
    u, v = [(*p, crest) for p in ridge]
    if u[1] == v[1]:
        a, b, c, d = d, a, b, c
    for face in ((a, b, u), (b, c, v, u), (c, d, v), (d, a, u, v)):
        m.poly(face, "roof_asphalt", ROOF)
    m.box(x0, x1, y0, y1, h - 0.19, h, "wood", TRIM, "u")


def wall(m, lod, x, y, angle, w, h, rows, bottom=-1.36):
    """Courses of clapboard pierced by recessed sash or glazed panel doors."""
    f = Mesh()

    def siding(a, b, z, t):
        if b > a and t > z:
            f.poly([(a, 0, z), (b, 0, z), (b, 0, t), (a, 0, t)], "clapboard", WALL)

    for z, t, lights in rows:
        siding(0, w, bottom, z)
        last = 0
        for u, span in lights:
            door = span < 0
            a, b = u - abs(span) / 2, u + abs(span) / 2
            assert last <= a < b <= w
            siding(last, a, z, t)
            last = b
            rect = [(a, z), (b, z), (b, t), (a, t)]
            for (r, s), (v, k) in zip(rect, rect[1:] + rect[:1]):
                f.poly([(r, 0, s), (v, 0, k), (v, 0.18, k), (r, 0.18, s)], "wood", TRIM)
            low = t - 0.61 if door else z
            f.poly([(a, 0.18, low), (b, 0.18, low), (b, 0.18, t), (a, 0.18, t)], "glass", "#39434a")
            if door:
                f.box(a, b, 0.09, 0.18, z, low, "wood", DOOR, "lrdb")
            if lod:
                continue
            for v in (a, b):
                f.box(v - 0.055, v + 0.055, -0.058, 0.13, z + 0.014, t - 0.014, "wood", TRIM)
            f.box(a - 0.093, b + 0.093, -0.123, 0.09, z - 0.099, z - 0.01, "wood", TRIM)
            f.box(a - 0.08, b + 0.08, -0.08, 0.05, t + 0.01, t + 0.13, "wood", TRIM)
            mid = (low + t) / 2
            f.box(a, b, 0.085, 0.146, mid - 0.033, mid + 0.033, "wood", DOOR if door else TRIM)
            for j in (1, 2):
                r = a + (b - a) * j / 3
                f.box(
                    r - 0.019,
                    r + 0.019,
                    0.15,
                    0.18,
                    mid if not door else low,
                    t,
                    "wood",
                    DOOR if door else TRIM,
                )
            if door:
                for r in (u - 0.225, u + 0.225):
                    f.box(r - 0.18, r + 0.18, 0.058, 0.09, z + 0.16, low - 0.12, "wood", "#79391e")
                f.box(b - 0.14, b - 0.09, -0.054, 0.045, z + 0.86, z + 1.11, "metal", "#c8a661")
                f.box(a - 0.09, b + 0.09, -0.23, 0.065, z - 0.14, z + 0.018, "stone", STONE)
                f.box(a - 0.37, a - 0.21, -0.14, 0, z + 1.45, z + 1.78, "metal", IRON)
                f.box(a - 0.35, a - 0.23, -0.16, -0.14, z + 1.5, z + 1.73, "glass", "#f2dfb1")
        siding(last, w, z, t)
        bottom = t
    siding(0, w, bottom, h)
    m.add(f, (x, y, 0), angle)


def porch(m, lod, x, end, a, b, top, deck, entries):
    """Eastern galleries. Break rails at each staircase."""
    box = m.box
    box(x, end, a, b, deck - 0.23, deck, "wood", STONE)
    box(x - 0.04, end + 0.2, a - 0.17, b + 0.17, top - 0.29, top - 0.06, "wood", TRIM)
    box(x - 0.05, end + 0.25, a - 0.21, b + 0.21, top - 0.06, top, "roof_membrane", ROOF)
    for y in (
        [a + 0.15, b - 0.15] if len(entries) == 1 else [a + 0.15, (entries[0] + entries[1]) / 2, b - 0.15]
    ):
        box(end - 0.28, end - 0.06, y - 0.11, y + 0.11, deck, top - 0.29, "wood", TRIM)
        if not lod:
            for z in (deck + 0.045, top - 0.53):
                box(end - 0.36, end + 0.02, y - 0.19, y + 0.19, z, z + 0.17, "wood", TRIM)
    last = a
    for u in entries + [b + 0.93]:
        stop = u - 0.93
        if stop > last:
            box(end - 0.21, end - 0.09, last, stop, deck + 0.86, deck + 0.95, "wood", TRIM)
            if not lod:
                for j in range(int((stop - last) / 0.14)):
                    y = last + 0.06 + j * 0.14
                    box(end - 0.17, end - 0.13, y, y + 0.044, deck + 0.014, deck + 0.86, "wood", TRIM)
        last = u + 0.93
    for u in entries:
        box(end, end + 1.235, u - 0.865, u + 0.865, -0.52, deck - 0.68, "stone", STONE, "l")
        for j in range(4):
            box(
                end,
                end + 0.31 * (j + 1),
                u - 0.87,
                u + 0.87,
                deck - 0.17 * (j + 1),
                deck - 0.17 * j,
                "wood",
                STONE,
                "l",
            )
        if not lod:
            for y in (u - 0.9, u + 0.9):
                for k in (0, 1):
                    v = end + 1.14 * k
                    box(
                        v - 0.065,
                        v + 0.065,
                        y - 0.065,
                        y + 0.065,
                        deck - 0.58 * k - 0.12,
                        deck + 0.97 - 0.58 * k,
                        "wood",
                        TRIM,
                    )
                m.tube((end, y, deck + 0.88), (end + 1.14, y, deck + 0.3), 0.055, n=6, color=TRIM)
    if not lod:
        for y in (a + 0.22, b - 0.22):
            box(x, end - 0.25, y - 0.055, y + 0.055, deck + 0.87, deck + 0.96, "wood", TRIM)
            for j in range(int((end - x - 0.25) / 0.14)):
                v = x + 0.04 + j * 0.14
                box(v, v + 0.042, y - 0.026, y + 0.026, deck + 0.017, deck + 0.87, "wood", TRIM)
        for j in range(int((b - a) / 0.16)):
            y = a + 0.16 * j
            box(end - 0.16, end - 0.1, y, y + 0.06, -0.6, deck - 0.23, "wood", TRIM)


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    east, west = pi / 2, -pi / 2
    # South house, three dormers facing the court and a screened sunroom.
    hip(house, -7.54, 3.54, -27.54, -11.88, 8.52, [(-2, -22.69), (-2, -16.47)], 13.37)
    paired = [(1.5, 1), (3, 1), (6.7, 1), (8.2, 1)]
    wall(house, lod, -7.1, -27.4, 0, 10.3, 8.37, [(2.18, 4.3, paired), (5.65, 7.64, paired)])
    wall(
        house,
        lod,
        3.2,
        -27.4,
        east,
        15.35,
        8.36,
        [
            (1.94, 4.39, [(1.5, 0.98), (3, 0.98), (7.35, -1.16), (10, 0.96), (11.5, 0.96)]),
            (5.7, 7.67, [(1.5, 1), (3, 1), (7.35, 0.92), (10, 1), (11.5, 1)]),
        ],
    )
    wall(
        house,
        lod,
        -7.1,
        -12.05,
        west,
        15.35,
        8.35,
        [
            (1.96, 4.01, [(2, 1), (5.5, 1), (10.5, 1), (13.25, 1)]),
            (5.6, 7.64, [(2, 1), (5.5, 1), (10.5, 1), (13.25, 1)]),
        ],
    )
    wall(house, lod, 3.2, -12.05, pi, 10.3, 8.34, [])
    porch(house, lod, 3.2, 5.92, -22.47, -17.61, 6.43, 1.94, [-20.05])
    for y in (-24.2, -20, -15.8):
        wall(house, lod, 2.51, y - 0.84, east, 1.68, 10.95, [(9.14, 10.7, [(0.84, 0.94)])], 8.96)
        box(-0.12, 2.51, y - 0.84, y + 0.84, 8.96, 10.95, "clapboard", WALL, "rl")
        box(-0.17, 2.71, y - 1, y + 1, 10.95, 11.16, "wood", TRIM)
        box(-0.19, 2.75, y - 1.04, y + 1.04, 11.16, 11.22, "roof_asphalt", ROOF)
    box(-6.6, 3.23, -29.87, -27.4, -1.27, 2.03, "clapboard", WALL)
    box(-6.75, 3.34, -30.04, -27.38, 4.94, 5.19, "wood", TRIM, "u")
    box(-6.76, 3.36, -30.05, -27.37, 5.19, 5.25, "roof_membrane", ROOF)
    for x, y, r, w, n in [
        (-6.6, -29.87, 0, 9.83, 7),
        (3.23, -29.79, east, 2.39, 2),
        (-6.6, -27.4, west, 2.39, 2),
    ]:
        wall(
            house,
            lod,
            x,
            y,
            r,
            w,
            4.94,
            [(2.25, 4.77, [((j + 0.5) * w / n, w / n - 0.19) for j in range(n)])],
            2.03,
        )
    for y, r in [(-26.98, 0), (-12.46, pi)]:
        dormer = Mesh()
        wall(dormer, lod, -1.36, 0, 0, 2.72, 11.45, [(9.35, 11.16, [(0.75, 1.01), (1.97, 1.01)])], 8.87)
        dormer.box(-1.36, 1.36, 0, 3, 8.87, 11.45, "clapboard", WALL, "fb")
        dormer.box(-1.54, 1.54, -0.14, 3, 11.45, 11.65, "wood", TRIM, "u")
        dormer.poly(
            [(-1.54, -0.14, 11.65), (1.54, -0.14, 11.65), (1.54, 3, 11.65), (-1.54, 3, 11.65)],
            "roof_asphalt",
            ROOF,
        )
        house.add(dormer, (-1.97, y, 0), r)
    # Projecting west cross-gable.
    box(-8.75, -7.08, -21.69, -18.48, -1.32, 8.24, "clapboard", WALL, "l")
    wall(house, lod, -8.75, -18.48, west, 3.21, 8.24, [(2.22, 4, [(1.6, 1.42)]), (5.7, 7.7, [(1.6, 1.42)])])
    house.extrude(
        [(-23.88, 8.24), (-16.23, 8.24), (-18.15, 11.13), (-19.36, 12.26), (-20.69, 12.26), (-21.8, 11.06)],
        -8.86,
        -2,
        "roof_asphalt",
        ROOF,
    )
    # Short upper landing behind the south hip and its shallow falling roof.
    wall(house, lod, 1.49, -12.05, east, 4, 8.31, [(5.59, 7.25, [(2, 1.11)])])
    wall(house, lod, -7.1, -8.05, west, 4, 7.83, [(5.52, 7.11, [(2, 1.05)])])
    box(-7.1, 1.49, -8.08, -8.05, -1.27, 7.86, "clapboard", WALL, "flr")
    house.poly(
        [(-7.35, -12.14, 7.86), (1.71, -12.14, 8.4), (1.71, -7.45, 8.4), (-7.35, -7.45, 7.86)],
        "roof_membrane",
        ROOF,
    )
    box(1.48, 3.34, -12.05, -8.05, -1.3, 4.04, "clapboard", WALL, "rl")
    wall(house, lod, 3.34, -12.05, east, 4, 4.22, [(1.5, 3.72, [(1.14, -1.02), (2.77, 1)])])
    box(1.48, 5.19, -12.09, -8.04, 4.05, 4.29, "roof_membrane", ROOF)
    # Low link and far wing have a longer, shallower western catslide.
    for a, b, e in [(-8.46, 8.79, 5.18), (17.46, 25.57, 6.69)]:
        end = b + 0.34 if a < 0 else 22.06
        for l, r, h, k in [
            (-7.48, -3.1, 4.28, 5.75),
            (-3.1, 1.06, 5.75, 8.98),
            (1.06, e + 0.23, 8.98, 8.98 - 0.84 * (e - 0.83)),
        ]:
            house.poly([(l, a, h), (r, a, k), (r, end, k), (l, end, h)], "roof_asphalt", ROOF)
            if a > 0:
                # Clip the last slope against the hip falling north.
                def edge(x, z):
                    return (x, min(25.83, end + (8.98 - z) / 0.78), z)

                p = (l, end, h)
                q = (r, end, k)
                if min(h, k) < 6.04 < max(h, k):
                    mid = (l + (r - l) * (6.04 - h) / (k - h), 25.83, 6.04)
                    corners = [p, q, edge(r, k), mid, edge(l, h)]
                    house.poly(list(dict.fromkeys(corners)), "roof_asphalt", ROOF)
                else:
                    house.poly([p, q, edge(r, k), edge(l, h)], "roof_asphalt", ROOF)
                if max(h, k) < 6.04:
                    house.poly(
                        [(l, 25.83, 4), (l, 25.83, h), (r, 25.83, k), (r, 25.83, 4)], "clapboard", WALL
                    )
            else:
                house.poly([(l, a, 4.02), (r, a, 4.02), (r, a, k), (l, a, h)], "clapboard", WALL)
        if a > 0:
            house.poly(
                [(-2.727, 25.83, 6.04), (1.06, 22.06, 8.98), (4.56, 25.83, 6.04)], "roof_asphalt", ROOF
            )
            house.poly(
                [
                    (-3.1, 25.83, 4),
                    (-3.1, 25.83, 5.75),
                    (-2.727, 25.83, 6.04),
                    (4.56, 25.83, 6.04),
                    (6.92, 25.83, 4.06),
                    (6.92, 25.83, 4),
                ],
                "clapboard",
                WALL,
            )
        openings = (
            [(1.31, -1.04), (3, 1.03), (6.36, 0.97)]
            if a > 0
            else [
                (1.22, -1.01),
                (2.67, 1),
                (6.01, 1.17),
                (7.51, 1.17),
                (10.63, -1),
                (12.25, 0.98),
                (15.41, 1),
            ]
        )
        wall(
            house,
            lod,
            e,
            a,
            east,
            b - a,
            8.98 - 0.84 * (e - 0.83),
            [(1.5, 3.72, openings)]
            + (
                [(4.59, 5.15, [(1.28, 0.93), (3.31, 0.93), (10.67, 0.93), (13.25, 0.93), (15.81, 0.93)])]
                if a < 0
                else []
            ),
        )
        rear = [(j * 2.67 + 1.15, -1 if j == 1 or j == 5 else 1.15) for j in range(int((b - a) / 2.67))]
        wall(house, lod, -7.1, b, west, b - a, 4.47, [(1.15, 3.35, rear)])
        box(-7.47, -7.07, a + 0.02, b, 4.12, 4.28, "wood", TRIM)
    wall(house, lod, 6.69, 25.57, pi, 13.79, 4.04, [(1.65, 3.42, [(1.8, 1), (4.6, 1), (8, 1), (10.8, 1)])])
    porch(house, lod, 5.18, 7, -12.49, -3.02, 4.25, 1.5, [-10.91, -7.24])
    porch(house, lod, 5.18, 9.46, 0.94, 8.83, 4.28, 1.5, [2.17])
    porch(house, lod, 6.69, 9.32, 17.49, 25.48, 4.36, 1.5, [18.6])
    # Two shed dormers rise through the long west pitch.
    for y in (-4.48, 3.44):
        box(-3.23, -1.14, y - 1.54, y + 1.54, 5.74, 7.04, "clapboard", WALL, "l")
        wall(house, lod, -3.23, y + 1.54, west, 3.08, 7.04, [(6.08, 6.86, [(0.8, 0.89), (2.28, 0.89)])], 5.74)
        house.poly(
            [(-3.4, y - 1.7, 7.04), (-0.85, y - 1.7, 7.59), (-0.85, y + 1.7, 7.59), (-3.4, y + 1.7, 7.04)],
            "roof_asphalt",
            ROOF,
        )
    # Two-storey transverse pavilion and paired vents.
    hip(house, -7.49, 8.51, 7.64, 18.61, 7.31, [(-2.3, 13.1), (3.2, 13.1)], 11.6)
    for x, y, angle in [(-7.1, 17.45, west), (8.17, 8.8, east)]:
        lights = [(1.52, 0.84), (2.62, 0.84), (5.95, 0.84), (7.05, 0.84)]
        wall(house, lod, x, y, angle, 8.65, 7.21, [(1.82, 3.63, lights), (4.55, 6.44, lights)])
    for x, y, angle in [(-7.1, 8.8, 0), (8.17, 17.45, pi)]:
        wall(house, lod, x, y, angle, 15.27, 7.2, [])
    for y in (11, 15.2):
        box(4.6, 7.61, y - 0.93, y + 0.93, 7.45, 8.61, "wood", TRIM)
        hip(house, 4.48, 7.81, y - 1.06, y + 1.06, 8.77, [(5.33, y), (6.79, y)], 9.43)
        box(7.61, 7.65, y - 0.69, y + 0.69, 7.62, 8.48, "metal", IRON)
    for a, b in [(-9.2, -1.99), (0.29, 8.3), (17.74, 25.31)]:
        box(-9.86, -7.09, a, b, 0.95, 1.15, "wood", STONE)
        box(-9.8, -9.69, a, b, 2.03, 2.12, "wood", TRIM)
        if not lod:
            for j in range(36):
                y = a + j * (b - a) / 36
                box(-9.77, -9.73, y, y + 0.056, 1.15, 2.03, "wood", TRIM)
            # Return the deck railing to the wall, leaving a stair at the north end.
            box(-9.74, -7.09, a + 0.01, a + 0.095, 2.02, 2.11, "wood", TRIM)
            box(-8.43, -7.09, b - 0.085, b, 2.02, 2.11, "wood", TRIM)
            for j in range(11 if b > 20 else 8):
                box(
                    -9.71,
                    -8.45,
                    b + 0.275 * j,
                    b + 0.275 * (j + 1),
                    0.97 - 0.18 * j,
                    1.15 - 0.18 * j,
                    "wood",
                    STONE,
                )
            for x in (-9.74, -8.42):
                last = 10 if b > 20 else 7
                for j in (0, 4, last):
                    y = b + 0.14 + j * 0.275
                    box(
                        x - 0.04, x + 0.04, y - 0.04, y + 0.04, 1.12 - 0.18 * j, 2.07 - 0.18 * j, "wood", TRIM
                    )
                house.tube(
                    (x, b + 0.14, 2.07),
                    (x, b + 0.14 + 0.275 * last, 2.07 - 0.18 * last),
                    0.046,
                    n=6,
                    color=TRIM,
                )
            for y in (a + 0.12, b - 0.12):
                box(-9.81, -9.65, y - 0.08, y + 0.08, -1.42, 0.95, "wood", IRON)
    if not lod:
        # The photographed skirt is open lattice, with a continuous lower rail.
        for end, a, b, z in [
            (5.92, -22.47, -17.61, 1.94),
            (7, -12.49, -3.02, 1.5),
            (9.46, 0.94, 8.83, 1.5),
            (9.32, 17.49, 25.48, 1.5),
        ]:
            for j in range(8):
                t = z - 0.32 - j * 0.156
                box(end - 0.1, end - 0.063, a, b, t, t + 0.054, "wood", TRIM)
        for y in (11, 15.2):
            for j in range(7):
                box(7.65, 7.72, y - 0.66, y + 0.66, 7.67 + j * 0.11, 7.705 + j * 0.11, "metal", STONE)
        for y in (19.66, 22.07):
            for side in (-0.59, 0.59):
                house.tube((3.5, y + side, 7.02), (4.72, y + side, 5.99), 0.055, n=6, color=IRON)
            for x, z in ((3.5, 7.02), (4.72, 5.99)):
                house.tube((x, y - 0.59, z), (x, y + 0.59, z), 0.055, n=6, color=IRON)
            house.poly(
                [
                    (3.5, y - 0.59, 7.02),
                    (4.72, y - 0.59, 5.99),
                    (4.72, y + 0.59, 5.99),
                    (3.5, y + 0.59, 7.02),
                ],
                "glass",
                "#334053",
            )
        for y in (-27.27, -12.21, 8.96, 17.27):
            x = 3.2 if y < 0 else 8.17
            h = 8.28 if y < 0 else 7.11
            box(x - 0.01, x + 0.109, y - 0.099, y + 0.099, 0.5, h, "wood", TRIM)
        box(3.19, 3.44, -27.56, -11.99, 8.01, 8.24, "wood", TRIM)
        box(5.16, 5.44, -8.41, 8.74, 5.24, 5.39, "wood", TRIM)
        for y in (-12.7, 9.22, 16.9):
            house.tube((-7.19, y, -0.86), (-7.19, y, 6.99), 0.069, n=8, slot="metal", color=TRIM)
            box(-7.24, -7.1, y + 0.25, y + 0.7, 0.37, 1.16, "metal", STONE)
            house.tube((-7.24, y + 0.47, 0.91), (-7.38, y + 0.47, 0.91), 0.144, n=10, color=IRON)
            for j in range(5):
                box(-7.22, -7.09, y + 0.22, y + 0.78, 4 + j * 0.1, 4.06 + j * 0.1, "metal", IRON)
    m.add(house, yaw=0.1555)
