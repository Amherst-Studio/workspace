"""Bend cottage, East Street Commons. Surveyed roof sections in a rotated frame.
Designed openings, siding, garage and porch details. See the site research note."""

NAME = "cloud_ma-111207_900086"
IDS = ["ma-111207_900086"]
SIDING, GABLE, DOOR, SHINGLE = ("#557686", "#466478", "#a55231", "#756b60")
LEVEL = 0.06
import math
from mesh import Mesh

TRIM = "#f4eddb"
GLASS = "#354956"


def build(b, lod, m, pieces):
    house = Mesh()

    def roof(axis, start, end, *profile):
        # The profile is a measured section normal to the ridge.
        span = Mesh()
        if axis == "Y":
            start, end = -end, -start
        span.extrude(
            [
                (profile[0][0], 3.08),
                *[(u, h - 0.22) for u, h in profile],
                (profile[-1][0], 3.08),
            ],
            start,
            end,
            "wall_shingle",
            GABLE,
        )
        for (u, h), (v, k) in zip(profile, profile[1:]):
            for top, depth, over, slot, color in [
                (0, 0.06, 0.34, "roof_asphalt", SHINGLE),
                (-0.06, 0.16, 0.29, "wood", TRIM),
            ]:
                if lod and top:
                    continue
                span.extrude(
                    [
                        (u, h + top - depth),
                        (v, k + top - depth),
                        (v, k + top),
                        (u, h + top),
                    ],
                    start - over,
                    end + over,
                    slot,
                    color,
                )
        span.f = [f for f in span.f if not all(span.v[j][2] == 3.08 for j in f[0])]
        house.add(span, yaw=-math.pi / 2 if axis == "Y" else 0)

    def elevation(side, plane, start, end, *bays):
        # Stations along the site axes. Recess glazing behind the casing.
        wall = Mesh()
        flip = side in "NW"
        sign = -1 if flip else 1
        lo, hi = sorted((start * sign, end * sign))

        def block(a, b, z, h, d=0.09, color=TRIM, slot="wood", back=0):
            skip = "b"
            if z in (0.225, 3.00):
                skip = "bud"
            if lod or slot in ("glass", "concrete", "clapboard"):
                skip = "blrud"
            wall.box(a, b, -d, back, z, h, slot, color, skip)

        def base(l, r):
            block(l, r, -1.2, 0.17, 0, "#948c7d", "concrete", 0.17)
            if not lod:
                block(l + 0.06, r - 0.06, 0.125, 0.22, 0.05)

        plinth = lo
        if not lod:
            for x in (lo, hi - 0.105):
                block(x, x + 0.105, 0.225, 2.99, 0.042)

            block(lo + 0.012, hi - 0.012, 3.00, 3.115, 0.06)
        last = lo
        for station, kind in sorted(bays, key=lambda p: sign * p[0]):
            x = station * sign
            w, z, h = {
                "pair": (1.72, 0.78, 2.38),
                "sash": (0.88, 0.76, 2.38),
                "wide": (2.55, 0.61, 2.42),
                "high": (0.78, 1.56, 2.36),
                "entry": (1.02, LEVEL, LEVEL + 2.17),
                "patio": (1.92, 0.13, 2.35),
                "bay": (2.72, LEVEL, LEVEL + 2.4),
                "loft": (1.26, 4.53, 5.62),
            }[kind]
            a, c = x - w / 2, x + w / 2
            if kind != "loft":
                assert a > last and c < hi, (side, plane, station, last)
                for l, r, s, t in [
                    (last, a, 0.17, 3.08),
                    (a, c, 0.17, z),
                    (a, c, h, 3.08),
                ]:
                    if t > s:
                        block(l, r, s, t, 0, SIDING, "clapboard", 0.16)
                if z < 0.17:
                    base(plinth, a)
                    block(a, c, -1.2, z - 0.07, 0, "#948c7d", "concrete", 0.17)
                    plinth = c
                last = c
            inset = 0.035 if kind == "loft" else -0.075
            if lod or kind == "loft":
                block(
                    a - 0.06, c + 0.06, z - 0.05, h + 0.085, 0.025, TRIM, "wood", 0.125
                )

            depth = 0.055 if lod or kind == "loft" else inset
            block(
                a,
                c,
                z,
                h,
                depth,
                DOOR if kind == "entry" else "#d6cbb6" if kind == "bay" else GLASS,
                "wood" if kind in ("entry", "bay") else "glass",
                0.11,
            )
            if lod:
                continue
            for j in (a, c):
                block(j - 0.046, j + 0.046, z + 0.006, h - 0.006, 0.082, back=0.1)
            block(a - 0.09, c + 0.09, h, h + 0.11, 0.105, back=0.1)
            block(
                a - 0.09,
                c + 0.09,
                z - 0.07,
                z,
                0.155,
                TRIM if z > 0.3 else "#aaa499",
                back=0.1,
            )
            if kind == "bay":
                for i in range(4):
                    l = a + 0.12 + i * 0.64
                    block(l, l + 0.55, h - 0.52, h - 0.16, 0.002, GLASS, "glass", 0.08)
                    for j in range(3):
                        block(
                            l,
                            l + 0.55,
                            z + 0.1 + j * 0.56,
                            z + 0.58 + j * 0.56,
                            -0.04,
                            "#efe5d2",
                            back=0.08,
                        )
            elif kind == "entry":
                block(
                    a + 0.14, c - 0.14, h - 1.1, h - 0.16, -0.04, GLASS, "glass", 0.08
                )
                for j in (a + 0.14, x + 0.035):
                    block(j, j + 0.3, z + 0.14, z + 0.86, -0.045, DOOR, back=0.08)
                for j in (x - 0.15, x + 0.15):
                    block(
                        j - 0.018, j + 0.018, h - 1.1, h - 0.16, -0.02, DOOR, back=0.045
                    )
                block(a + 0.12, c - 0.12, h - 0.62, h - 0.58, -0.015, DOOR, back=0.045)
                block(
                    c - 0.16,
                    c - 0.1,
                    z + 0.88,
                    z + 1.15,
                    0.01,
                    "#423932",
                    "metal",
                    0.08,
                )
                block(c - 0.28, c - 0.1, z + 0.96, z + 1, 0.074, "#b79a64", "metal")
                block(a - 0.37, a - 0.23, 1.55, 1.94, 0.14, "#413e37", "metal")
                block(a - 0.39, a - 0.21, 1.62, 1.85, 0.19, "#ffdfac", "lit_glass")
                block(x - 0.81, x + 0.81, -0.56, z - 0.03, 1.09, "#afa697", "concrete")
                block(a - 0.41, a - 0.19, 1.85, 1.91, 0.23, "#453e38", "metal")
                block(a - 0.41, a - 0.19, 1.56, 1.62, 0.23, "#453e38", "metal")
            else:
                count = {"wide": 3, "pair": 2, "patio": 2, "loft": 2}.get(kind, 1)
                for j in range(1, count):
                    u = a + w * j / count
                    block(u - 0.04, u + 0.04, z, h, 0.069, back=0.08)
                if kind != "patio":
                    block(a, c, h - 0.57, h - 0.52, 0.073, back=0.08)
                    for j in range(count):
                        u = a + w * (j + 0.5) / count
                        block(u - 0.014, u + 0.014, h - 0.52, h, 0.061, back=0.08)
            if kind == "patio":
                block(a - 0.15, c + 0.15, -0.62, 0.075, 0.88, "#aea79d", "concrete")
        base(plinth, hi)
        block(last, hi, 0.17, 3.08, 0, SIDING, "clapboard", 0.16)
        house.add(
            wall,
            (0, plane, 0) if side in "NS" else (plane, 0, 0),
            math.radians(dict(S=0, N=180, E=90, W=-90)[side]),
        )

    def gallery(side, line, *posts):
        beam = Mesh()
        beam.box(
            posts[0] - 0.12, posts[-1] + 0.12, -0.11, 0.11, 2.78, 3.23, "wood", TRIM
        )
        for x in posts:
            beam.box(x - 0.095, x + 0.095, -0.095, 0.095, -0.52, 2.8, "wood", TRIM)
            if not lod:
                for z, h, w in [
                    (-0.5, 0.26, 0.14),
                    (0.26, 0.34, 0.16),
                    (2.59, 2.79, 0.14),
                ]:
                    beam.box(x - w, x + w, -w, w, z, h, "wood", TRIM)
        house.add(
            beam,
            (0, line, 0) if side in "NS" else (line, 0, 0),
            0 if side in "NS" else math.pi / 2,
        )

    roof("X", -8.25, 11.1, (-3.55, 3.45), (0.55, 7.56), (4.65, 3.45))
    roof("Y", -7.8, 7.75, (-6.65, 3.42), (-2.54, 6.88), (1.6, 3.42))
    roof("X", -10.35, -8.1, (-3.2, 3.46), (0.7, 4.72), (5, 3.42))
    roof("X", -0.8, 5.8, (-7.9, 3.51), (-1.6, 5.85))
    roof("Y", -10, -6.4, (-3.6, 3.42), (-1.12, 5.7), (1.38, 3.42))
    roof("X", -2.9, 1.65, (5, 6.04), (9.2, 3.45))
    elevation(
        "W",
        -8.25,
        -3,
        4.45,
        (-1.7, "pair"),
        (0.68, "entry"),
        (2.83, "sash"),
        (0.55, "loft"),
    )
    gallery("W", -10, -2.72, -0.46, 2, 4.23)
    elevation("N", 4.45, -8.25, -6.32, (-7.32, "high"))
    elevation("W", -6.32, 4.45, 7.75, (6, "pair"))
    elevation(
        "N",
        7.75,
        -6.32,
        1.35,
        (-4.77, "sash"),
        (-2.54, "loft"),
        (-2.54, "pair"),
        (-0.45, "sash"),
    )
    gallery("N", 8.96, -2.62, 1.36)
    elevation("E", 1.35, 4.45, 7.75, (6.3, "high"))
    elevation("N", 4.45, 1.35, 11.1, (3.1, "sash"), (5.8, "bay"), (9.12, "bay"))
    elevation("E", 11.1, -3, 4.45, (0.55, "loft"), (-1.3, "pair"), (2.48, "pair"))
    elevation("S", -3, 5.65, 11.1, (8, "high"))
    elevation("E", 5.65, -7.55, -3, (-5.24, "wide"))
    elevation("S", -7.55, 1.2, 5.65, (3.15, "patio"))
    elevation("E", 1.2, -10, -7.55, (-8.72, "sash"))
    elevation("S", -10, -3.35, 1.2, (-1.08, "wide"))
    elevation("W", -3.35, -10, -7.55, (-8.9, "sash"))
    elevation("S", -7.55, -6.32, -3.35, (-4.8, "pair"))
    elevation("W", -6.32, -7.55, -3, (-5.24, "pair"))
    elevation("S", -3, -8.25, -6.32, (-7.3, "sash"))
    # Raised porch slab and return to grade.
    house.box(-10.25, -8.24, -2.98, 4.4, -0.61, LEVEL - 0.045, "concrete", "#b4ab9b")
    m.add(house, yaw=math.radians(-32))
