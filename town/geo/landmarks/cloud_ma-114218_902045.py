"""Eastern apartments. Surveyed paired ridges, 1987 Hadley record.
Designed porch, shutters, paired sash and service end."""

from math import atan2, hypot, pi
from mesh import Mesh

NAME = "cloud_ma-114218_902045"
IDS = ["ma-114218_902045"]
SEAT = {IDS[0]: 0}
GLASS = ("#354d59", "#465f68", "#314551", "#556974")
TRIM = "#ede5d2"
DOOR = "#254c47"
SHINGLE = "#625f59"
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
                        x + 0.15, x + step - 0.15, 1.13, 1.92, "glass", GLASS[0], 0.118
                    )
                    for offset in (0.16, 0.54):
                        box(
                            x + offset,
                            x + offset + 0.29,
                            0.099,
                            0.12,
                            0.22,
                            0.82,
                            "wood",
                            "#335654",
                        )
                    for z in (1.5,):
                        box(
                            x + 0.14,
                            x + step - 0.14,
                            0.087,
                            0.125,
                            z,
                            z + 0.046,
                            "wood",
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
                    mid = (sill + head) / 2
                    box(
                        x,
                        x + step,
                        0.056,
                        0.15,
                        mid - 0.032,
                        mid + 0.032,
                        "paint",
                        TRIM,
                    )
                    box(
                        x + step / 2 - 0.014,
                        x + step / 2 + 0.014,
                        0.082,
                        0.15,
                        mid + 0.032,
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
            porch(w, length)
        m.add(w, (*a, 0), atan2(dy, dx))

    def win(c, n=1, s=0.83):
        return c, 1.03 * n, s, 2.18, n

    def utility(w, L):
        for x in (L - 0.65, L - 1.04):
            w.box(
                x - 0.15, x + 0.15, -0.155, 0.018, 1.13, 1.61, "metal_panel", "#85877d"
            )
            w.tube((x, -0.09, -0.1), (x, -0.09, 1.14), 0.033, slot="metal", color=IRON)

    def porch(w, L):
        w.box(2.31, 5.86, -1.32, 0.04, 2.38, 2.53, "paint", TRIM)
        w.extrude(
            [(-1.4, 2.52), (0.02, 2.88), (0.02, 2.97), (-1.4, 2.61)],
            2.19,
            5.98,
            "roof_seam",
            DOOR,
        )
        for x in (2.51, 5.66):
            w.box(x - 0.087, x + 0.087, -1.21, -1.04, 0.21, 2.38, "wood", TRIM)
            w.box(x - 0.16, x + 0.16, -1.29, -0.96, -0.4, 0.24, "brick", "#a26549")
            w.box(x - 0.13, x + 0.13, -1.25, -1, 2.11, 2.29, "paint", DOOR)
        w.box(2.25, 5.92, -1.48, -0.02, -0.33, 0.006, "concrete", BASE)

    def shutters(w, L):
        for x in (1.4, 6.95, 12.63, 17.8):
            for side in (-1, 1):
                c = x + side * 0.79
                w.box(c - 0.17, c + 0.17, -0.067, 0.012, 0.8, 2.22, "wood", DOOR)
                for z in (0.91, 1.53):
                    w.box(
                        c - 0.125,
                        c + 0.125,
                        -0.084,
                        -0.06,
                        z,
                        z + 0.49,
                        "paint",
                        "#335654",
                    )

    lap = ("clapboard", "#c2b699")
    wall(
        3,
        2.43,
        [win(1.27), (4, 1.02, 0.025, 2.13, 1), win(7.87, 3, 0.61), win(11.17)],
        *lap,
        porch
    )
    wall(
        4,
        2.53,
        [
            win(1.4),
            win(4.1, 2),
            win(6.95),
            (9.52, 1, -0.04, 2.04, 1),
            win(12.63),
            win(15.23, 2),
            win(17.8),
        ],
        *lap,
        shutters
    )
    wall(
        2,
        2.54,
        [
            win(1.65, 2),
            win(4.54),
            win(7.23, 1, 1.38),
            win(11.24, 2),
            win(14.7),
            win(17.52, 2),
        ],
        *lap
    )
    wall(1, 2.43, [win(1.55, 1, 1.19)], *lap)
    wall(5, 2.43, [win(1.4)], *lap)
    wall(6, 2.5, [win(1.68), win(4.4, 2), win(8.23)], *lap)
    wall(7, 2.43, [(1.37, 1, 0.035, 2.1, 1), win(3.84, 2)], *lap, utility)
    wall(0, 2.54, [win(2.15, 2), win(5.76), win(8.26, 1, 1.26)], *lap)
    roof = Mesh()

    def gable(left, peak, right, front, back, eave, ridge, finish, color):
        # Each bent is drawn in the south elevation, then swept north.
        profile = [(left, eave), (peak, ridge), (right, eave)]
        for (x, z), (X, Z) in zip(profile, profile[1:]):
            top = [
                (x, front - 0.18, z),
                (X, front - 0.18, Z),
                (X, back + 0.18, Z),
                (x, back + 0.18, z),
            ]
            bottom = [(a, y, h - 0.145) for a, y, h in top]
            roof.poly(top, "roof_asphalt", SHINGLE)
            roof.poly(bottom[::-1], "paint", TRIM)
            for j in [0, 2, 3 if x == left else 1]:
                k = (j + 1) % 4
                roof.poly([bottom[j], bottom[k], top[k], top[j]], "paint", TRIM)
        for x in (left + 0.14, right - 0.14):
            roof.box(
                x - 0.025,
                x + 0.025,
                front + 0.02,
                back - 0.02,
                2.415,
                eave - 0.055,
                "paint",
                TRIM,
            )
        for y in (front, back):
            end = y
            y += 0.016 if end == front else -0.016
            outline = [
                (left, y, 2.43),
                (right, y, 2.43),
                (right, y, eave - 0.07),
                (peak, y, ridge - 0.07),
                (left, y, eave - 0.07),
            ]
            roof.poly(outline if end == front else outline[::-1], finish, color)
        if not lod:
            y = front if front < 1 else back
            out = -1 if front < 1 else 1
            for j in range(7):
                z = ridge - 1.15 + j * 0.081
                half = 0.44 - 0.031 * j
                roof.box(
                    peak - half,
                    peak + half,
                    y + out * 0.02,
                    y + out * 0.095,
                    z,
                    z + 0.053,
                    "metal",
                    IRON,
                )

    gable(-0.16, 6.06, 12.8, 0, 19.33, 2.69, 5.39, "wall_shingle", "#988a71")
    gable(3.05, 6.22, 9.93, 19.33, 29.25, 2.68, 4.13, *lap)
    m.add(roof, (*r[3], 0), atan2(1.75, 12.53))
