"""Bangs Community Center. Entrances from local press and renovation plans.
Decks and monitor from lidar. Service openings and mechanical details inferred.
"""

NAME = "bangs_community_center"
IDS = ["toa-9729"]
WALL = ("block", "#997970")
TRIM = ("block", "#95766e")
FRAME = ("metal", "#282b2d")
BRICK = ("brick", "#965c48")
ROOF = ("roof_membrane", "#93928b")
COPING = ("metal", "#4f4b48")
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
        assert edge <= l < r <= length, (edge, l, r, length)
        panel(edge, l, base, top)
        edge = r
        foot = base
        for z, h, lights in rows:
            assert foot <= z < h <= top
            panel(l, r, foot, z)
            foot = h
            door = lights < 0
            depth = 0.19 if not door else (0.32 if width < 3 else 1.55)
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
            if door:
                w.box(
                    l - 0.05,
                    r + 0.05,
                    -0.24,
                    depth,
                    z - 0.075,
                    z + 0.026,
                    "stone",
                    "#aaa798",
                )
                for x in ([] if width > 10 else [center - 0.12, center + 0.12]):
                    w.box(
                        x - 0.023,
                        x + 0.023,
                        depth - 0.205,
                        depth - 0.08,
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


def lobby(w, lod):
    # A glazed return projects from the recessed west ribbon.
    sign(w, "BANGS COMMUNITY CENTER", 10.25, 0, 4.17, 0.33, depth=0.06, lod=lod)
    for x in (9.23, 11.27):
        w.poly(
            [(x, 0.29, 1.27), (x, 1.53, 1.27), (x, 1.53, 3.65), (x, 0.29, 3.65)][
                :: 1 if x > 10 else -1
            ],
            "glass",
            "#36464b",
        )
        w.box(x - 0.045, x + 0.045, 0.25, 1.55, 3.55, 3.65, *FRAME)
    for x in (9.23, 10.25, 11.27):
        w.box(x - 0.044, x + 0.044, 0.22, 0.315, 1.25, 3.65, *FRAME, "du")
    for x in (9.23, 10.25):
        w.poly(
            [
                (x, 0.28, 1.25),
                (x + 1.02, 0.28, 1.25),
                (x + 1.02, 0.28, 3.63),
                (x, 0.28, 3.63),
            ],
            "glass",
            "#263a45",
        )
    for z in (1.28, 2.18, 3.59):
        w.box(9.21, 11.29, 0.18, 0.245, z, z + 0.055, *FRAME, "b")
    w.box(1, 13.5, -2.14, 1.51, 0.73, 1.266, "concrete", "#b9ad99", "d")
    if lod:
        return
    for x in (10.13, 10.37):
        w.box(x - 0.026, x + 0.026, 0.08, 0.21, 2.13, 2.52, "metal", "#aaa8a1")
    for x in (3, 6.25, 11.54):
        for j in range(5):
            w.box(
                x,
                x + 1.61,
                0.73,
                0.81,
                1.72 + j * 0.09,
                1.79 + j * 0.09,
                "wood",
                "#996844",
            )
        w.box(x, x + 1.61, 0.34, 0.8, 1.66, 1.72, "wood", "#b77d50")
        for u in (x + 0.12, x + 1.48):
            w.box(u, u + 0.07, 0.36, 0.76, 1.25, 1.66, *FRAME)
    for j in range(3):
        w.box(
            8.15,
            12.25,
            -3.16 + 0.34 * j,
            -2.82 + 0.34 * j,
            0.66,
            0.95 + j * 0.15,
            "concrete",
            "#b9ad99",
            "d",
        )
    for x in (8.2, 12.2):
        for y, z in [(-2.99, 0.95), (-2.24, 1.25)]:
            w.box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, z, z + 0.86, *FRAME)
        w.tube(
            (x, -2.99, 1.81), (x, -2.24, 2.11), 0.037, n=8, slot="metal", color=FRAME[1]
        )


def build(b, lod, m, pieces):
    body = Mesh()
    # Local north follows the long wall, about 1.46 degrees west of true north.
    low = [
        (-3.15, 13.97),
        (-7.02, 13.97),
        (-7.02, 15.7),
        (-7.84, 15.7),
        (-13.61, 21.42),
        (-13.61, 6.13),
        (-17.14, 2.44),
        (-21.18, 2.44),
        (-21.18, -17.55),
        (-13.9, -17.55),
        (-13.9, -25.84),
        (0.14, -25.84),
        (1.37, -24.7),
        (4.67, -24.7),
        (7.63, -22.39),
        (7.63, -13.58),
        (-3.15, -13.58),
    ]
    east = [(7.63, -8.75), (19.21, -8.75), (19.21, 26.56), (7.63, 26.56), (7.63, 22.66)]
    core = [(-3.15, -13.58), (7.63, -13.58), (7.63, 22.66), (-3.15, 22.66)]
    for plan, h in [(low, 5.55), (east, 2.23), (core, 11.11)]:
        body.poly([(*p, h) for p in plan], *ROOF)
        for i, (a, end) in enumerate(zip(plan, plan[1:] + plan[:1])):
            if (plan is east and i >= 4) or (plan is low and i >= 15):
                continue
            L = math.dist(a, end)
            base = -1.24
            finish = WALL
            bays = []
            if plan is low:
                if i == 4:
                    bays = [(7.15, 12.22, [(1.25, 3.65, -12)])]
                if i == 7:
                    bays = [
                        (x, 0.44, [(2.1, 3.78, 1)])
                        for x in (2.2, 3.74, 5.28, 14.7, 16.24, 17.78)
                    ]
                if i == 8:
                    bays = [(3.1, 1.94, [(2.14, 4.55, -2)])]
                if i == 9:
                    bays = [(x, 0.55, [(2.56, 4.13, 1)]) for x in (2.2, 4.1, 6)]
                if i == 10:
                    bays = [
                        (x, 0.44, [(2.92, 4.28, 1)]) for x in (2.35, 3.47, 4.59)
                    ] + [(8.97, 5.72, [(2.14, 4.47, -6)])]
                if i == 12:
                    bays = [(1.65, 1.85, [(2.2, 4.65, -2)])]
                if i == 14:
                    bays = [(x, 2.28, [(2.47, 4.64, 3)]) for x in (2, 5, 7.65)]
            elif plan is core:
                finish = BRICK
                if i == 0:
                    base = 5.55
                if i == 1:
                    base = 2.23
                    bays = [
                        (x, width, [(3.1, 5.12, n), (6.66, 9.49, n)])
                        for x, width, n in [
                            (6.76, 3.47, 4),
                            (10.51, 3.43, 3),
                            (13.34, 0.63, 1),
                            (17.5, 4.9, 4),
                            (23.6, 4.93, 4),
                            (27.61, 0.68, 1),
                            (31.1, 4.43, 4),
                        ]
                    ]
                if i == 2:
                    bays = [
                        (2, 1.78, [(0.75, 3.11, -2), (6.41, 9.61, 2)]),
                        (7.25, 2.41, [(2.14, 4.22, 3), (6.41, 9.61, 3)]),
                    ]
                if i == 3:
                    base = 5.55
                    bays = [(x, 1.92, [(7.14, 9.78, 2)]) for x in (1.69, 5.02, 34.25)]
            else:
                if i == 1:
                    bays = [
                        (2.87, 2.1, [(-0.28, 2.07, -2)]),
                        (13.26, 1.7, [(-0.33, 2.04, -2)]),
                    ] + [
                        (x, 4.64, [(0.09, 1.84, 5)]) for x in (18.2, 23.4, 28.19, 32.91)
                    ]
                if i == 2:
                    bays = [(x, 3.42, [(0.07, 1.8, 4)]) for x in (3.2, 8.5)]
            w = wall(a, end, base, h, bays, lod, finish)
            # Square block courses and a soldier course above each recessed entry.
            if plan is low and i in (4, 10) and not lod:
                spring = 3.65 if i == 4 else 4.47
                # Continue bed joints around the openings, stopping at the jambs.
                z = spring
                row = 0
                while z > base + 0.22:
                    spans = [(0, L)]
                    for c, width, rows in bays:
                        if any(lo < z + 0.01 and hi > z - 0.22 for lo, hi, _ in rows):
                            start, _ = spans.pop()
                            spans.extend([(start, c - width / 2), (c + width / 2, L)])
                    for start, stop in spans:
                        w.poly(
                            [
                                (start, -0.014, z),
                                (stop, -0.014, z),
                                (stop, -0.014, z + 0.012),
                                (start, -0.014, z + 0.012),
                            ],
                            "block",
                            "#c8b5a5",
                        )
                        for k in range(int(L / 0.43)):
                            x = 0.43 * k + 0.215 * (row % 2)
                            if start < x and x + 0.012 < stop:
                                w.poly(
                                    [
                                        (x, -0.013, z - 0.201),
                                        (x + 0.012, -0.013, z - 0.201),
                                        (x + 0.012, -0.013, z),
                                        (x, -0.013, z),
                                    ],
                                    "block",
                                    "#bfaa9a",
                                )
                    row += 1
                    z -= 0.213
                for j in range(int(L / 0.215)):
                    x = j * 0.215
                    w.poly(
                        [
                            (x, -0.012, spring),
                            (x + 0.012, -0.012, spring),
                            (x + 0.012, -0.012, spring + 0.39),
                            (x, -0.012, spring + 0.39),
                        ],
                        "block",
                        "#cbb5a6",
                    )
                for j in range(8):
                    z = spring + 0.39 + j * 0.213
                    if z >= h + 0.22:
                        break
                    w.poly(
                        [
                            (0, -0.014, z),
                            (L, -0.014, z),
                            (L, -0.014, z + 0.012),
                            (0, -0.014, z + 0.012),
                        ],
                        "block",
                        "#c8b5a5",
                    )
                    for k in range(int(L / 0.43)):
                        x = 0.43 * k + 0.215 * (j % 2)
                        w.poly(
                            [
                                (x, -0.013, z + 0.012),
                                (x + 0.012, -0.013, z + 0.012),
                                (x + 0.012, -0.013, min(z + 0.213, h + 0.22)),
                                (x, -0.013, min(z + 0.213, h + 0.22)),
                            ],
                            "block",
                            "#bfaa9a",
                        )
            if plan is low and i == 4:
                lobby(w, lod)
                if not lod:
                    for x in (2, 5.2, 8.3, 11.6):
                        w.box(x, x + 0.81, 0.41, 0.72, 3.57, 3.643, "paint", "#dfdac4")
                    w.box(13.8, 14.3, -0.27, 0, 2.15, 2.58, *FRAME)
                    w.box(13.86, 14.24, -0.31, -0.26, 2.42, 2.5, "metal", "#9d9a91")
            if plan is low and i == 10:
                if not lod:
                    w.box(5.18, 5.78, -0.06, 0.01, 3.64, 4.01, *FRAME)
                    w.box(5.25, 5.71, -0.075, -0.06, 3.78, 3.83, "metal", "#b1aca3")
                    for x in (6.66, 10.2):
                        w.box(x, x + 1.09, 0.35, 0.86, 4.39, 4.46, "paint", "#e2ded0")
                for j, word in enumerate(("BANGS", "COMMUNITY", "CENTER")):
                    sign(
                        w,
                        word,
                        1.92 + len(word) * 0.107,
                        0,
                        5.21 - j * 0.335,
                        0.253,
                        depth=0.038,
                        lod=lod,
                    )
            if plan is core and i == 3:
                # North end is exposed below the high reading room.
                w.poly(
                    [(0, 0, -1.24), (8.69, 0, -1.24), (8.69, 0, 5.55), (0, 0, 5.55)],
                    *BRICK
                )
            if plan is core and i == 1:
                w.poly(
                    [(0, 0, -1.24), (4.83, 0, -1.24), (4.83, 0, 2.23), (0, 0, 2.23)],
                    *BRICK
                )
            if plan is east and i == 1 and not lod:
                for x in (5.14, 5.71, 6.28):
                    w.box(x, x + 0.42, -0.19, 0, 0.5, 1.12, "metal", "#74766e")
                    w.box(x + 0.18, x + 0.23, -0.1, 0, -0.55, 0.5, *FRAME)
                for j in range(8):
                    w.box(
                        8.53,
                        10.42,
                        -0.12,
                        0.01,
                        0.77 + j * 0.11,
                        0.83 + j * 0.11,
                        *FRAME
                    )
            if not lod and L > 6:
                w.box(0.24, 0.36, -0.14, 0, base, h, *COPING)
            height = h + (0.46 if plan is core else 0.23)
            w.box(0, L, 0.008, 0.25, h, height, *finish, "d")
            w.box(
                0,
                L,
                -0.055,
                0.285,
                height,
                height + 0.14 + 0.01 * (i % 2),
                *COPING,
                "d"
            )
            place(body, w, a, end)
    # The monitor runs level up to the higher cross-bay. Its north
    # section sheds west, dropping about 2.4 m in under four metres.
    for y0, y1, left, right in [
        (-10.44, 3.61, 9.42, 9.42),
        (3.61, 6.41, 10.55, 10.55),
        (6.41, 13.93, 8.02, 10.46),
    ]:
        x = -7.17
        body.poly([(x, y0, 5.55), (x, y0, left), (x, y1, left), (x, y1, 5.55)], *BRICK)
        for y in (y0, y1):
            pts = [(x, y, 5.55), (-3.15, y, 5.55), (-3.15, y, right), (x, y, left)]
            if y in (-10.44, 13.93) or left == 10.55:
                body.poly(pts if y < 0 or y == 3.61 else pts[::-1], *BRICK)
        body.poly(
            [(x, y0, left), (-3.15, y0, right), (-3.15, y1, right), (x, y1, left)],
            "roof_seam",
            "#8e8981",
        )
    # North stair to the lower courtyard grade.
    for j in range(8):
        body.box(
            4.48,
            6.77,
            22.66 + j * 0.29,
            22.95 + j * 0.29,
            -1,
            0.736 - j * 0.162,
            "concrete",
            "#958f84",
            "d",
        )
    if not lod:
        for x in (4.55, 6.7):
            for y, z in [(22.78, 0.736), (24.81, -0.398)]:
                body.box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, z, z + 0.94, *FRAME)
            body.tube(
                (x, 22.78, 1.676),
                (x, 24.81, 0.542),
                0.041,
                n=8,
                slot="metal",
                color=FRAME[1],
            )
    for x, y, z, width, depth, h in [
        (0.17, 1.16, 11.11, 2.81, 4.97, 13.5),
        (-0.8, 11.3, 11.11, 2, 1.5, 13.9),
        (-11, -9.92, 5.55, 3.54, 2.61, 7.34),
        (-2, -18.6, 5.55, 1.7, 2.31, 7.47),
        (12, 8, 2.23, 2.6, 2.8, 3.96),
    ]:
        body.box(x, x + width, y, y + depth, z - 0.08, h, "metal_panel", "#797975", "d")
        if not lod:
            body.box(
                x - 0.07,
                x + width + 0.07,
                y - 0.07,
                y + depth + 0.07,
                h,
                h + 0.11,
                *COPING,
                "d"
            )
            for j in range(6):
                body.box(
                    x + 0.21,
                    x + width - 0.21,
                    y - 0.08,
                    y + 0.01,
                    h - 0.98 + j * 0.125,
                    h - 0.91 + j * 0.125,
                    *FRAME
                )
    m.add(body, yaw=0.0255)
