"""Converse Hall. Surveyed roof and west stair, photographed Ionic front.
The lantern construction, secondary fenestration and utilities are inferred.
"""

NAME = "converse_hall"
IDS = ["toa-9058"]
WALL = ("brick", "#793e39")
TRIM = ("stone", "#e3dac4")
FRAME = ("wood", "#d4d0bb")
ROOF = ("roof_membrane", "#85837b")
import math
from mesh import Mesh
from letters import sign


def wall(a, b, base, top, bays, lod, finish=WALL):
    """Lay masonry between bays. Each bay holds a stack of recessed openings."""
    w = Mesh()
    length = math.dist(a, b)

    def panel(x, r, z, h, material=finish, y=0):
        if r > x and h > z:
            w.poly([(x, y, z), (r, y, z), (r, y, h), (x, y, h)], *material)

    edge = 0
    for center, width, rows in bays:
        l, r = center - width / 2, center + width / 2
        assert edge <= l < r <= length
        panel(edge, l, base, top)
        edge = r
        foot = base
        for z, h, lights in rows:
            assert foot <= z < h <= top
            panel(l, r, foot, z)
            foot = h
            door = lights < 0
            depth = 0.18 if not door else 0.32
            frame = ("metal", "#24292b") if door else FRAME
            # At distance combine the frame and reveal into a splayed lining.
            inset = 0.078 if lod else 0
            front = [(l, z), (r, z), (r, h), (l, h)]
            back = [
                (x + (inset if x == l else -inset), u + (inset if u == z else -inset))
                for x, u in front
            ]
            for j, (x, u) in enumerate(front):
                y, v = front[j - 1]
                w.poly(
                    [
                        (y, 0, v),
                        (x, 0, u),
                        (back[j][0], depth, back[j][1]),
                        (back[j - 1][0], depth, back[j - 1][1]),
                    ],
                    *(frame if lod else TRIM)
                )
            panel(
                l + inset,
                r - inset,
                z + inset,
                h - inset,
                ("glass", "#344854" if door else "#405461"),
                depth,
            )
            if lod:
                if door or width > 3:
                    for k in range(1, abs(lights)):
                        x = l + width * k / abs(lights)
                        panel(
                            x - 0.045,
                            x + 0.045,
                            z + inset,
                            h - inset,
                            frame,
                            depth - 0.04,
                        )
                continue
            for x in [l + 0.036, r - 0.036] + [
                l + width * i / abs(lights) for i in range(1, abs(lights))
            ]:
                w.box(
                    x - 0.036,
                    x + 0.036,
                    depth - 0.09,
                    depth - 0.01,
                    z,
                    h,
                    *frame,
                    "bud"
                )
            for u in [z + 0.05, h - 0.05, z + 2.07 if door else (z + h) / 2]:
                w.box(
                    l,
                    r,
                    depth - 0.118,
                    depth - 0.045,
                    u - 0.045,
                    u + 0.045,
                    *frame,
                    "blr"
                )
            if lights == 3:
                for u in (z + 0.25 * (h - z), z + 0.75 * (h - z)):
                    w.box(l, r, 0.064, 0.09, u - 0.014, u + 0.014, *frame, "blr")
            if door:
                w.box(
                    l - 0.05,
                    r + 0.05,
                    -0.24,
                    depth,
                    z - 0.075,
                    z + 0.024,
                    "stone",
                    "#aaa798",
                )
                for x in [center - 0.12, center + 0.12]:
                    w.box(
                        x - 0.023,
                        x + 0.023,
                        0.115,
                        0.24,
                        z + 0.83,
                        z + 1.27,
                        "metal",
                        "#b7b6ad",
                    )
            else:
                w.box(l - 0.1, r + 0.1, -0.115, 0.012, z - 0.105, z, *TRIM, "b")
        panel(l, r, foot, top)
    panel(edge, length, base, top)
    return w


def place(model, w, a, b):
    model.add(w, (*a, 0), math.atan2(b[1] - a[1], b[0] - a[0]))


def build(b, lod, m, pieces):
    body = Mesh()
    main = [
        (-17.7, -22.2),
        (3, -22.2),
        (3, -11.3),
        (10.4, -11.3),
        (10.4, 11.35),
        (3, 11.35),
        (3, 22.2),
        (-17.7, 22.2),
    ]
    stack = [(2.04, 5.15, 3), (6.48, 9.43, 3), (10.83, 12.58, 3)]
    for i, (a, end) in enumerate(zip(main, main[1:] + main[:1])):
        L = math.dist(a, end)
        if i == 7:
            bays = [
                (
                    22.2 + x,
                    1.83,
                    [((2.2, 5.27, -2) if x == 0 else stack[0]), *stack[1:]],
                )
                for x in (-17.2, -8.4, -4.2, 0, 4.2, 8.4, 17.2)
            ]
        elif i in (0, 6):
            bays = [(L * (j + 0.5) / 5, 1.82, stack) for j in range(5)]
        else:
            count = round(L / 3.45)
            bays = [
                (L * (j + 0.5) / count, 1.58, [(8.1, 9.86, 2), (10.83, 12.58, 2)])
                for j in range(count)
            ]
        w = wall(a, end, -1.25, 14.18, bays, lod)
        if i in (0, 6, 7):
            for z, h, d in [
                (1.47, 1.78, 0.13),
                (10.35, 10.56, 0.1),
                (12.93, 13.66, 0.3),
                (13.66, 13.88, 0.48),
            ]:
                w.box(0, L, -d, 0.01, z, h, *TRIM, "b")
            if not lod:
                for c, width, _ in bays:
                    for z in (5.16, 9.44):
                        w.box(c - 1.11, c + 1.11, -0.17, 0.01, z, z + 0.28, *TRIM, "b")
                    for x in (c - 1, c + 1):
                        w.box(x - 0.09, x + 0.09, -0.105, 0.015, 6.38, 9.43, *TRIM, "b")
                for (x, _, _), (y, _, _) in zip(bays, bays[1:]):
                    c = (x + y) / 2
                    w.poly(
                        [
                            (c - 0.28, -0.035, 11.6),
                            (c, -0.035, 11.1),
                            (c + 0.28, -0.035, 11.6),
                            (c, -0.035, 12.1),
                        ],
                        *TRIM
                    )
                if i == 7:
                    for c in (5, 39.4):
                        w.box(c - 1.31, c + 1.31, -0.32, 0, 5.44, 5.65, *TRIM, "b")
                        w.box(c - 1.3, c + 1.3, -0.26, 0, 6.04, 6.17, *TRIM, "b")
                        for j in range(12):
                            x = c - 1.16 + j * 0.21
                            w.box(
                                x - 0.04,
                                x + 0.04,
                                -0.19,
                                -0.09,
                                5.65,
                                6.04,
                                *TRIM,
                                "ud"
                            )
        # Parapet and cap on the high deck
        # Laser crests sit inboard of the cornice. No cross-wall over the porch.
        spans = [(0, 10.1), (34.3, L)] if i == 7 else [(0, L)]
        for start, stop in spans:
            w.box(start, stop, 0.39, 0.86, 14.18, 15.46, *WALL, "d")
            if not lod:
                w.box(
                    start, stop, 0.32, 0.93, 15.46, 15.56 + 0.01 * (i % 2), *TRIM, "d"
                )
        place(body, w, a, end)
    body.poly([(*p, 14.18) for p in main], *ROOF)

    # Lower reading-room wing wraps around the raised cross arm.
    wing = [
        (3, -21.3),
        (19.6, -21.3),
        (19.6, -11.3),
        (20.35, -11.3),
        (20.35, 11.35),
        (19.93, 11.35),
        (19.93, 21.08),
        (3, 21.08),
        (3, 11.35),
        (10.4, 11.35),
        (10.4, -11.3),
        (3, -11.3),
    ]
    body.poly([(*p, 7.04) for p in wing], *ROOF)
    for i, (a, end) in enumerate(zip(wing, wing[1:])):
        if i >= 7:
            break
        L = math.dist(a, end)
        count = round(L / 3.5)
        bays = []
        for j in range(count):
            c = L * (j + 0.5) / count
            rows = [(0.18, 2.48, 2), (3.38, 5.96, 2)]
            if i == 0 and j == 2:
                rows = [(1.27, 3.98, -2)]
            if i == 3 and j == 3:
                rows = [(-0.72, 1.96, -2), rows[1]]
            bays.append((c, 1.79, rows))
        w = wall(a, end, -1.3, 7.04, bays, lod)
        w.box(0, L, -0.09, 0.23, 7.04, 7.37 + 0.01 * (i % 2), *TRIM, "d")
        if not lod and L > 2:
            w.box(0, L, -0.18, 0.01, 6.43, 6.74, *TRIM, "b")
            w.box(0.25, 0.37, -0.14, 0.01, -0.9, 6.43, "metal", "#53514b")
            if i == 3:
                for x in (2.92, 3.45, 3.98):
                    w.box(x, x + 0.37, -0.21, 0.01, 0.14, 0.72, "metal", "#85877e")
                    w.box(
                        x + 0.15,
                        x + 0.21,
                        -0.11,
                        -0.05,
                        -0.95,
                        0.14,
                        "metal",
                        "#555954",
                    )
                for j in range(7):
                    w.box(
                        18.72,
                        19.87,
                        -0.1,
                        0,
                        2.61 + 0.08 * j,
                        2.65 + 0.08 * j,
                        "metal",
                        "#494945",
                    )
            if i == 0:
                for j in range(3):
                    w.box(
                        6.31,
                        10.29,
                        -1.16 + j * 0.39,
                        -0.77 + j * 0.39,
                        -0.9,
                        0.95 + j * 0.16,
                        *TRIM,
                        "d"
                    )
        place(body, w, a, end)

    # West portico, in local coordinates looking into the building.
    p = Mesh()
    p.box(-12.1, 12.1, -3.43, 0, -1.25, 2.2, *TRIM)
    for j in range(8):
        p.box(
            -6.13,
            6.13,
            -5.99 + 0.32 * j,
            -5.67 + 0.32 * j,
            -1.19,
            1.01 + 0.17 * j,
            *TRIM,
            "d"
        )
    for u in (-10.5, -6.3, -2.1, 2.1, 6.3, 10.5):
        p.box(u - 0.84, u + 0.84, -3.15, -1.47, 2.2, 2.49, *TRIM, "d")
        p.tube(
            (u, -2.31, 2.49),
            (u, -2.31, 12.53),
            0.69,
            0.565,
            n=8 if lod else 24,
            slot="stone",
            color=TRIM[1],
            caps=False,
        )
        if not lod:
            for z, r in [(2.49, 0.78), (2.66, 0.73), (12.23, 0.68), (12.4, 0.78)]:
                p.tube(
                    (u, -2.31, z),
                    (u, -2.31, z + 0.16),
                    r,
                    n=20,
                    slot="stone",
                    color=TRIM[1],
                )
            for s in (-1, 1):
                x = u + s * 0.63
                for y, r in [(-3.12, 0.275), (-3.17, 0.175), (-3.21, 0.097)]:
                    p.tube(
                        (x, y, 12.49),
                        (x, y + 0.09, 12.49),
                        r,
                        n=12,
                        slot="stone",
                        color=TRIM[1],
                    )
            for j in range(16):
                angle = j * math.pi / 8

                def point(z, r):
                    return (u + r * math.cos(angle), -2.31 + r * math.sin(angle), z)

                p.tube(
                    point(2.8, 0.684),
                    point(12.23, 0.56),
                    0.037,
                    n=5,
                    slot="stone",
                    color="#c8bea9",
                    caps=False,
                )
    p.box(-12.1, 12.1, -3.46, 0, 12.52, 13.59, *TRIM)
    p.box(-12.29, 12.29, -3.72, 0.02, 13.59, 13.93, *TRIM)
    p.box(-12.1, 12.1, -3.45, 0, 13.93, 14.18, *ROOF)
    p.box(-12.1, 12.1, -3.02, -2.56, 14.18, 15.45, *WALL, "d")
    for x in (-12.1, 11.84):
        p.box(x, x + 0.26, -2.55, 0.39, 14.18, 15.43, *WALL, "d")
    sign(
        p,
        "CONVERSE MEMORIAL LIBRARY",
        0,
        -3.46,
        12.83,
        0.405,
        color="#897e69",
        depth=0.027,
        lod=lod,
    )
    if not lod:
        p.box(-12.18, 12.18, -3.08, -2.5, 15.45, 15.56, *TRIM)
        for j in range(84):
            x = -11.7 + j * 0.28
            p.box(x, x + 0.13, -3.61, -3.44, 13.44, 13.585, *TRIM, "bu")
        for x in (-5.93, -1.8, 1.8, 5.93):
            for y, z in [(-5.81, 1.01), (-3.56, 2.2)]:
                p.box(
                    x - 0.035,
                    x + 0.035,
                    y - 0.035,
                    y + 0.035,
                    z,
                    z + 0.93,
                    "metal",
                    "#35332f",
                )
            p.tube(
                (x, -5.81, 1.94),
                (x, -3.56, 3.13),
                0.046,
                n=8,
                slot="metal",
                color="#35332f",
            )
        for x in (-1.27, 1.27):
            p.box(x - 0.23, x + 0.23, -0.37, 0.02, 2.2, 5.51, *TRIM)
        p.box(-1.73, 1.73, -0.5, 0.02, 5.51, 5.84, *TRIM)
        p.poly([(-1.71, -0.2, 9.95), (1.71, -0.2, 9.95), (0, -0.2, 10.61)], *TRIM)
    body.add(p, (-17.7, 0, 0), -math.pi / 2)
    # Long north-south ridge above a raised curb and two shorter roof boxes.
    body.box(-11.55, -3.55, -6.8, 7.6, 14.15, 15.35, "metal_panel", "#696961", "du")
    for x in (-11.55, -3.55):
        pts = [
            (x, -6.8, 15.35),
            (x, 7.6, 15.35),
            (-7.2, 3.4, 17.23),
            (-7.2, -3.1, 17.23),
        ]
        body.poly(pts if x > -7.55 else pts[::-1], "roof_seam", "#83837b")
    for y in (-6.8, 7.6):
        pts = [
            (-11.55, y, 15.35),
            (-3.55, y, 15.35),
            (-7.2, 3.4 if y > 0 else -3.1, 17.23),
        ]
        body.poly(pts if y < 0 else pts[::-1], "roof_seam", "#83837b")
    for x, y, w, d, h in [
        (-3.48, -8.36, 5.9, 5.05, 16.48),
        (-16.2, 3.3, 3.97, 4.1, 15.48),
    ]:
        body.box(x, x + w, y, y + d, 14.13, h, "metal_panel", "#797a72", "d")
        if not lod:
            for j in range(5):
                body.box(
                    x + 0.25,
                    x + w - 0.25,
                    y - 0.07,
                    y + 0.02,
                    h - 0.81 + j * 0.13,
                    h - 0.75 + j * 0.13,
                    "metal",
                    "#444844",
                )
    m.add(body, yaw=-0.01)
