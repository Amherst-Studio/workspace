"""Hadley stepped conversion. Surveyed roof sections, designed elevations. See out/research/ma-110129_899681.md."""

import math
import os
import sys

from mesh import Mesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, wall, bx, q


NAME = "stepped_conversion"
IDS = ["ma-110129_899681"]
SIDING, PAINT = "clapboard", "#ddc7a0"
TRIM, ACCENT, GLASS = "#f5eed9", "#3d554d", "#35434c"
ROOF, SLATE = "roof_asphalt", "#636269"
PLAN = [
    [-6.5, 11.4],
    [-6.5, -10.8],
    [0.6, -10.8],
    [0.6, -9.6],
    [3.8, -9.6],
    [3.8, -5.8],
    [9.9, -5.8],
    [9.9, 2.2],
    [3.4, 2.2],
    [3.4, 11.4],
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

    # Offset front block, lower southeast lean-to and east ell.
    roof([(-6.5, 4.16), (-1.25, 7.61), (3.4, 4.12)], -2.28, 11.4, 3.96)
    roof([(-6.5, 5.4), (-2.54, 7.96), (0.6, 5.85)], -10.8, -2.27, 5.14)
    roof([(-5.8, 4.22), (-2.42, 6.72), (2.2, 4.04)], -1, 9.9, 3.83, True)
    roof([(0.6, 3.22), (3.8, 2.82)], -9.6, -5.8, 2.67)
    # Step below the higher west eave and the recessed south return.
    house.box(-6.5, 0.6, -10.8, -2.28, 3.96, 5.14, SIDING, PAINT, skip="frdub")
    house.box(0.55, 0.6, -9.6, -2.28, 2.67, 3.96, SIDING, PAINT, skip="lfbud")

    house.poly(
        [(0.6, -5.8, 2.67), (3.8, -5.8, 2.67), (3.8, -5.8, 3.83), (0.6, -5.8, 3.83)],
        SIDING,
        PAINT,
    )

    def portico(f):
        q(f, 3.37, 4.45, 5.65, 6.59, 0.035, TRIM, "wood")
        for j in range(6):
            q(f, 3.47, 4.35, 5.75 + j * 0.13, 5.82 + j * 0.13, 0.055, ACCENT, "metal")
        bx(f, 4.36, 6.92, 0, 1.38, 2.63, 2.84, TRIM, "wood", skip="")
        bx(f, 4.3, 6.98, 0, 1.42, 2.84, 2.94, ACCENT, "metal", skip="")
        for x in (4.55, 6.74):
            bx(f, x - 0.09, x + 0.09, 1, 1.18, -0.3, 2.63, TRIM, "wood", skip="")
            bx(
                f,
                x - 0.15,
                x + 0.15,
                0.94,
                1.24,
                -0.35,
                0.24,
                "#918b80",
                "stone",
                skip="",
            )
        bx(f, 0, 7.1, 0, 0.09, 3, 3.16, TRIM, "wood")

    elevation(
        0,
        3.96,
        [
            light(x, 1.03, 0.82, 2.41, (1, 2))
            for x in (1.6, 4.3, 7.5, 9.8, 14.5, 17.1, 20.5)
        ]
        + [entry(12)],
    )
    elevation(
        1,
        5.14,
        [
            light(x, 1.09, z, z + 1.55, (1, 2))
            for x in (1.34, 3.45, 5.64)
            for z in (0.86, 3.39)
            if x != 5.64 or z > 3
        ]
        + [entry(5.64)],
        portico,
    )
    elevation(2, 3.96, [])
    elevation(3, 2.67, [light(1.6, 2, 0.84, 2.19, (2, 1))])
    elevation(4, 2.67, [light(1.8, 1.48)])
    elevation(5, 3.83, [light(1.32), light(2.96), entry(4.92)])
    elevation(6, 3.83, [light(x, 1.54, 0.84, 2.55, (1, 2)) for x in (1.48, 4.1, 6.57)])
    elevation(7, 3.83, [light(1.7, 1.35, 1.29), light(4.76, 1.35, 1.29)])
    elevation(8, 3.96, [light(1.61), entry(4.7), light(7.27)])

    def rear(f):
        bx(f, 4.87, 5.46, 0, 0.25, 0.68, 1.68, "#837f73", "metal")
        for x in (3.08, 5.98):
            q(f, x - 0.61, x + 0.61, 4.25, 5.63, 0.03, TRIM, "wood")
            q(f, x - 0.51, x + 0.51, 4.35, 5.53, 0.05, GLASS, "glass")
            q(f, x - 0.51, x + 0.51, 4.9, 4.96, 0.07, TRIM, "wood")

    elevation(
        9,
        3.96,
        [light(x, 1.16, 0.92, 2.42, (1, 2)) for x in (1.43, 3.89, 6.24, 8.45)],
        rear,
    )
    # Return above the lean-to, below the projecting front floor.
    house.box(0.53, 0.6, -9.6, -2.28, 3.96, 5.14, SIDING, PAINT, skip="lfbud")
    house.box(-3.95, -3.19, -6.9, -6.24, 6.68, 8.31, "brick", "#8f5543")
    house.box(-4.02, -3.12, -6.97, -6.17, 8.31, 8.46, "stone", "#b5a88f")
    m.add(house, yaw=0.059)
