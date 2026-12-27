"""Hadley store, 1990. Surveyed shed roof with dropped rear bay.
Parking on both sides is documented. Brick, shopfronts and service openings designed."""

from math import atan2, hypot, pi
from mesh import Mesh

NAME = "cloud_ma-114259_902069"
IDS = ["ma-114259_902069"]
SEAT = {IDS[0]: 0}
GLASS = ("#354d59", "#465f68", "#314551", "#556974")
TRIM = "#454e50"
DOOR = "#20565c"
BRICK = "#aa6249"
BAND = "#c5ad8c"
BASE = "#928e82"
IRON = "#384143"


def build(b, lod, m, pieces):
    r = b["ring"]

    def wall(edge, height, openings, finish, shade, detail=None):
        """Cut the elevation into piers and spandrels. Distances run CCW."""
        a = r[edge]
        end = r[(edge + 1) % len(r)]
        dx, dy = end[0] - a[0], end[1] - a[1]
        length = hypot(dx, dy)
        w = Mesh()
        box = w.box

        def panel(x, X, z, Z, slot, color, y=0):
            w.poly([(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], slot, color)

        def pier(x, X):
            panel(x, X, -1.2, 0.23, "concrete", BASE)
            panel(x, X, 0.23, height, finish, shade)

        last = 0
        for j, (c, width, sill, head, n) in enumerate(openings):
            l, h = c - width / 2, c + width / 2
            assert last < l < h < length
            pier(last, l)
            last = h
            door = sill < 0.2
            panel(l, h, -1.2, min(sill, 0.23), "concrete", BASE)
            if not door:
                panel(l, h, 0.23, sill, finish, shade)
            panel(l, h, head, height, finish, shade)
            if lod:
                panel(
                    l,
                    h,
                    sill,
                    head,
                    "paint" if door else "glass",
                    DOOR if door else GLASS[j % 4],
                )
                continue
            # Deep lining, projecting casing and drip.
            for x in (l, h):
                box(x - 0.05, x + 0.05, -0.065, 0.18, sill, head, "paint", TRIM)
            box(
                l - 0.07,
                h + 0.07,
                -0.09,
                0.18,
                head - 0.05,
                head + 0.065,
                "paint",
                TRIM,
            )
            box(
                l - 0.08,
                h + 0.08,
                -0.13,
                0.18,
                sill - 0.055,
                sill + 0.035,
                "concrete" if door else "paint",
                BASE if door else TRIM,
            )
            step = width / n
            for k in range(n):
                x = l + k * step
                if k:
                    box(x - 0.034, x + 0.034, -0.018, 0.17, sill, head, "paint", TRIM)
                if door:
                    panel(x, x + step, sill, head, "paint", DOOR, 0.13)
                    pull = x + step - 0.17 if k == 0 else x + 0.17
                    box(
                        pull - 0.025,
                        pull + 0.025,
                        0.025,
                        0.135,
                        sill + 0.9,
                        sill + 1.12,
                        "metal",
                        "#c4bda8",
                    )
                    box(
                        x + 0.09,
                        x + 0.33,
                        0.065,
                        0.14,
                        head - 0.145,
                        head - 0.07,
                        "metal",
                        IRON,
                    )
                    panel(
                        x + 0.115,
                        x + step - 0.115,
                        sill + 0.32,
                        head - 0.21,
                        "glass",
                        GLASS[k],
                        0.105,
                    )
                    box(
                        x + 0.08,
                        x + step - 0.08,
                        0.045,
                        0.125,
                        0.87,
                        0.97,
                        "metal",
                        TRIM,
                    )
                else:
                    panel(
                        x,
                        x + step,
                        sill,
                        head,
                        "glass",
                        GLASS[(j + k + edge) % 4],
                        0.145,
                    )
                    box(
                        x,
                        x + step,
                        0.02,
                        0.155,
                        head - 0.46,
                        head - 0.396,
                        "metal",
                        TRIM,
                    )
            if door:
                box(
                    l - 0.18,
                    h + 0.18,
                    -0.85,
                    0,
                    -0.42,
                    sill - 0.012,
                    "concrete",
                    BASE,
                    skip="b",
                )
                box(h + 0.13, h + 0.34, -0.12, 0, 1.75, 2.12, "metal", IRON, skip="b")
                box(
                    h + 0.15,
                    h + 0.32,
                    -0.16,
                    -0.11,
                    1.81,
                    2.04,
                    "lit_glass",
                    "#ffe8b3",
                    skip="b",
                )
        pier(last, length)
        box(0, length, -0.075, 0.02, height - 0.14, height, "paint", TRIM, skip="b")
        if not lod:
            for x in (0.14, length - 0.14):
                box(
                    x - 0.05,
                    x + 0.05,
                    -0.119,
                    -0.015,
                    -0.18,
                    height - 0.06,
                    "metal_panel",
                    TRIM,
                )
        if detail and (not lod or edge == 1):
            detail(w, length)
        m.add(w, (*a, 0), atan2(dy, dx))

    def marquee(w, L):
        for c, width in [(9.4, 7.9), (27.2, 5.4)]:
            w.box(
                c - width / 2,
                c + width / 2,
                -1.43,
                0.02,
                3.11,
                3.32,
                "metal_panel",
                DOOR,
            )
            w.box(
                c - width / 2 - 0.012,
                c + width / 2 + 0.012,
                -1.46,
                -1.4,
                3.07,
                3.15,
                "metal",
                "#b6976d",
            )
            if lod:
                continue
            for x in (c - width / 2 + 0.4, c + width / 2 - 0.4):
                w.tube((x, -1.31, 3.3), (x, 0, 4.08), 0.035, slot="metal", color=IRON)
        for c in (9.4, 27.2):
            w.box(c - 0.54, c + 0.54, -0.07, 0.01, 2.54, 2.72, "metal_panel", TRIM)
            w.box(c - 0.48, c + 0.48, -0.09, -0.05, 2.57, 2.69, "lit_glass", "#f2d29a")
        for x in (1, 5, 13.8, 18.6, 23.1, 31.4, 35.8):
            w.box(x - 0.25, x + 0.25, -0.2, 0.01, -0.25, 4.5, "brick", "#924d39")
            w.box(x - 0.31, x + 0.31, -0.25, 0.025, 4.47, 4.65, "stone", BAND)
        w.box(0, L, -0.11, 0, 3.58, 3.77, "stone", BAND, skip="b")
        w.box(0, L, -0.13, 0, 4.8, 5.2, "metal_panel", DOOR, skip="b")

    def services(w, L):
        for x in [1, 2.1, L - 1]:
            w.box(x - 0.32, x + 0.32, -0.15, 0.01, 1.17, 1.88, "metal_panel", "#8a908b")
            w.tube((x, -0.08, -0.2), (x, -0.08, 1.2), 0.04, slot="metal", color=IRON)
        for j in range(9):
            w.box(
                3,
                4.5,
                -0.13,
                0,
                2.4 + j * 0.09,
                2.46 + j * 0.09,
                "metal",
                IRON,
                skip="b",
            )

    def display(x, width=3, n=3):
        return x, width, 0.55, 3, n

    wall(
        1,
        5.39,
        [
            display(3),
            display(6.85, 2.25, 2),
            (9.4, 2.04, 0.08, 2.25, 2),
            display(11.87, 2, 2),
            display(16.2, 3.6),
            display(20.9, 3.3),
            display(24.8, 1.8, 2),
            (27.2, 1.06, 0.04, 2.16, 1),
            display(29.6, 2, 2),
            display(33.6),
        ],
        "brick",
        BRICK,
        marquee,
    )
    wall(
        2,
        5.38,
        [
            display(2.6, 3.6),
            display(7),
            (10.1, 1.08, 0.03, 2.16, 1),
            (13, 2, 1.2, 2.7, 2),
            (16.3, 2, 1.2, 2.7, 2),
        ],
        "brick",
        BRICK,
    )
    wall(
        3,
        4.59,
        [(3.2, 2, 1.45, 2.65, 2), (6, 1.05, 0.02, 2.15, 1), (9.8, 3, 1.45, 2.65, 3)],
        "block",
        BAND,
    )
    wall(4, 4.13, [(3.4, 1.8, 1.6, 2.6, 2)], "block", BAND)
    wall(
        5,
        4.13,
        [
            (5.9, 2.08, 0.04, 2.21, 2),
            (9, 2.5, 1.5, 2.7, 2),
            (15.5, 3.6, 1.4, 2.6, 3),
            (19, 1.05, 0.04, 2.16, 1),
        ],
        "block",
        BAND,
        services,
    )
    wall(
        0,
        4.32,
        [
            (5.6, 1, 0.05, 2.16, 1),
            (9, 2.5, 1.6, 2.8, 2),
            (14, 2.5, 1.6, 2.8, 2),
            display(21, 4, 4),
        ],
        "brick",
        BRICK,
        services,
    )
    roof = Mesh()

    def deck(x, X, y, Y, z, Z):
        roof.extrude(
            [(y, z), (Y, Z), (Y, Z - 0.16), (y, z - 0.16)],
            x,
            X,
            "roof_membrane",
            "#d4d1c3",
        )

    deck(-0.08, 36.78, -0.08, 18.81, 5.5, 4.71)
    deck(-0.08, 12.8, 18.81, 25, 4.71, 4.45)
    deck(12.8, 24.42, 18.76, 25, 4.45, 4.22)
    roof.extrude(
        [(0.024, 4.31), (24.93, 4.31), (24.93, 4.4), (0.024, 5.43)],
        0.008,
        0.16,
        "brick",
        BRICK,
    )
    roof.box(0.02, 12.78, 24.77, 24.96, 4.12, 4.39, "block", BAND)
    roof.box(12.68, 12.84, 18.74, 24.97, 4.17, 4.58, "metal_panel", TRIM)
    roof.box(36.55, 36.72, 0.02, 18.78, 4.58, 5.38, "brick", BRICK, skip="r")
    roof.box(36.47, 36.82, 0, 18.85, 5.38, 5.47, "metal", TRIM)
    for x, y in [(6, 10), (16, 16), (10, 6.4)]:
        z = 5.5 - 0.042 * y
        roof.box(
            x - 0.42,
            x + 0.42,
            y - 0.41,
            y + 0.41,
            z - 0.08,
            z + 0.32,
            "metal_panel",
            "#898b86",
        )
        roof.box(
            x - 0.51, x + 0.51, y - 0.51, y + 0.51, z + 0.32, z + 0.42, "metal", TRIM
        )
    m.add(roof, (*r[1], 0), atan2(8.27, 35.8))
