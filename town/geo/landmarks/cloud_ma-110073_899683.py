"""Hadley walk bungalow. Surveyed roof sections, designed elevations. See out/research/ma-110073_899683.md."""

import math
import os
import sys

from mesh import Mesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, wall, bx, q


NAME = "walk_bungalow"
IDS = ["ma-110073_899683"]
SIDING, PAINT = "wall_shingle", "#899069"
TRIM, ACCENT, GLASS = "#f4dfb9", "#72372d", "#354843"
ROOF, SLATE = "roof_asphalt", "#858486"
PLAN = [[5.7, 8.9], [0.3, 8.9], [0.3, 7.5], [-5.9, 7.5], [-5.9, -8.2], [5.7, -8.2]]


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

    # East-west ridge with a pair of wide shed dormers.
    roof(
        [(-8.2, 4.31), (-0.59, 7.99), (3.96, 5.4), (8.9, 3.89)],
        -5.9,
        5.7,
        3.71,
        True,
        0.36,
    )
    roof([(-6.84, 6.1), (-0.57, 8.04), (4.95, 6.18)], -1.83, 1.96, 4.83, True, 0.13)
    for y, direction in ((-6.84, 1), (4.95, -1)):
        sash = Mesh()
        for x in (-1.08, 0.065, 1.21):
            q(sash, x - 0.51, x + 0.51, 5.04, 5.89, 0.028, TRIM, "wood")
            q(sash, x - 0.43, x + 0.43, 5.12, 5.81, 0.048, GLASS, "glass")
            q(sash, x - 0.03, x + 0.03, 5.12, 5.81, 0.07, TRIM, "wood")
        house.add(sash, at=(0, y, 0), yaw=0 if direction == 1 else math.pi)
    house.box(-5.25, -4.51, -0.52, 0.24, 7.12, 8.62, "brick", "#935037")
    house.box(-5.34, -4.42, -0.61, 0.33, 8.62, 8.77, "stone", "#aca18a")

    house.box(-5.9, 0.3, 7.5, 8.9, 3.56, 3.71, "wood", TRIM, skip="fu")

    def porch(f):
        bx(f, 0.29, 11.31, 0, 1.28, 2.85, 3.08, TRIM, "wood", skip="")
        bx(f, 0.22, 11.38, 0, 1.36, 3.08, 3.18, "#534c41", "roof_seam", skip="")
        bx(f, 5.63, 5.97, 0.48, 0.82, 2.68, 2.85, "#554c3b", "metal", skip="")
        bx(f, 5.69, 5.91, 0.54, 0.76, 2.48, 2.68, "#ffe4b0", "lit_glass", skip="")
        for x in (0.59, 4.36, 7.24, 11.01):
            bx(
                f,
                x - 0.25,
                x + 0.25,
                0.62,
                1.12,
                -0.41,
                0.86,
                "#825644",
                "brick",
                skip="",
            )
            bx(
                f,
                x - 0.29,
                x + 0.29,
                0.58,
                1.16,
                0.86,
                0.97,
                "#c5b6a1",
                "stone",
                skip="",
            )
            f.tube((x, -0.87, 0.97), (x, -0.87, 2.85), 0.26, 0.169, 4, "wood", TRIM)
        for a, c in ((0.84, 4.11), (7.49, 10.76)):
            bx(f, a, c, 0.8, 0.94, 0.81, 0.91, TRIM, "wood", skip="")
            bx(f, a, c, 0.81, 0.93, 0.15, 0.23, TRIM, "wood", skip="")
            if not lod:
                for j in range(1, 17):
                    x = a + j * (c - a) / 17
                    bx(
                        f,
                        x - 0.029,
                        x + 0.029,
                        0.84,
                        0.9,
                        0.23,
                        0.81,
                        TRIM,
                        "wood",
                        skip="",
                    )
        bx(f, 0.35, 11.25, 0.01, 1.23, -0.42, 0.045, "#8e8372", "concrete", skip="")
        bx(f, 4.69, 6.91, 1.23, 1.57, -0.42, -0.07, "#948878", "stone", skip="")

    def gable(f):
        for x in (6.12, 7.59, 9.06):
            q(f, x - 0.59, x + 0.59, 4.36, 6.05, 0.03, TRIM, "wood")
            q(f, x - 0.48, x + 0.48, 4.47, 5.94, 0.055, GLASS, "glass")
            q(f, x - 0.48, x + 0.48, 5.13, 5.21, 0.08, TRIM, "wood")

    elevation(0, 3.71, [entry(1.39), light(3.88, 1.67, 1, 2.42, (3, 1))])
    elevation(1, 3.71, [light(0.7, 0.69, 1.44)])
    elevation(2, 3.71, [light(1.42), light(3.52), light(4.94)])
    elevation(
        3,
        3.71,
        [light(x, 1.21, 0.9, 2.49, (2, 1)) for x in (1.37, 3.04, 7.59, 11.64, 13.25)],
        gable,
    )
    elevation(
        4,
        3.71,
        [
            light(2.48, 2.85, 0.79, 2.55, (4, 1)),
            entry(5.8, 1.24, 0.07),
            light(9.12, 2.85, 0.79, 2.55, (4, 1)),
        ],
        porch,
    )
    elevation(
        5,
        3.71,
        [
            light(2.65, 2.13),
            light(6.46, 1.17, 1.47),
            light(9.02, 1.17, 1.47),
            light(13.07),
            light(14.72),
        ],
        gable,
    )
    m.add(house, yaw=0.06)
