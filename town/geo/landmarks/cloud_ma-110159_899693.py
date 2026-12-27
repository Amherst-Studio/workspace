"""Hadley aisle gallery. Surveyed roof sections, designed elevations. See out/research/ma-110159_899693.md."""

import math
import os
import sys

from mesh import Mesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, wall, bx, q


NAME = "aisle_gallery"
IDS = ["ma-110159_899693"]
SIDING, PAINT = "clapboard", "#52616b"
TRIM, ACCENT, GLASS = "#e7dfcd", "#bd773d", "#2b414c"
ROOF, SLATE = "roof_asphalt", "#494c51"
PLAN = [
    [-6.8, 9.6],
    [-6.8, -9.6],
    [6.3, -9.6],
    [6.3, -1],
    [8.7, -1],
    [8.7, 2.6],
    [6.3, 2.6],
    [6.3, 9.6],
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

    roof([(-6.8, 4.24), (-0.06, 7.88), (6.3, 4.38)], -9.6, 9.6, 4.01)
    roof([(-1, 3.08), (0.16, 4.11), (2.6, 2.83)], 5.82, 8.7, 2.63, True)

    house.poly(
        [(6.3, -1, 2.63), (6.3, 2.6, 2.63), (6.3, 2.6, 4.01), (6.3, -1, 4.01)],
        SIDING,
        PAINT,
    )

    def gallery(f):
        # Tall display glazing with contrasting transoms and a bronze brow.
        for x in (2.89, 10.21):
            bx(f, x - 2.18, x + 2.18, 0, 0.14, 0.31, 0.46, ACCENT, "metal")
            bx(f, x - 2.13, x + 2.13, -0.13, 0.06, 2.51, 2.61, TRIM, "wood")
            for u in (-1.92, 1.92):
                bx(f, x + u - 0.066, x + u + 0.066, 0, 0.14, 0.46, 3.23, TRIM, "wood")
        bx(f, 5.07, 8.03, 0, 1.09, 2.73, 2.87, ACCENT, "metal", skip="")
        for x in (5.3, 7.8):
            f.tube(
                (x, -0.99, 2.83),
                (x, -0.04, 3.64),
                0.028,
                n=8,
                slot="metal",
                color="#353536",
            )
        bx(f, 0, 13.1, 0, 0.115, 3.59, 3.73, TRIM, "wood")
        for x in (5.1, 6.55, 8):
            q(f, x - 0.62, x + 0.62, 4.29, 5.85, 0.03, TRIM, "wood")
            q(f, x - 0.52, x + 0.52, 4.39, 5.75, 0.045, GLASS, "glass")
            q(f, x - 0.52, x + 0.52, 5.31, 5.38, 0.06, TRIM, "wood")

    elevation(
        0,
        4.01,
        [light(x, 1.42, 1.51, 2.89, (1, 0)) for x in (1.83, 4.44, 8.93, 11.6, 16.47)],
    )
    elevation(
        1,
        4.01,
        [light(x, 4.12, 0.49, 3.16, (3, 0)) for x in (2.89, 10.21)]
        + [entry(6.55, 2.13)],
        gallery,
    )
    elevation(
        2, 4.01, [light(2.67, 3.18, 0.59, 3.03, (2, 0)), light(6.6, 1.36, 1.05, 2.85)]
    )
    elevation(3, 2.63, [light(1.2, 1.02)])
    elevation(4, 2.63, [entry(1.42), light(2.84, 0.72, 1.24)])
    elevation(5, 2.63, [light(1.16, 0.91, 1.21)])
    elevation(6, 4.01, [light(1.6), light(3.43), light(5.23)])

    def receiving(f):
        q(f, 5.5, 7.5, 4.8, 5.84, 0.03, TRIM, "wood")
        for i in range(7):
            q(f, 5.61, 7.39, 4.9 + i * 0.12, 4.98 + i * 0.12, 0.05, PAINT, "metal")
        for x in (0.94, 4.16):
            bx(f, x - 0.08, x + 0.08, 0, 0.19, 0.07, 0.85, "#393b3b", "metal")
        bx(f, 6.1, 7.3, 0, 0.18, 1.51, 2.43, "#34383b", "metal")
        for j in range(7):
            bx(
                f,
                6.15,
                7.25,
                0.18,
                0.24,
                1.58 + j * 0.114,
                1.63 + j * 0.114,
                "#8f9491",
                "metal",
            )

    elevation(
        7, 4.01, [entry(2.55, 2.33), light(9.95, 3.15, 1.55, 2.73, (3, 0))], receiving
    )
    m.add(house, yaw=0.062)
