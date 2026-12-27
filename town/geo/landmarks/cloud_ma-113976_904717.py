from math import pi

from mesh import Mesh

IDS = ["ma-113976_904717"]
NAME = "south_machine_barn"


def build(b, lod, m, pieces):
    body = Mesh()
    wall, trim, accent, roof = ["#99957a", "#51493c", "#704438", "#407369"]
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
                block(u, w * 0.46, t - 1.23, t - 0.18, trim, 0.052)
                block(u, w * 0.36, t - 1.17, t - 0.24, "#394d54", 0.066, "glass")
                block(u, 0.045, t - 1.16, t - 0.25, trim, 0.08)
                for j in (-0.21, 0.21):
                    block(u + j * w, w * 0.34, z + 0.15, t - 1.35, wall, 0.04)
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
            for j in range(1, int(width / 0.56)):
                u = -a + j * 0.56
                if abs(u) < a - 0.21 and all(
                    abs(q - u) > w / 2 + 0.11 for q, w, *_ in openings
                ):
                    block(u, 0.047, base + 0.026, h - 0.17, "#827e63", 0.038, "wood")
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

    # Local +Y points west along the cross-yard ridge.
    for x in (-5.14, 5.14):
        plane((x, -25.7, 4.83), (x, 25.7, 4.83), (0, 25.7, 8.42), (0, -25.7, 8.42))
    face(
        0,
        -25.47,
        0,
        9.88,
        5,
        [(0, 5.12, 0.09, 4.21, "slide"), (3.7, 1, 0.1, 2.26, "entry")],
        8.42,
    )
    face(
        0,
        25.47,
        pi,
        9.88,
        5,
        [(-2, 2.9, 0.02, 3.25, "slide"), (2, 1.65, 1.75, 2.8, "window")],
        8.42,
    )
    north = [
        (-16, 4.9, 0.17, 3.84, "garage"),
        (-10, 4.9, 0.17, 3.84, "garage"),
        (-5, 1.1, 0.17, 2.32, "entry"),
    ]
    north += [(u, 2.65, 1.64, 2.95, "window") for u in (-22, 0, 5, 10, 15, 20)]
    face(4.94, 0, pi / 2, 50.94, 5, north)
    face(
        -4.94,
        0,
        -pi / 2,
        50.94,
        5,
        [(u, 2.35, 3, 4.1, "vent") for u in range(-22, 23, 4)],
    )
    # Ochre pipe guards on either side of the machinery bays.
    for y in (-18.83, -13, -7.18):
        body.tube(
            (5.42, y, -0.35), (5.42, y, 1.16), 0.109, n=8, slot="metal", color="#c48e30"
        )
        body.tube(
            (5.42, y, 0.89), (5.42, y, 1), 0.118, n=8, slot="metal", color="#303535"
        )
    m.add(body, yaw=1.5443)
