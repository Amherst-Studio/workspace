"""Western apartments. 1987 register and measured asymmetric gables.
Designed blue siding, braced entrance, sidelight and garden boxes."""

from math import atan2, hypot, pi
from mesh import Mesh

NAME = "cloud_ma-114193_902042"
IDS = ["ma-114193_902042"]
SEAT = {IDS[0]: 0}
GLASS = ("#354d59", "#465f68", "#314551", "#556974")
TRIM = "#ece5d5"
DOOR = "#883e30"
SHINGLE = "#565452"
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
                        x + 0.17, x + step - 0.17, 1.21, 1.88, "glass", GLASS[1], 0.108
                    )
                    for t in (0.18, 0.55):
                        box(
                            x + t,
                            x + t + 0.3,
                            0.094,
                            0.127,
                            0.22,
                            0.87,
                            "wood",
                            "#a25440",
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
                        0.061,
                        0.149,
                        head - 0.38,
                        head - 0.335,
                        "paint",
                        TRIM,
                    )
                    for d in (0.32, 0.68):
                        a = x + step * d
                        box(
                            a - 0.014,
                            a + 0.014,
                            0.079,
                            0.15,
                            head - 0.335,
                            head - 0.05,
                            "paint",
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
            if detail:
                detail(w, length)
        if lod and edge == 3:
            timber(w, length)
        m.add(w, (*r[edge], 0), atan2(dy, dx))

    def timber(w, L):
        for x in (5.76, 8.92):
            w.box(x - 0.095, x + 0.095, -0.19, 0.014, -0.12, 0.21, "stone", BASE)
            w.box(x - 0.08, x + 0.08, -0.16, 0, 0.16, 2.49, "wood", DOOR)
            w.tube((x, -0.11, 1.97), (x, -1, 2.48), 0.056, n=6, slot="wood", color=DOOR)
        w.box(5.45, 9.25, -1.16, 0.02, 2.41, 2.53, "wood", TRIM)
        for x, X, z, Z in [(5.4, 7.35, 2.57, 3.19), (7.35, 9.3, 3.19, 2.57)]:
            w.poly(
                [(x, -1.22, z), (X, -1.22, Z), (X, 0.04, Z), (x, 0.04, z)],
                "roof_asphalt",
                SHINGLE,
            )
            w.poly(
                [
                    (x, -1.22, z - 0.12),
                    (X, -1.22, Z - 0.12),
                    (X, -1.22, Z),
                    (x, -1.22, z),
                ],
                "paint",
                TRIM,
            )
        w.poly(
            [(5.51, -1.12, 2.52), (9.19, -1.12, 2.52), (7.35, -1.12, 3.15)],
            "board_batten",
            DOOR,
        )
        w.box(6, 8.68, -1.31, 0.01, -0.36, 0.016, "concrete", BASE)

    def sill(w, L):
        for c in (3.1, 11.64):
            w.box(c - 1.57, c + 1.57, -0.31, -0.07, 0.54, 0.75, "wood", DOOR)
            for x in (c - 1, c + 1):
                w.box(x - 0.04, x + 0.04, -0.26, 0.01, 0.43, 0.57, "metal", IRON)

    def plant(w, L):
        for j in range(6):
            w.box(
                0.48,
                1.34,
                -0.105,
                0.012,
                1.12 + 0.094 * j,
                1.185 + 0.094 * j,
                "metal",
                IRON,
            )
        w.box(5.81, 6.32, -0.18, 0.02, 1.05, 1.67, "metal_panel", "#929186")
        w.tube(
            (6.08, -0.09, -0.11), (6.08, -0.09, 1.06), 0.04, slot="metal", color=IRON
        )

    blue = ("clapboard", "#849b9e")
    cedar = ("board_batten", "#a59981")
    wall(
        3,
        2.48,
        [
            (1.64, 1.28, 0.81, 2.16, 1),
            (4.12, 2.14, 0.81, 2.16, 2),
            (6.38, 0.52, 0.34, 2.11, 1),
            (7.42, 1.04, 0.04, 2.15, 1),
            (10.6, 2.01, 0.74, 2.15, 2),
        ],
        *blue,
        timber
    )
    wall(
        4,
        2.56,
        [
            (2.78, 2.42, 0.8, 2.15, 2),
            (6.36, 0.86, 1.26, 2.1, 1),
            (9.82, 2.4, 0.8, 2.15, 2),
            (13.57, 1.06, 0.01, 2.1, 1),
            (16.81, 2.39, 0.8, 2.15, 2),
        ],
        *blue
    )
    wall(5, 2.47, [(1.39, 1.25, 0.96, 2.16, 1)], *blue)
    wall(
        6,
        2.53,
        [
            (1.91, 1.25, 0.87, 2.18, 1),
            (4.45, 1.25, 0.87, 2.18, 1),
            (7.86, 2.44, 0.85, 2.18, 2),
        ],
        *cedar
    )
    wall(7, 2.46, [(3.53, 2.65, 0.96, 2.17, 3)], *cedar, plant)
    wall(
        0,
        2.52,
        [
            (1.38, 1.04, 0.025, 2.1, 1),
            (4.13, 1.5, 0.88, 2.11, 2),
            (7.91, 2.71, 0.82, 2.11, 3),
        ],
        *cedar
    )
    wall(1, 2.46, [(1.4, 1.4, 1.28, 2.1, 2)], *blue)
    wall(
        2,
        2.56,
        [
            (3.1, 3.02, 0.8, 2.15, 3),
            (6.14, 1.03, 1.15, 2.14, 1),
            (8.58, 1.05, 1.15, 2.14, 1),
            (11.64, 3.02, 0.8, 2.15, 3),
            (15.81, 1.61, 0.94, 2.14, 2),
            (18.07, 0.86, 0.94, 2.14, 1),
        ],
        *blue,
        sill
    )
    # Sweep the two halves separately. The east shoulder ends 27 cm early.
    roof = Mesh()

    def pitch(x, X, z, Z, y, Y):
        plane = [(x, y, z), (X, y, Z), (X, Y, Z), (x, Y, z)]
        base = [(a, b, h - 0.16) for a, b, h in plane]
        roof.poly(plane, "roof_asphalt", SHINGLE)
        roof.poly(base[::-1], "paint", TRIM)
        for i in range(4):
            j = (i + 1) % 4
            roof.poly([base[i], base[j], plane[j], plane[i]], "paint", TRIM)

    pitch(-0.19, 5.93, 2.75, 5.38, -0.25, 19.32)
    pitch(5.93, 12.56, 5.38, 2.67, -0.25, 19.05)
    pitch(2.73, 5.88, 2.75, 4.13, 18.74, 29.06)
    pitch(5.88, 9.79, 4.13, 2.62, 18.74, 29.06)
    for x, y, Y in [
        (0, 0, 19.12),
        (12.37, 0, 18.85),
        (2.9, 19.12, 28.84),
        (9.62, 18.85, 28.84),
    ]:
        roof.box(x - 0.056, x + 0.056, y + 0.01, Y - 0.01, 2.43, 2.71, "paint", TRIM)
    for l, c, h, z, y in [
        (0, 5.93, 12.37, 5.38, 0.018),
        (0, 5.93, 12.37, 5.38, 18.833),
        (2.9, 5.88, 9.62, 4.13, 28.816),
    ]:
        side = [
            (l, y, 2.42),
            (h, y, 2.42),
            (h, y, 2.63),
            (c, y, z - 0.06),
            (l, y, 2.75),
        ]
        roof.poly(side if y < 1 else side[::-1], "board_batten", "#648087")
    roof.box(0, 2.9, 18.82, 19.09, 2.428, 2.74, "paint", TRIM)
    roof.poly(
        [(0, 19.08, 2.58), (2.92, 19.08, 3.91), (2.92, 19.08, 2.58)],
        "board_batten",
        "#648087",
    )
    roof.box(5.39, 6.47, -0.046, 0.025, 3.56, 4.42, "paint", TRIM)
    for i in range(8):
        roof.box(
            5.5, 6.36, -0.096, -0.04, 3.65 + i * 0.086, 3.7 + i * 0.086, "metal", IRON
        )
    m.add(roof, (*r[3], 0), atan2(1.77, 12.24))
