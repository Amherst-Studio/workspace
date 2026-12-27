"""Red seam workshop with shallow service shed. Survey planes and designed elevations documented in out/research/ma-111480_899964.md."""

NAME = "cloud_ma_111480_899964"
IDS = ["ma-111480_899964"]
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
        "board_batten",
        "#95493b",
        "#eedaba",
        "#545855",
        0.7,
        0.1883,
    )
    roof(
        "x",
        -3.18,
        8.99,
        [(-5.21, 4.04), (-0.28, 7.03), (4.92, 3.92)],
        3.77,
        "#a43427",
        "roof_seam",
    )
    roof(
        "x", -9.74, -3.18, [(-1.22, 2.69), (1.62, 3.82), (4.91, 2.69)], 2.51, "#787672"
    )
    roof(
        "x", -7.59, -3.18, [(-5.18, 1.74), (-1.22, 2.68)], 1.62, "#888884", "roof_seam"
    )
    side(0, 2.51, [(1, 0.81, 1.14, 0.82, 1)])
    side(1, 1.62, [(2, 1.44, 0.81, 0.52, 3)])
    side(
        2,
        1.62,
        [(1.96, 2.63, 0.74, 0.59, 4)]
        + [(t, 1.96, 0.18, 1.28, 3) for t in (6.3, 9.7, 13.1)],
    )
    side(3, 3.77, [(2.41, 2.9, 0.1, 2.85, "G"), (7, 2.25, 1.41, 1.42, 4)])
    side(
        4,
        2.51,
        [
            (2.31, 3.42, 0.09, 2.22, "G"),
            (6.31, 3.42, 0.09, 2.22, "G"),
            (10.24, 3.15, 0.09, 2.22, "G"),
            (13.85, 1, 0.14, 2.01, "D"),
            (16.88, 1.88, 1.03, 1.06, 3),
        ],
    )
    side(5, 2.51, [(2, 1.35, 1.05, 1, 2), (4.37, 1.35, 1.05, 1, 2)])
    house.box(-3.16, -3.02, -5.1, 4.8, 1.63, 3.81, siding, wall)
    house.box(-7.49, -3.13, -1.19, -1.07, 1.61, 2.52, siding, wall)
    for x in (-1.3, 2.1, 5.5):
        house.box(x - 1.08, x + 1.08, -5.19, -5.08, 2.24, 3.2, "wood", trim)
        for dx in (-0.52, 0, 0.52):
            house.box(
                x + dx - 0.03, x + dx + 0.03, -5.24, -5.2, 2.3, 3.13, "wood", trim
            )
    house.box(-3.18, 8.94, -5.11, -4.95, 1.61, 3.79, siding, wall)
    house.box(-3.18, 8.94, 4.68, 4.85, 2.5, 3.82, siding, wall)
    for x in (-1.3, 2.1, 5.5):
        house.box(x - 1, x + 1, -5.22, -5.1, 2.32, 3.12, "glass", "#3d5157")
    house.box(-3.2, 9, -0.4, -0.16, 6.98, 7.11, "metal", "#ede1cc")
    for x in (-2.95, 0.67, 4.67, 8.65):
        house.box(x - 0.082, x + 0.082, 4.88, 5.06, -0.32, 3.88, "wood", trim)
    for z in (4.35, 4.52, 4.69, 4.86, 5.03):
        house.box(9, 9.15, -1.12, 0.55, z, z + 0.113, "wood", trim)
    m.add(house, yaw=yaw)
