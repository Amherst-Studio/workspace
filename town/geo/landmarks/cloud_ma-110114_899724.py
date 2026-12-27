"""Hadley parking court. Surveyed roof sections, designed elevations. See out/research/ma-110114_899724.md."""

import math
import os
import sys

from mesh import Mesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, wall, bx, q


NAME = "parking_court"
IDS = ["ma-110114_899724"]
SIDING, PAINT = "clapboard", "#9aab9f"
TRIM, ACCENT, GLASS = "#f0e9d7", "#864532", "#36535b"
ROOF, SLATE = "roof_asphalt", "#626565"
PLAN = [
    [-7.4, 17.3],
    [-7.4, -17.2],
    [3.1, -17.2],
    [3.1, -5.9],
    [12.4, -5.9],
    [12.4, 4.8],
    [3.1, 4.8],
    [3.1, 17.3],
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

    # The centre of the west pitch is shallower over the entrance.
    roof([(-7.4, 2.78), (-1.76, 5.52), (3.1, 2.96)], -17.2, 17.3, 2.64)
    roof([(-5.9, 2.93), (-0.93, 5.04), (4.8, 2.75)], -1.55, 12.4, 2.64, True)

    def arcade(f):
        for a, c in [(2, 10.4), (13, 21.4), (24, 32.4)]:
            bx(f, a, c, 0.01, 1.15, 2.49, 2.63, ACCENT, "wood", skip="")
            for x in (a + 0.15, c - 0.15):
                bx(
                    f,
                    x - 0.072,
                    x + 0.072,
                    0.86,
                    1.01,
                    -0.42,
                    2.49,
                    TRIM,
                    "wood",
                    skip="",
                )
                bx(
                    f,
                    x - 0.12,
                    x + 0.12,
                    0.82,
                    1.05,
                    -0.44,
                    0.36,
                    "#8c8880",
                    "concrete",
                    skip="",
                )
        for x in (1, 11.8, 22.7, 33.5):
            bx(f, x - 0.05, x + 0.05, 0, 0.11, 0.1, 2.7, TRIM, "metal")

    frontage = []
    for x in (6.1, 17.2, 28.3):
        frontage.extend(
            [
                light(x - 2.36, 2.82, 0.54, 2.28, (2, 0)),
                entry(x),
                light(x + 2.21, 2.45, 0.54, 2.28, (2, 0)),
            ]
        )
    elevation(0, 2.64, frontage, arcade)

    def hayloft(f):
        for x in (4.98, 6.27):
            q(f, x - 0.53, x + 0.53, 3.03, 4.15, 0.03, TRIM, "wood")
            q(f, x - 0.43, x + 0.43, 3.14, 4.04, 0.05, GLASS, "glass")
            q(f, x - 0.03, x + 0.03, 3.14, 4.04, 0.07, TRIM, "wood")

    elevation(
        1, 2.64, [light(x, 1.62, 0.86, 2.2, (1, 0)) for x in (2, 4.95, 8.4)], hayloft
    )
    elevation(2, 2.64, [light(2), light(4), entry(6.4), light(9, 1.4, 1.45)])
    elevation(3, 2.64, [light(1.8, 2.1), light(5, 2.1), light(7.75)])
    elevation(4, 2.64, [light(x, 1.68, 1.15, 2.3, (1, 0)) for x in (1.6, 4, 6.5, 9)])
    elevation(5, 2.64, [light(2.3, 2.9), light(6.6, 2.9)])
    elevation(6, 2.64, [entry(1.6), light(4.5), light(6.3), light(10, 2.55)])
    elevation(
        7,
        2.64,
        [light(2, 2), light(5, 1.1, 1.4), entry(8)],
        lambda f: bx(f, 6.1, 6.64, 0, 0.23, 0.67, 1.49, "#737771", "metal"),
    )
    house.box(6.86, 7.23, -0.35, 0.04, 4.36, 5.31, "metal", "#686a67")
    m.add(house, yaw=0.063)
