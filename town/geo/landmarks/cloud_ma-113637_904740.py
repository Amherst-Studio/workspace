from math import pi

from mesh import Mesh

IDS = ["ma-113637_904740"]
NAME = "bend_split_entry"


def build(b, lod, m, pieces):
    body = Mesh()
    wall, trim, accent, roof = ["#94a6ac", "#f6efda", "#763c32", "#72665d"]
    siding = "clapboard"
    roofing = "roof_asphalt"

    def plane(*points):
        if (
            sum(
                p[0] * q[1] - p[1] * q[0]
                for p, q in zip(points, points[1:] + points[:1])
            )
            < 0
        ):
            points = points[::-1]
        body.poly(points, roofing, roof)
        for p, q in zip(points, points[1:] + points[:1]):
            body.poly(
                [(*p[:2], p[2] - 0.12), (*q[:2], q[2] - 0.12), q, p], "metal", trim
            )

    def face(x, y, angle, width, h, openings, peak=None, base=0.26):
        # Coordinates along the facade, increasing to the viewer's right.
        f = Mesh()

        def block(u, w, z, t, c, d=0.11, slot="paint", back=0):
            f.box(u - w / 2, u + w / 2, -d, -back, z, t, slot, c, skip="b")

        def panel(l, r, z, t, slot, c):
            if r - l > 0.001 and t - z > 0.001:
                f.poly([(l, 0, z), (r, 0, z), (r, 0, t), (l, 0, t)], slot, c)

        a = width / 2
        foot = -a
        for u, w, z, t, kind in sorted(openings):
            if z < base:
                panel(foot, u - w / 2, -1.45, base, "concrete", "#918b7e")
                panel(u - w / 2, u + w / 2, -1.45, z, "concrete", "#918b7e")
                foot = u + w / 2
        panel(foot, a, -1.45, base, "concrete", "#918b7e")
        if peak:
            f.poly([(-a, 0, h), (a, 0, h), (0, 0, peak)], siding, wall)
        if not lod and openings:
            for u in (-a + 0.085, a - 0.085):
                block(u, 0.14, base + 0.012, h - 0.16, trim, 0.055)
            block(0, width, h - 0.15, h, trim, 0.09)
        cursor = -a
        for u, w, z, t, kind in sorted(openings):
            l, r = u - w / 2, u + w / 2
            assert l >= cursor and r <= a and t <= h, (cursor, l, r, a, t, h)
            panel(cursor, l, base, h, siding, wall)
            panel(l, r, base, z, siding, wall)
            panel(l, r, t, h, siding, wall)
            cursor = r
            glass = kind == "window"
            vent = kind == "vent"
            color = "#395160" if glass else "#352e28" if vent else accent
            block(u, w, z, t, color, 0.018, "glass" if glass else "wood", -0.08)
            if lod:
                continue
            for j in (l, r):
                block(j, 0.11, z - 0.03, t + 0.08, trim)
            block(u, w + 0.24, t, t + 0.13, trim, 0.16)
            block(u, w + 0.18, z - 0.07, z, trim if glass or vent else "#908f86", 0.18)
            if glass:
                block(u, 0.055, z + 0.01, t - 0.01, trim, 0.065)
                block(u, w - 0.12, (z + t) / 2 - 0.03, (z + t) / 2 + 0.03, trim, 0.075)
                if w > 2:
                    for j in (-0.29, 0.29):
                        block(u + w * j, 0.055, z + 0.01, t - 0.01, trim, 0.07)
            elif vent:
                for j in range(int((t - z) / 0.14)):
                    block(
                        u,
                        w - 0.13,
                        z + 0.05 + j * 0.14,
                        z + 0.105 + j * 0.14,
                        wall,
                        0.075,
                    )
            elif kind == "entry":
                block(u, w * 0.67, t - 0.87, t - 0.18, trim, 0.052)
                block(u, w * 0.57, t - 0.81, t - 0.24, "#394d54", 0.066, "glass")
                block(u, 0.045, t - 0.8, t - 0.25, trim, 0.08)
                for j in (-0.21, 0.21):
                    block(u + j * w, w * 0.34, z + 0.15, t - 1, wall, 0.04)
                block(r - 0.17, 0.08, z + 0.89, z + 1.07, "#bca16b", 0.155, "metal")
                block(r + 0.29, 0.23, t - 0.3, t + 0.09, "#333332", 0.19, "metal")
                block(r + 0.29, 0.16, t - 0.24, t + 0.01, "#ffe5aa", 0.21)
            elif kind == "garage":
                for j in range(1, 5):
                    block(
                        u,
                        w - 0.14,
                        z + j * (t - z) / 5 - 0.02,
                        z + j * (t - z) / 5 + 0.02,
                        wall,
                        0.042,
                    )
                for j in (-0.34, 0, 0.34):
                    block(
                        u + w * j,
                        w * 0.26,
                        t - 0.41,
                        t - 0.15,
                        "#334553",
                        0.055,
                        "glass",
                    )
        panel(cursor, a, base, h, siding, wall)
        if not lod and openings:
            start = -a + 0.14
            for u, w, z, t, k in sorted(openings):
                if z < base + 0.11:
                    stop = u - w / 2 - 0.07
                    block(
                        (start + stop) / 2,
                        stop - start,
                        base + 0.025,
                        base + 0.1,
                        trim,
                        0.05,
                    )
                    start = u + w / 2 + 0.07
            block(
                (start + a - 0.14) / 2,
                a - 0.14 - start,
                base + 0.025,
                base + 0.1,
                trim,
                0.05,
            )
            if peak:
                for j in range(4):
                    block(
                        0,
                        0.83 - 0.1 * j,
                        h + 0.32 + j * 0.14,
                        h + 0.4 + j * 0.14,
                        accent,
                        0.12,
                    )
            if width > 4:
                block(-a + 0.28, 0.11, base - 0.1, h - 0.14, trim, 0.15, "metal")
        body.add(f, (x, y, 0), angle)

    # Cross-gabled garage, short low connector and high living floor.
    for x in (-15.13, -6.35):
        plane(
            (x, -4.81, 2.91),
            (x, 4.81, 2.91),
            (-10.74, 4.81, 6.14),
            (-10.74, -4.81, 6.14),
        )
    for y in (-4.8, 4.8):
        plane((-4.88, y, 3.94), (15.12, y, 3.94), (15.12, 0, 6.15), (-5.1, 0, 6.15))
        plane((-8.0, y, 3.04), (-5.1, y, 3.04), (-4.88, 0, 4.45), (-8.0, 0, 4.45))
    face(-10.74, 4.58, pi, 8.28, 3.04, [(0, 5.97, -0.14, 2.27, "garage")], 6.14)
    face(
        -10.74,
        -4.58,
        0,
        8.28,
        3.04,
        [(-2.1, 1.3, 1, 2.2, "window"), (1.8, 1, 0.04, 2.21, "entry")],
        6.14,
    )
    face(
        -14.88,
        0,
        -pi / 2,
        9.16,
        3.04,
        [(u, 1.08, 1.2, 2.37, "window") for u in (-2, 0, 2)],
    )
    for s in (-1, 1):
        face(
            -5.765,
            4.58 * s,
            pi if s > 0 else 0,
            1.67,
            3.09,
            [(0, 0.77, 1.25, 2.19, "window")],
        )
    face(-4.93, 0, -pi / 2, 9.16, 4.04, [], 6.15)
    face(
        14.88,
        0,
        pi / 2,
        9.16,
        4.04,
        [(-2.03, 1.4, 1.82, 3.28, "window"), (2.03, 1.4, 1.82, 3.28, "window")],
        6.15,
        1.22,
    )
    front = [(-7.94, 1.24), (-5.8, 1.24), (-2.32, 1.63), (2, 3.72), (8.69, 1.22)]
    face(
        4.975,
        4.58,
        pi,
        19.81,
        4.04,
        [(u, w, 1.81, 3.36, "window") for u, w in front]
        + [(6.04, 1.23, 0.52, 2.78, "entry")],
        base=1.22,
    )
    face(
        4.975,
        -4.58,
        0,
        19.81,
        4.04,
        [
            (u, w, 1.86, 3.29, "window")
            for u, w in [
                (-8, 1.35),
                (-4.67, 2.18),
                (2.1, 1.8),
                (6.13, 1.21),
                (8.18, 1.21),
            ]
        ]
        + [(-1.4, 1.31, 1.29, 3.42, "entry")],
        base=1.22,
    )
    for j in range(3):
        body.box(
            -2.35,
            0.22,
            4.58 + j * 0.36,
            4.94 + j * 0.36,
            -0.38,
            0.5 - j * 0.17,
            "stone",
            "#aaa49c",
        )
    body.box(-2.35, 0.22, 4.51, 5.86, 2.99, 3.14, "metal", accent)
    for x in (-2.19, 0.05):
        body.box(x - 0.07, x + 0.07, 4.79, 4.93, 0.5, 2.99, "paint", trim)
    # Cedar deck and guards on the warm patch in the orthophoto.
    body.box(1.32, 6.26, -7.45, -4.58, 1.09, 1.27, "wood", "#97694c")
    for j in range(5):
        x = 1.4 + j * 1.19
        body.box(x - 0.061, x + 0.061, -7.43, -7.31, -0.56, 2.26, "wood", "#80593c")
    for z in (1.46, 2.23):
        body.box(1.31, 6.27, -7.47, -7.3, z, z + 0.083, "wood", "#bc9168")
        for x in (1.4, 6.16):
            body.box(
                x - 0.055, x + 0.055, -7.31, -4.58, z, z + 0.083, "wood", "#bc9168"
            )
    # Short basement lights in the exposed plinth.
    for s in (-1, 1):
        y = s * 4.62
        for x in (
            (-3.66, 2.97, 7.29, 10.8, 12.93) if s > 0 else (-3, 0.34, 7.08, 11.1, 13.16)
        ):
            body.box(
                x - 0.57, x + 0.57, y - 0.048, y + 0.048, 0.48, 1.06, "paint", trim
            )
            body.box(
                x - 0.51,
                x + 0.51,
                y + s * 0.05,
                y + s * 0.066,
                0.55,
                0.99,
                "glass",
                "#354952",
            )
            body.box(
                x - 0.027,
                x + 0.027,
                y + s * 0.069,
                y + s * 0.082,
                0.54,
                1,
                "paint",
                trim,
            )
    if not lod:
        for j in range(1, 40):
            if j % 10:
                x = 1.4 + j * 0.119
                body.box(
                    x - 0.024, x + 0.024, -7.4, -7.34, 1.54, 2.23, "wood", "#ae825d"
                )
        for x in (1.4, 6.16):
            for j in range(1, 22):
                y = -7.31 + j * 0.119
                body.box(
                    x - 0.025,
                    x + 0.025,
                    y - 0.025,
                    y + 0.025,
                    1.54,
                    2.23,
                    "wood",
                    "#ae825d",
                )
    m.add(body, yaw=0.2805)
