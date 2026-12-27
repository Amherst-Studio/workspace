"""Small office with projecting parking lobby. Survey planes and designed elevations documented in out/research/ma-111652_900156.md."""

NAME = "cloud_ma_111652_900156"
IDS = ["ma-111652_900156"]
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
        "brick",
        "#a66c54",
        "#e8dfc9",
        "#275659",
        0.76,
        0.5269,
    )
    roof("x", -5.14, 5.48, [(-5.56, 3.64), (0.1, 5.91), (5.42, 3.21)], 3.06, "#43454a")
    roof("y", 1.68, 5.55, [(-0.61, 3.59), (1.55, 5.27), (3.8, 3.57)], 3.13, "#47484b")
    for x, y in [(5.15, -5.24), (-4.85, 5.12)]:
        house.box(
            x - 0.09, x + 0.09, y - 0.09, y + 0.09, -0.22, 3.06, "metal", "#305553"
        )
    house.box(-2.16, 1.34, -6.4, -5.47, 3.04, 3.41, "metal", "#365758")
    side(2, 3.06, [(2.12, 3.05, 0.65, 1.95, 4), (6.02, 3.05, 0.65, 1.95, 4)])
    side(
        1,
        3.06,
        [
            (1.6, 1.12, 0.92, 1.62, 1),
            (3.13, 1.12, 0.92, 1.62, 1),
            (6.8, 2.48, 0.92, 1.62, 3),
        ],
    )
    side(0, 3.06, [(2, 1, 0.22, 2.15, "D")])
    side(3, 3.06, [])
    side(4, 3.06, [])
    side(
        5,
        3.06,
        [(1.6, 1.8, 1.58, 0.87, 3), (4.1, 1.8, 1.58, 0.87, 3), (8, 1.2, 0.9, 1.64, 2)],
    )
    side(6, 3.06, [(1.5, 2, 0.75, 1.85, 3)])
    side(7, 3.06, [])
    side(
        8,
        3.06,
        [
            (0.61, 0.69, 0.28, 2.13, 1),
            (1.72, 1.1, 0.19, 2.22, "D"),
            (2.82, 0.69, 0.28, 2.13, 1),
        ],
        ("metal_panel", "#557572"),
    )
    side(9, 3.06, [(1.3, 1.68, 0.8, 1.62, 2)])
    house.box(-2.41, 1.57, -7.23, -6.26, 2.8, 2.99, "metal", "#346260")
    for x in (-2.05, 1.21):
        house.box(x - 0.065, x + 0.065, -7.1, -6.97, -0.3, 2.8, "metal", "#305553")
    m.add(house, yaw=yaw)
