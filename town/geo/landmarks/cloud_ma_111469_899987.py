"""Steep yard house and lower west lean-to. Survey planes and designed elevations documented in out/research/ma-111469_899987.md."""

NAME = "cloud_ma_111469_899987"
IDS = ["ma-111469_899987"]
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
                    height - 0.14,
                    height,
                    "paint",
                    trim,
                )
            if length > 2:
                q.box(0.025, 0.105, -0.042, -0.006, 0.05, height - 0.15, "paint", trim)
        m.add(q, (x, y, 0), atan2(Y - y, X - x))

    siding, wall, trim, accent, split, yaw = (
        "clapboard",
        "#ddd0b6",
        "#f9eed6",
        "#385a53",
        0.5,
        0.0563,
    )
    roof("y", -0.12, 8.49, [(-3.46, 3.41), (1.25, 6.57), (5.18, 3.34)], 3.16, "#716e69")
    roof(
        "y",
        -6.47,
        -0.12,
        [(-3.88, 5.94), (-1.18, 6.28), (0.05, 6.68), (2.28, 9.04), (5.19, 6.55)],
        5.76,
        "#514f50",
    )
    roof(
        "x", -7.56, -0.04, [(-7.8, 3.03), (-5.8, 4.32), (-2.62, 3.57)], 2.86, "#767577"
    )
    house.box(-3.85, -1.12, -6.45, -0.16, 3.56, 5.79, siding, wall)
    house.box(-1.13, -0.05, -6.43, -2.74, 3.24, 5.81, siding, wall)
    for y in (-4.82, -1.67):
        house.box(-3.93, -3.84, y - 0.49, y + 0.49, 4.32, 5.44, "glass", "#424e52")
    # Raised west dormer
    roof("y", 1.67, 6.4, [(-2.35, 5.45), (0.75, 6.32)], 4.16, "#686566")
    house.box(-2.44, -2.33, 2.03, 6.05, 4.31, 5.33, "glass", "#425261")
    for y in (2.03, 3, 3.55, 4.52, 5.07, 6.05):
        house.box(-2.48, -2.31, y - 0.05, y + 0.05, 4.27, 5.38, "wood", trim)
    side(
        9,
        3.16,
        [
            (1.49, 1.06, 0.94, 1.54, 2),
            (3.72, 0.98, 0.14, 2.12, "D"),
            (6.34, 2.07, 0.94, 1.54, 4),
        ],
    )
    side(0, 3.16, [(2, 1.24, 1.09, 1.39, 2), (5.9, 1.24, 1.09, 1.39, 2)])
    side(1, 3.16, [(1.12, 0.83, 1.47, 0.91, 2)])
    side(2, 5.76, [(1.68, 1, 1.05, 1.47, 2), (1.68, 0.96, 4.04, 1.45, 2)])
    side(3, 2.86, [(1.49, 1.1, 1.09, 1.21, 2), (4.5, 1.04, 0.23, 2.1, "D")])
    side(4, 2.86, [(2.5, 2.1, 1.29, 0.99, 3)])
    side(
        5,
        2.86,
        [(1.53, 1, 0.97, 1.29, 2), (3.58, 1, 0.97, 1.29, 2), (5.62, 1, 0.97, 1.29, 2)],
    )
    side(6, 2.86, [])
    side(7, 5.76, [(t, 1.16, z, 1.44, 2) for t in (1.22, 3.91) for z in (0.97, 3.96)])
    side(8, 3.16, [(t, 1.03, 0.99, 1.46, 2) for t in (1.42, 4.4, 7.45, 10.5, 13)])
    # Upper return over the continuous east elevation
    house.box(-1.11, 5.09, -0.26, -0.115, 3.17, 5.78, siding, wall)
    for z in (4.1, 4.26, 4.42, 4.58):
        house.box(0.14, 1.51, 8.5, 8.61, z, z + 0.12, "wood", trim)
    for x in (1.68, 2.85):
        house.box(x - 0.49, x + 0.49, -6.56, -6.45, 6.16, 7.42, "wood", trim)
        house.box(x - 0.41, x + 0.41, -6.59, -6.55, 6.24, 7.34, "glass", "#394953")
        house.box(x - 0.43, x + 0.43, -6.61, -6.58, 6.76, 6.81, "paint", trim)
    house.box(4.97, 5.12, -6.39, -0.12, 3.15, 5.96, siding, wall)
    for y in (-5, -2.02):
        house.box(5.12, 5.24, y - 0.63, y + 0.63, 3.85, 5.48, "paint", trim)
        house.box(5.24, 5.26, y - 0.54, y + 0.54, 3.95, 5.38, "glass", "#465867")
        house.box(5.26, 5.29, y - 0.57, y + 0.57, 4.65, 4.7, "wood", trim)
    house.box(-0.46, 2.18, 8.42, 9.58, 2.71, 2.88, "metal", "#566763")
    for x in (-0.28, 2):
        house.box(x - 0.07, x + 0.07, 9.31, 9.45, -0.2, 2.71, "wood", trim)
    m.add(house, yaw=yaw)
