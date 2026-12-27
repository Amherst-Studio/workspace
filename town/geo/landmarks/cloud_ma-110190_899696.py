"""Hadley long shop. Surveyed roof sections, designed elevations. See out/research/ma-110190_899696.md."""

import math
import os
import sys

from mesh import Mesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, wall, bx, q


NAME = "long_shop"
IDS = ["ma-110190_899696"]
SIDING, PAINT = "clapboard", "#c7bfae"
TRIM, ACCENT, GLASS = "#404c50", "#9b4635", "#3b555e"
ROOF, SLATE = "roof_asphalt", "#747477"
PLAN = [
    [-2.6, 14],
    [-2.6, 8.3],
    [-5.3, 8.3],
    [-5.3, -2.4],
    [-8.6, -2.4],
    [-8.6, -6.8],
    [-4.7, -6.8],
    [-4.7, -10.7],
    [6.1, -10.7],
    [6.1, 8.3],
    [2.2, 8.3],
    [2.2, 14],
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

    roof([(-5.3, 2.93), (0.48, 6.23), (6.1, 2.97)], -10.7, 8.3, 2.76)
    roof([(-2.6, 3.02), (0.43, 4.52), (2.2, 3.24)], 7.99, 14, 2.72)
    roof([(-6.8, 3.14), (-4.6, 4.47), (-2.4, 3.12)], -8.6, -2.05, 2.81, True)
    # Close the narrow shoulders at the offset south frontage.
    house.poly(
        [
            (-5.3, -10.7, 2.76),
            (-4.7, -10.7, 2.76),
            (-4.7, -10.7, 2.24),
            (-5.3, -10.7, 2.24),
        ][::-1],
        SIDING,
        PAINT,
    )
    house.box(-5.3, -4.7, -10.7, -6.8, 2.24, 2.76, SIDING, PAINT, skip="frbu")

    def shop(f):
        # Painted kick plates and a pale surround under the deep east awning.
        for x, w in ((7.7, 1.64), (13.57, 1.14)):
            for side in (-1, 1):
                u = x + side * (w / 2 + 0.085)
                bx(f, u - 0.08, u + 0.08, 0.065, 0.107, 0.06, 2.4, "#ebdcb6", "wood")
            bx(
                f,
                x - w / 2 + 0.09,
                x + w / 2 - 0.09,
                -0.175,
                -0.146,
                0.17,
                0.33,
                "#bc9d6e",
                "metal",
            )
        for a, c in ((0.62, 11.24), (12.3, 18.25)):
            bx(f, a, c, 0, 0.9, 2.54, 2.69, ACCENT, "metal", skip="")
            for x in (a + 0.22, c - 0.22):
                f.tube(
                    (x, -0.78, 2.54),
                    (x, -0.04, 1.98),
                    0.045,
                    n=6,
                    slot="wood",
                    color=TRIM,
                )
        for x in (0.32, 11.77, 18.64):
            bx(f, x - 0.054, x + 0.054, 0, 0.117, 0.08, 2.83, TRIM, "metal")

    elevation(0, 2.72, [light(1.65, 1.47, 1.16), light(4.47, 1.47, 1.16)])
    elevation(1, 2.76, [light(1.35, 1.17)])
    elevation(
        2, 2.76, [light(1.62), entry(4.17), light(7.76, 2.26, 0.99, 2.31, (2, 0))]
    )
    elevation(3, 2.81, [light(1.68, 1.77, 0.79, 2.33, (1, 0))])
    elevation(4, 2.81, [entry(2.2, 1.93)])
    elevation(5, 2.81, [light(1.93, 2.52, 0.71, 2.32, (2, 0))])
    elevation(6, 2.76, [light(1.86, 1.85, 0.69, 2.13, (1, 0))])

    def display(f):
        bx(f, 0.68, 10.12, 0, 0.2, 0.31, 0.43, TRIM, "wood")
        for j in range(6):
            q(f, 4.61, 5.93, 3.54 + j * 0.142, 3.63 + j * 0.142, 0.045, TRIM, "metal")
        for x in (1.06, 5.42, 9.7):
            bx(f, x - 0.078, x + 0.078, 0, 0.14, 0.43, 2.74, ACCENT, "wood")

    elevation(
        7, 2.76, [light(x, 3.86, 0.46, 2.36, (2, 0)) for x in (3.24, 7.54)], display
    )
    elevation(
        8,
        2.76,
        [
            light(2.32, 2.26, 0.56, 2.28, (1, 0)),
            light(5.01, 2.26, 0.56, 2.28, (1, 0)),
            entry(7.7, 1.64),
            light(9.94, 1.49),
            entry(13.57),
            light(16.45, 2.37, 0.95, 2.27, (2, 0)),
        ],
        shop,
    )
    elevation(9, 2.76, [light(2, 1.6, 1.33)])
    elevation(10, 2.72, [light(2.78, 2.04, 1.22)])
    elevation(
        11,
        2.72,
        [entry(1.36), light(3.64, 1.15, 1.26)],
        lambda f: bx(f, 2.41, 2.79, 0, 0.21, 0.72, 1.44, "#756e61", "metal"),
    )
    m.add(house, yaw=0.052)
