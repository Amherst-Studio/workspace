from math import pi

from mesh import Mesh

IDS = ["ma-113948_904766"]
NAME = "sage_wash_shed"


def build(b, lod, m, pieces):
    body = Mesh()
    wall, trim, accent, roof = ["#80614b", "#d5c5a1", "#683c30", "#90a68f"]
    siding = "board_batten"
    roofing = "roof_seam"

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
            else:
                block(u, w + 0.84, t + 0.14, t + 0.23, "#403d36", 0.21, "metal")
                block(u, 0.09, z, t, trim, 0.09)
                for sign in (-1, 1):
                    v = u + sign * w / 4
                    for level in (z + 0.2, t - 0.28):
                        block(v, w * 0.47, level, level + 0.115, trim, 0.088)
                    f.tube(
                        (u + sign * 0.11, -0.07, z + 0.3),
                        (u + sign * (w / 2 - 0.12), -0.07, t - 0.28),
                        0.074,
                        n=4,
                        color=trim,
                    )
                    block(
                        u + sign * 0.18,
                        0.055,
                        z + 1,
                        z + 1.32,
                        "#232323",
                        0.16,
                        "metal",
                    )
        panel(cursor, a, base, h, siding, wall)
        if not lod and openings:
            for j in range(1, int(width / 0.36)):
                u = -a + j * 0.36
                if abs(u) < a - 0.21 and all(
                    abs(q - u) > w / 2 + 0.11 for q, w, *_ in openings
                ):
                    block(u, 0.047, base + 0.026, h - 0.17, "#69503f", 0.038, "wood")
            if peak:
                for j in range(7):
                    block(
                        0,
                        1.4 - 0.08 * j,
                        h + 0.52 + j * 0.155,
                        h + 0.62 + j * 0.155,
                        trim,
                        0.1,
                    )
            elif width > 10:
                block(a - 0.31, 0.13, base - 0.14, h - 0.13, trim, 0.16, "metal")
        body.add(f, (x, y, 0), angle)

    # Main threshing floor, south wash shed and east lean-to.
    for x in (-6.28, 4.02):
        plane(
            (x, -21, 4.76), (x, 22.68, 4.76), (-1.14, 22.68, 7.93), (-1.14, -21, 7.93)
        )
    plane(
        (-6.25, -27, 3.61),
        (3.99, -27, 3.61),
        (3.99, -20.85, 4.72),
        (-6.25, -20.85, 4.72),
    )
    plane(
        (3.78, 3.48, 4.68), (9.2, 3.48, 3.28), (9.2, 20.68, 3.28), (3.78, 20.68, 4.68)
    )
    face(
        -1.14,
        22.46,
        pi,
        9.88,
        4.86,
        [(0, 3.98, 0.08, 3.73, "slide"), (-3.5, 1, 2, 3, "window")],
        7.93,
    )
    face(-1.14, -20.94, 0, 9.88, 4.86, [], 7.93)
    face(
        -1.14,
        -26.84,
        0,
        9.88,
        3.63,
        [(u, 1.45, 1.55, 2.47, "window") for u in (-3, 0, 3)],
    )
    face(
        -6.08,
        0.76,
        -pi / 2,
        43.4,
        4.86,
        [(u, 0.84, 1.31, 4, "vent") for u in range(-19, 21, 4)],
    )
    face(
        3.8,
        -8.67,
        pi / 2,
        24.54,
        4.86,
        [
            (-7, 4, 0.19, 3.6, "slide"),
            (0, 1.1, 0.2, 2.35, "entry"),
            (5, 2, 1.2, 2.5, "window"),
            (9, 2, 1.2, 2.5, "window"),
        ],
    )
    face(3.8, 21.49, pi / 2, 1.94, 4.86, [(0, 0.7, 2, 3, "vent")])
    face(
        9,
        12.04,
        pi / 2,
        16.96,
        3.32,
        [
            (-5, 3.8, 0.19, 2.85, "slide"),
            (0.3, 1, 0.21, 2.33, "entry"),
            (4, 2.6, 1, 2.24, "window"),
        ],
    )
    for s in (-1, 1):
        face(
            6.4,
            12.04 + s * 8.48,
            pi if s > 0 else 0,
            5.2,
            3.32,
            [(0, 1.4, 1.4, 2.36, "window")],
            base=0.31,
        )
        face(
            -1.14 + s * 4.94,
            -23.89,
            s * pi / 2,
            5.9,
            3.63,
            [(0, 1.3, 1.6, 2.51, "window")],
        )
        body.poly(
            [
                (3.8, 12.04 + s * 8.48, 3.32),
                (9, 12.04 + s * 8.48, 3.32),
                (3.8, 12.04 + s * 8.48, 4.66),
            ][::-s],
            siding,
            wall,
        )
        body.poly(
            [
                (-1.14 + s * 4.94, -26.84, 3.63),
                (-1.14 + s * 4.94, -20.94, 3.63),
                (-1.14 + s * 4.94, -20.94, 4.7),
            ][::s],
            siding,
            wall,
        )
    # Work door hood with two knee braces on the wash wing.
    body.box(8.98, 9.91, 11.32, 13.36, 2.69, 2.8, "roof_seam", roof)
    for y in (11.46, 13.22):
        body.tube((9, y, 2.16), (9.77, y, 2.69), 0.066, n=4, color=trim)
    m.add(body, yaw=0.005)
