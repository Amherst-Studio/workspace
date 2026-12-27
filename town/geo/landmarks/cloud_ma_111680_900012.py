"""Two-storey Colonial with clipped south slopes. Survey planes and designed elevations documented in out/research/ma-111680_900012.md."""

NAME = "cloud_ma_111680_900012"
IDS = ["ma-111680_900012"]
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
        "#c4b598",
        "#f7efdb",
        "#573330",
        0.49,
        0.0796,
    )
    # Hip planes close on a long ridge with a short flat nose.
    a = (-6.56, -7.6, 6.1)
    c = (4.12, -7.6, 6.1)
    d = (4.12, 7.84, 6.1)
    e = (-6.56, 7.84, 6.1)
    f = (-1.82, -3.12, 8.15)
    g = (-1.82, 7.84, 8.15)
    for face in ((a, c, f), (c, d, g, f), (e, a, f, g)):
        house.poly(face, "roof_asphalt", "#605f61")
    house.poly([d, e, g], siding, wall)
    house.box(4.09, 5.84, -7.61, 6.11, 6.03, 6.24, "roof_membrane", "#625f59")
    house.box(4.08, 4.39, 6.09, 7.85, 6.02, 6.21, "metal", "#655f5c")
    house.poly([e, d, c, a], "wood", trim)
    for u, v in ((a, f), (c, f), (f, g), (d, g), (e, g)):
        house.tube(u, v, 0.079, n=7, caps=False, slot="roof_asphalt", color="#555457")
    house.box(-1.7, -1.02, -1.6, -0.87, 7.06, 8.73, "brick", "#93583f")
    house.box(-1.77, -0.95, -1.67, -0.8, 8.73, 8.85, "stone", "#aca294")
    upper = [(x, 1.03, 3.97, 1.61, 2) for x in (1.31, 3.26, 5.58, 7.9, 9.85)]
    side(
        1,
        6.1,
        upper
        + [(x, 1.03, 1.01, 1.66, 2) for x in (1.31, 3.26, 7.9, 9.85)]
        + [(5.58, 1.07, 0.4, 2.19, "D")],
    )
    side(
        0,
        6.1,
        [(x, 1.12, z, 1.5, 2) for x in (2, 5.4, 9.8, 13.3) for z in (1.17, 4.03)],
    )
    side(
        2,
        6.1,
        [(x, 1.03, z, 1.57, 2) for x in (1.84, 5.62, 11.71) for z in (1.12, 3.96)]
        + [(8.68, 0.87, 4.56, 0.96, 2), (8.68, 1, 0.14, 2.12, "D")],
    )
    side(3, 6.1, [(0.71, 0.62, 4.02, 1.5, 1)])
    side(4, 6.1, [(0.87, 0.64, 1.6, 0.94, 1)])
    side(
        5,
        6.1,
        [(x, 1.22, z, 1.41, 2) for x in (1.56, 4.36, 8.27) for z in (1.45, 4.12)]
        + [(6.31, 0.77, 4.48, 0.96, 1)],
    )
    house.box(-1.32, 1.49, -8.78, -7.36, 2.99, 3.19, "paint", trim)
    house.box(-1.42, 1.59, -8.85, -7.39, 3.19, 3.28, "metal", "#554f48")
    house.box(-1.29, 1.46, -8.81, -7.46, -0.4, 0.31, "stone", "#a79a8a")
    house.box(-1.13, 1.28, -9.16, -8.8, -0.33, 0.16, "stone", "#a79a8a")
    for x in (-1.05, 1.22):
        house.tube(
            (x, -8.58, 0.31), (x, -8.58, 3), 0.119, 0.096, n=10, slot="wood", color=trim
        )
        house.box(x - 0.16, x + 0.16, -8.74, -8.42, 0.32, 0.56, "paint", trim)
        house.box(x - 0.15, x + 0.15, -8.73, -8.43, 2.82, 2.98, "paint", trim)
    for x in (-4.19, -2.24, 2.4, 4.35):
        for dx in (-0.76, 0.76):
            for z in (1.01, 3.97):
                house.box(
                    x + dx - 0.163,
                    x + dx + 0.163,
                    -7.59,
                    -7.515,
                    z,
                    z + 1.61,
                    "wood",
                    "#374c44",
                )
    m.add(house, yaw=yaw)
