"""Cape with forward cross gable and low side garage. Survey planes and designed elevations documented in out/research/ma-111349_899970.md."""

NAME = "cloud_ma_111349_899970"
IDS = ["ma-111349_899970"]
from math import atan2, hypot, pi
from mesh import Mesh


def build(b, lod, m, pieces):
    house = Mesh()

    def roof(axis, start, end, profile, base, colour, slot="roof_asphalt"):
        # Profile stations run across the ridge. Close both rakes to wall plate.
        def pt(u, v, h):
            return (u, v, h) if axis == "x" else (v, u, h)

        floor = [
            pt(start, profile[0][0], base),
            pt(end, profile[0][0], base),
            pt(end, profile[-1][0], base),
            pt(start, profile[-1][0], base),
        ]
        house.poly(floor[::-1] if axis == "x" else floor, "wood", trim)
        for (a, z), (c, h) in zip(profile, profile[1:]):
            top = [pt(start, a, z), pt(end, a, z), pt(end, c, h), pt(start, c, h)]
            if axis == "y":
                top.reverse()
            house.poly(top, slot, colour)
            for u, rev in [(start, axis == "y"), (end, axis == "x")]:
                face = [pt(u, a, base), pt(u, a, z), pt(u, c, h), pt(u, c, base)]
                house.poly(face[::-1] if rev else face, siding, wall)
        for (v, h), rev in [(profile[0], axis == "y"), (profile[-1], axis == "x")]:
            face = [
                pt(start, v, base),
                pt(end, v, base),
                pt(end, v, h),
                pt(start, v, h),
            ]
            house.poly(face[::-1] if rev else face, siding, wall)
        if not lod:
            for u in (start, end):
                for (a, z), (c, h) in zip(profile, profile[1:]):
                    house.tube(
                        pt(u, a, z),
                        pt(u, c, h),
                        0.073,
                        n=6,
                        caps=False,
                        slot="paint",
                        color=trim,
                    )
            for v, h in profile:
                house.tube(
                    pt(start, v, h),
                    pt(end, v, h),
                    0.067,
                    n=6,
                    caps=False,
                    slot="metal",
                    color=colour,
                )

    def side(index, height, openings, finish=None):
        # Bay centres measured along the survey edge, counterclockwise.
        ring = b["ring"]
        x, y = ring[index]
        X, Y = ring[(index + 1) % len(ring)]
        length = hypot(X - x, Y - y)
        q = Mesh()

        def panel(l, r, d, bottom, top, mat, col):
            if r - l > 0.001 and top - bottom > 0.001:
                q.poly(
                    [(l, d, bottom), (r, d, bottom), (r, d, top), (l, d, top)], mat, col
                )

        skin = finish or (siding, wall)
        panel(0, length, 0, -1.25, 0.04, "concrete", "#928c80")
        cuts = {0.04, height}
        for t, w, z, h, kind in openings:
            cuts.update([z, z + h])
            assert t > w / 2 and t + w / 2 < length and z + h < height, (
                index,
                t,
                length,
                z + h,
            )
        for low, high in zip(sorted(cuts), sorted(cuts)[1:]):
            cursor = 0
            for t, w, z, h, kind in sorted(openings):
                if z < (low + high) / 2 < z + h:
                    panel(cursor, t - w / 2, 0, low, high, *skin)
                    cursor = t + w / 2
            panel(cursor, length, 0, low, high, *skin)
        for t, w, z, h, kind in openings:
            l, r = t - w / 2, t + w / 2
            door = kind == "D"
            garage = kind == "G"
            panel(
                l,
                r,
                0.095,
                z,
                z + h,
                "wood" if door else "metal_panel" if garage else "glass",
                accent if door or garage else "#405663",
            )
            if lod:
                continue
            for a in [l, r]:
                q.box(a - 0.048, a + 0.048, -0.058, 0.11, z, z + h, "paint", trim)
            q.box(l - 0.09, r + 0.09, -0.085, 0.12, z + h, z + h + 0.09, "paint", trim)
            q.box(l - 0.075, r + 0.075, -0.145, 0.13, z - 0.075, z, "stone", trim)
            if door:
                q.box(
                    l + 0.11,
                    r - 0.11,
                    0.043,
                    0.08,
                    z + 0.98,
                    z + h - 0.15,
                    "glass",
                    "#374958",
                )
                q.box(
                    l + 0.14, r - 0.14, 0.056, 0.085, z + 0.16, z + 0.78, "wood", accent
                )
                q.box(
                    r - 0.17,
                    r - 0.13,
                    -0.036,
                    0.10,
                    z + 0.83,
                    z + 0.96,
                    "metal",
                    "#c59852",
                )
                q.box(
                    l - 0.16,
                    r + 0.16,
                    -0.59,
                    -0.01,
                    -0.32,
                    z - 0.08,
                    "concrete",
                    "#aca394",
                )
                q.box(
                    l - 0.13,
                    l + 0.13,
                    -0.17,
                    -0.01,
                    z + h + 0.13,
                    z + h + 0.32,
                    "metal",
                    "#373b39",
                )
                q.box(
                    l - 0.08,
                    l + 0.08,
                    -0.19,
                    -0.16,
                    z + h + 0.14,
                    z + h + 0.26,
                    "lit_glass",
                    "#ffe1aa",
                )
            elif garage:
                for j in range(1, 8):
                    a = z + h * j / 8
                    q.box(
                        l + 0.05,
                        r - 0.05,
                        0.06,
                        0.103,
                        a,
                        a + 0.025,
                        "metal",
                        "#594d41",
                    )
                for j in range(4):
                    panel(
                        l + w * (j + 0.12) / 4,
                        l + w * (j + 0.88) / 4,
                        0.05,
                        z + 0.765 * h,
                        z + 0.86 * h,
                        "glass",
                        "#243741",
                    )
            else:
                for j in range(1, kind):
                    a = l + j * w / kind
                    q.box(a - 0.024, a + 0.024, -0.016, 0.10, z, z + h, "paint", trim)
                a = z + h * split
                q.box(l + 0.048, r - 0.048, -0.028, 0.09, a, a + 0.04, "paint", trim)
        if not lod:
            if height > 2.6:
                q.box(
                    0.015,
                    length - 0.015,
                    -0.09,
                    -0.01,
                    height - 0.125,
                    height,
                    "paint",
                    trim,
                )
            if length > 2:
                q.box(0.025, 0.105, -0.042, -0.006, 0.05, height - 0.15, "paint", trim)
        m.add(q, (x, y, 0), atan2(Y - y, X - x))

    siding, wall, trim, accent, split, yaw = (
        "wall_shingle",
        "#948474",
        "#ebe1c9",
        "#345575",
        0.54,
        0.518,
    )
    roof("x", -2.43, 7.47, [(-4.11, 3.55), (0.85, 7.51), (5.88, 3.37)], 3.19, "#55575a")
    roof(
        "y",
        2.51,
        7.1,
        [(-0.19, 3.25), (3.05, 6.38), (5.88, 3.25), (7.46, 3.21)],
        3.05,
        "#5d6064",
    )
    roof(
        "y",
        -6.67,
        0.67,
        [(-9.08, 2.5), (-6.85, 4.39), (-4.8, 2.84), (-2.04, 2.46)],
        2.31,
        "#666568",
    )
    roof("x", -6.42, -2.08, [(-3.4, 2.97), (-1.29, 4.08), (0.65, 3.21)], 2.4, "#64636a")
    side(
        2,
        3.05,
        [
            (1.3, 1.22, 1.06, 1.5, 2),
            (3.78, 1.02, 0.51, 2.08, "D"),
            (6.07, 1.71, 1.06, 1.5, 3),
        ],
    )
    side(3, 3.19, [])
    side(4, 3.19, [(1.01, 1.08, 1.19, 1.31, 2)])
    side(5, 3.19, [(2.58, 1.35, 1.04, 1.49, 2)])
    side(
        6,
        2.31,
        [(1.44, 0.93, 0.39, 1.86, "D"), (4.66, 2.85, 0.21, 1.96, "G")],
        ("clapboard", "#887964"),
    )
    side(7, 2.31, [(1.86, 1.16, 1, 0.91, 2), (4.96, 1.16, 1, 0.91, 2)])
    side(8, 2.31, [(2.11, 1.45, 1.11, 0.85, 2), (5.39, 1.05, 1.11, 0.85, 2)])
    side(9, 2.31, [(1.33, 0.78, 1.23, 0.68, 1)])
    side(
        0,
        3.19,
        [
            (1.5, 0.95, 0.11, 2.12, "D"),
            (3.97, 2.29, 1, 1.39, 3),
            (7.4, 1.43, 1, 1.39, 2),
        ],
    )
    side(
        1,
        3.05,
        [
            (1.62, 1.04, 1.08, 1.48, 2),
            (4.66, 1.04, 1.08, 1.48, 2),
            (8.38, 1.71, 1.08, 1.48, 3),
        ],
    )
    # Paired upper sash in front gable, single in east attic.
    for x in (2.45, 3.65):
        house.box(x - 0.49, x + 0.49, 7.09, 7.2, 3.51, 4.94, "wood", trim)
        house.box(x - 0.4, x + 0.4, 7.2, 7.23, 3.6, 4.85, "glass", "#354558")
        house.box(x - 0.44, x + 0.44, 7.23, 7.26, 4.19, 4.24, "wood", trim)
    house.box(7.45, 7.55, 0.14, 1.62, 4.21, 5.81, "wood", trim)
    house.box(7.54, 7.58, 0.23, 1.53, 4.3, 5.72, "glass", "#354558")
    house.box(7.58, 7.62, 0.23, 1.53, 4.99, 5.04, "paint", trim)
    house.box(2.66, 4.59, 7.05, 7.86, -0.29, 0.42, "brick", "#965848")
    house.box(2.49, 4.76, 7.85, 8.17, -0.31, 0.23, "brick", "#965848")
    house.box(2.49, 4.76, 7.11, 7.87, 2.883, 2.991, "wood", trim)
    house.box(-0.82, -0.13, -0.2, 0.62, 6.24, 8.17, "brick", "#884636")
    m.add(house, yaw=yaw)
