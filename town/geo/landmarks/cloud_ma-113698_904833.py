from math import pi

from mesh import Mesh

IDS = ["ma-113698_904833"]
NAME = "junction_ranch"


def build(b, lod, m, pieces):
    body = Mesh()
    wall, trim, accent, roof = ["#e0d6bd", "#f9f3df", "#475f51", "#797775"]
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

    # West garage ridge crosses the lower link to the living wing.
    for x in (-15.12, -6.08):
        plane(
            (x, -3.45, 3.13), (x, 7.72, 3.13), (-10.6, 7.72, 5.52), (-10.6, -3.45, 5.52)
        )
    for y in (-4.93, 4.33):
        plane(
            (-4.31, y, 3.06), (15.04, y, 3.06), (15.04, -0.3, 5.88), (-4.31, -0.3, 5.88)
        )
    plane(
        (-7.4, -3.32, 3.26), (-4.04, -3.32, 3.26), (-4.04, 0.1, 4.47), (-7.4, 0.1, 4.47)
    )
    plane((-7.4, 4.3, 3.15), (-4.04, 4.3, 3.15), (-4.04, 0.1, 4.47), (-7.4, 0.1, 4.47))
    # Gable end remains visible above the link.
    face(-4.12, -0.3, -pi / 2, 8.8, 3.2, [], 5.88)
    face(
        -10.6,
        -3.2,
        0,
        8.6,
        3.24,
        [(-1.9, 3.12, 0.04, 2.51, "garage"), (1.9, 3.12, 0.05, 2.51, "garage")],
        5.52,
    )
    face(
        -14.9,
        2.15,
        -pi / 2,
        10.7,
        3.24,
        [(-2, 1.6, 1.15, 2.33, "window"), (2, 1.6, 1.15, 2.33, "window")],
    )
    face(
        -10.6,
        7.5,
        pi,
        8.6,
        3.24,
        [(2, 1.1, 0.11, 2.26, "entry"), (-1.55, 2.4, 1.15, 2.32, "window")],
        5.52,
    )
    face(-6.3, 5.8, pi / 2, 3.4, 3.24, [(0, 1.02, 1.1, 2.25, "window")])
    face(-5.21, -3.2, 0, 2.18, 3.25, [(0, 1.18, 1.11, 2.21, "window")])
    face(
        4.25,
        4.1,
        pi,
        21.1,
        3.2,
        [
            (u, w, 0.87, 2.36, "window")
            for u, w in [(-8, 1.52), (-5, 1.52), (-1, 2.4), (6, 1.7), (9, 1.1)]
        ]
        + [(2.6, 1.16, 0.13, 2.28, "entry")],
    )
    face(
        14.8,
        -0.3,
        pi / 2,
        8.8,
        3.2,
        [(-2, 1.36, 0.93, 2.36, "window"), (2, 1.36, 0.93, 2.36, "window")],
        5.88,
    )
    face(
        -0.51,
        -4.7,
        0,
        7.22,
        3.2,
        [(-0.75, 1.18, 0.23, 2.46, "entry"), (1.51, 1.75, 0.93, 2.36, "window")],
    )
    # South sunroom under a shallower continuation of the pitch.
    plane(
        (3, -4.48, 3.34), (10.07, -4.48, 3.34), (10.07, -8.13, 2.84), (3, -8.13, 2.84)
    )
    plane(
        (9.78, -4.53, 3.29),
        (14.85, -4.53, 3.29),
        (14.85, -5.23, 3.03),
        (9.78, -5.23, 3.03),
    )
    face(
        6.5,
        -7.9,
        0,
        6.8,
        2.87,
        [(u, 1.79, 0.65, 2.41, "window") for u in (-2.13, 0, 2.13)],
    )
    face(12.35, -5.1, 0, 4.9, 3.08, [(0, 2.88, 0.83, 2.37, "window")])
    for x, s, depth in [(3.1, -1, 3.2), (9.9, 1, 2.8)]:
        face(
            x,
            -7.9 + depth / 2,
            s * pi / 2,
            depth,
            2.87,
            [(0, 1.63, 0.68, 2.38, "window")],
        )
        body.poly(
            [(x, -7.9, 2.87), (x, -7.9 + depth, 2.87), (x, -7.9 + depth, 3.26)][::s],
            siding,
            wall,
        )
    body.box(-2.8, 0.29, -6.19, -4.64, 2.65, 2.83, "metal", accent)
    body.box(-2.75, 0.24, -6.15, -4.69, -0.3, 0.21, "concrete", "#b0a79a")
    for x in (-2.6, 0.1):
        body.box(x - 0.075, x + 0.075, -6.04, -5.89, 0.21, 2.65, "paint", trim)
    # Flanking green shutters and a low porch step.
    for y in (-3.04, -0.96, 0.96, 3.04):
        body.box(14.81, 14.88, y - 0.22, y + 0.22, 0.94, 2.35, "wood", accent)
    body.box(-2.7, 0.19, -6.52, -6.15, -0.25, 0.097, "stone", "#a59e92")
    m.add(body, yaw=0.087)
