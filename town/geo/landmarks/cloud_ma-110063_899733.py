"""Hadley yard saltbox. Surveyed roof sections, designed elevations. See out/research/ma-110063_899733.md."""

import math
import os
import sys

from mesh import Mesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, wall, bx, q


NAME = "yard_saltbox"
IDS = ["ma-110063_899733"]
SIDING, PAINT = "board_batten", "#924c3b"
TRIM, ACCENT, GLASS = "#d3c5a9", "#524333", "#3b494a"
ROOF, SLATE = "roof_seam", "#a29379"
PLAN = [
    [-7.5, 6.3],
    [-7.5, -3.6],
    [-3.4, -3.6],
    [-3.4, -7.1],
    [6.7, -7.1],
    [6.7, 6.3],
    [-3.4, 6.3],
]


def build(b, lod, m, pieces):
    house = Mesh()

    def roof(profile, start, end, base, across=False, lip=0.19):
        """Fold the surveyed section along the ridge. Close each rake down to the wall plate."""

        def point(u, v, z):
            return (v, u, z) if across else (u, v, z)

        def panel(vertices, material, color):
            house.poly(
                [point(*p) for p in (vertices[::-1] if across else vertices)],
                material,
                color,
            )

        for (a, h), (c, k) in zip(profile, profile[1:]):
            s, t = start - lip, end + lip
            top = [(a, s, h), (c, s, k), (c, t, k), (a, t, h)]
            panel(top, ROOF, SLATE)
            if not lod:
                panel([(x, y, z - 0.11) for x, y, z in top[::-1]], "wood", TRIM)
            for p, r in zip(top, top[1:] + top[:1]):
                if p[0] == r[0] and p[0] not in (profile[0][0], profile[-1][0]):
                    continue
                panel(
                    [(*p[:2], p[2] - 0.11), (*r[:2], r[2] - 0.11), r, p], "wood", TRIM
                )
            for v in (start, end):
                face = [(a, v, base), (c, v, base), (c, v, k - 0.11), (a, v, h - 0.11)]
                panel(face if v == start else face[::-1], SIDING, PAINT)
        for u, z, v, w in [
            (profile[0][0], profile[0][1], end, start),
            (profile[-1][0], profile[-1][1], start, end),
        ]:
            panel(
                [(u, v, base), (u, w, base), (u, w, z - 0.11), (u, v, z - 0.11)],
                SIDING,
                PAINT,
            )

    def light(x, width=1, low=0.85, high=2.23, bars=(1, 1)):
        return W(
            x,
            width,
            low,
            high,
            bars=bars,
            depth=0.15,
            frame=TRIM,
            glass=GLASS,
            head=None,
        )

    def entry(x, width=1.14, level=0.06):
        return W(
            x,
            width,
            level,
            level + 2.34,
            door=True,
            depth=0.21,
            leaf=ACCENT,
            frame=TRIM,
            glass=GLASS,
        )

    def elevation(index, plate, openings, detail=None):
        a, c = PLAN[index], PLAN[(index + 1) % len(PLAN)]
        length = math.dist(a, c)
        f = Mesh()
        wall(f, length, -1.2, plate, PAINT, openings, lod, SIDING)
        q(f, 0, length, -1.2, 0.025, 0.012, "#827c70", "concrete")
        for x in (0.07, length - 0.07):
            j = index if x == 0.07 else (index + 1) % len(PLAN)
            p, t, u = PLAN[j - 1], PLAN[j], PLAN[(j + 1) % len(PLAN)]
            if (t[0] - p[0]) * (u[1] - t[1]) < (t[1] - p[1]) * (u[0] - t[0]):
                continue
            bx(f, x - 0.063, x + 0.063, 0, 0.055, 0.03, plate, TRIM, "wood")
        for o in openings:
            l, r, z, h = (o[key] for key in ("x0", "x1", "z0", "z1"))
            assert 0.14 < l < r < length - 0.14 and h < plate
            if not lod:
                for x in (l - 0.04, r + 0.04):
                    bx(f, x - 0.04, x + 0.04, 0, 0.065, z, h, TRIM, "wood")
                bx(f, l - 0.09, r + 0.09, 0, 0.09, h, h + 0.105, TRIM, "wood")
            if o.get("door"):
                bx(
                    f,
                    l - 0.16,
                    r + 0.16,
                    -0.22,
                    0.47,
                    -0.42,
                    z - 0.012,
                    "#a29c8e",
                    "concrete",
                    skip="d",
                )
                if not lod:
                    bx(
                        f,
                        l,
                        r,
                        -0.19,
                        0.08,
                        z - 0.01,
                        z + 0.018,
                        "#968974",
                        "metal",
                        skip="",
                    )
                    bx(
                        f,
                        r + 0.17,
                        r + 0.32,
                        0,
                        0.13,
                        z + 1.77,
                        z + 2.07,
                        "#393734",
                        "metal",
                    )
                    bx(
                        f,
                        r + 0.19,
                        r + 0.30,
                        0.13,
                        0.16,
                        z + 1.82,
                        z + 2.02,
                        "#f4ddab",
                        "lit_glass",
                    )
        if detail:
            detail(f)
        house.add(f, at=(*a, 0), yaw=math.atan2(c[1] - a[1], c[0] - a[0]))

    # Asymmetric saltbox. The west outshot stops at the yard notch.
    roof([(-3.4, 3.57), (-2.15, 4.24), (4.11, 5.99), (6.7, 4.04)], -7.1, 6.3, 3.32)
    roof([(-7.5, 2.32), (-3.4, 3.57)], -3.6, 6.3, 2.13, lip=0.19)

    elevation(0, 2.13, [light(x, 1.5, 1.08, 1.88, (2, 0)) for x in (1.82, 5, 8.25)])
    elevation(1, 2.13, [light(1.98, 2.11, 1.13, 1.89, (3, 0))])
    elevation(2, 3.32, [entry(1.74)])
    elevation(
        3,
        3.32,
        [
            light(1.8, 1.71, 1.11, 2.59),
            light(4.7, 1.71, 1.11, 2.59),
            light(8, 1.07, 1.5, 2.62),
        ],
        lambda f: bx(f, 6.3, 6.85, 0, 0.18, 0.7, 1.67, "#928e83", "metal"),
    )

    def carriage(f):
        # Two track-hung pairs with inset lights and diagonal braces.
        for x in (2.28, 10.82):
            bx(f, x - 1.99, x + 1.99, 0, 0.15, 3.02, 3.17, "#393b38", "metal")
            for side in (-1, 1):
                a = x + side * 0.86
                bx(f, a - 0.84, a + 0.84, 0, 0.09, 0.16, 2.97, ACCENT, "wood")
                for z in (0.24, 1.94, 2.82):
                    bx(f, a - 0.82, a + 0.82, 0.09, 0.14, z, z + 0.1, TRIM, "wood")
                for k in (-0.75, 0.75):
                    bx(
                        f,
                        a + k - 0.05,
                        a + k + 0.05,
                        0.09,
                        0.14,
                        0.34,
                        1.94,
                        TRIM,
                        "wood",
                    )
                q(f, a - 0.68, a + 0.68, 2.08, 2.78, 0.12, GLASS, "glass")
                if not lod:
                    for k in (-0.23, 0.23):
                        bx(
                            f,
                            a + k - 0.026,
                            a + k + 0.026,
                            0.12,
                            0.16,
                            2.08,
                            2.78,
                            TRIM,
                            "wood",
                        )
                    f.tube(
                        (a - 0.69 * side, -0.147, 0.36),
                        (a + 0.69 * side, -0.147, 1.92),
                        0.068,
                        n=4,
                        slot="wood",
                        color=TRIM,
                    )
                    bx(
                        f,
                        a - side * 0.57 - 0.035,
                        a - side * 0.57 + 0.035,
                        0.105,
                        0.21,
                        0.98,
                        1.27,
                        "#222724",
                        "metal",
                    )

    elevation(
        4, 3.32, [entry(6.16, 1.24, 0.17), light(7.91, 0.85, 1.36, 2.5)], carriage
    )
    elevation(5, 3.32, [light(x, 1.76, 1.31, 2.5, (2, 0)) for x in (2.4, 5.1, 8.21)])
    elevation(6, 2.13, [light(2.06, 1.64, 1.11, 1.89, (2, 0))])
    house.box(3.57, 4.4, 0.54, 1.36, 5.52, 7.16, "brick", "#815744")
    house.box(3.48, 4.49, 0.45, 1.45, 7.16, 7.31, "concrete", "#c3b9a6")
    m.add(house, yaw=0.029)
