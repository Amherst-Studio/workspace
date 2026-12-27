from math import pi

from mesh import Mesh

IDS = ["ma-113965_904878"]
NAME = "field_drying_barn"


def build(b, lod, m, pieces):
    body = Mesh()
    wall, trim, accent, roof = ["#705548", "#b6a282", "#523b32", "#777879"]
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
                for height in (z + 0.26, t - 0.38):
                    block(u, w - 0.14, height, height + 0.12, trim, 0.068, "wood")
                f.tube(
                    (l + 0.13, -0.06, z + 0.4),
                    (r - 0.13, -0.06, t - 0.39),
                    0.069,
                    n=4,
                    color=trim,
                )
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
            for j in range(1, int(width / 0.31)):
                u = -a + j * 0.31
                if abs(u) < a - 0.21 and all(
                    abs(q - u) > w / 2 + 0.11 for q, w, *_ in openings
                ):
                    block(u, 0.047, base + 0.026, h - 0.17, "#594335", 0.038, "wood")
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

    for x in (-5, 5):
        plane((x, -18.45, 4.81), (x, 18.45, 4.81), (0, 18.45, 7.95), (0, -18.45, 7.95))
    face(
        0,
        -18.23,
        0,
        9.58,
        4.94,
        [(-0.46, 3.72, 0.06, 3.7, "slide"), (3, 1, 0.08, 2.2, "entry")],
        7.95,
    )
    face(
        0,
        18.23,
        pi,
        9.58,
        4.94,
        [
            (0, 3.25, 0.06, 3.48, "slide"),
            (-3.2, 1, 2.5, 3.6, "vent"),
            (3.2, 1, 2.5, 3.6, "vent"),
        ],
        7.95,
    )
    # Narrow drying leaves on the field elevation, small lights facing service sheds.
    face(
        -4.79,
        0,
        -pi / 2,
        36.46,
        4.94,
        [(j * 2.1, 0.47, 0.64, 4.41, "vent") for j in range(-8, 9)],
    )
    east = [(u, 1.2, 2, 3.1, "window") for u in (-15, -11, -7, -3, 9, 13, 16)]
    face(4.79, 0, pi / 2, 36.46, 4.94, east + [(3, 3.28, 0.12, 3.3, "slide")])
    # Exposed latch rails across the hinged field shutters.
    for z in (1.05, 3.9):
        body.box(-4.95, -4.91, -18.13, 18.13, z, z + 0.111, "wood", "#8f7052")
    m.add(body, yaw=-0.0496)
