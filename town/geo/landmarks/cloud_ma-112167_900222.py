"""2006 Colonial. High hip, two front dormers, stepped garden elevation and west projection.
Measured planes from USGS 3DEP. See out/research/ma-112167_900222.md for public sources.
Openings, finishes and entry details are designed.
"""

from math import pi
from mesh import Mesh

NAME = "cloud_ma-112167_900222"
IDS = ["ma-112167_900222"]
siding, wall, trim, cover, tiles, pane, door, bay = (
    "clapboard",
    "#e0ceac",
    "#fff5de",
    "roof_asphalt",
    "#735c50",
    "#314353",
    "#4c2526",
    "#93816d",
)
module = 0.78


def build(b, lod, m, pieces):
    body = Mesh()
    box = body.box

    def plane(points, material, colour):
        body.poly(points, material, colour)

    def roof(a, bottom, c, top, eave, ridge, axis, left, right, across=False):
        """Eave rectangle and measured ridge endpoints. Rotate for cross roofs."""

        def point(u, v, z):
            return (-v, u, z) if across else (u, v, z)

        corners = [
            point(u, v, eave) for u, v in [(a, bottom), (c, bottom), (c, top), (a, top)]
        ]
        p, q = point(left, axis, ridge), point(right, axis, ridge)
        for j, peaks in enumerate([[q, p], [q], [p, q], [p]]):
            u, v = corners[j], corners[(j + 1) % 4]
            end = (j == 1 and right == c) or (j == 3 and left == a)
            plane([u, v] + peaks, siding if end else cover, wall if end else tiles)

            def low(t):
                return (*t[:2], eave - 0.16)

            plane([low(u), low(v), v, u], "paint", trim)
        plane([low(t) for t in corners[::-1]], "paint", trim)
        if not lod:
            body.tube(p, q, 0.07, n=6, caps=False, slot="metal", color=tiles)

    def face(side, line, start, stop, height, bays=(), base=-1.2):
        # Bay centres in site axes. Cut the siding into strips around real reveals.
        w = Mesh()
        direction = 1 if side in "SE" else -1
        angle = {"S": 0, "E": pi / 2, "N": pi, "W": -pi / 2}[side]
        pos = (0, line, 0) if side in "NS" else (line, 0, 0)
        a, b = sorted((direction * start, direction * stop))

        def panel(l, r, z, h, depth, mat, col):
            if r - l > 0.001 and h - z > 0.001:
                w.poly(
                    [(l, depth, z), (r, depth, z), (r, depth, h), (l, depth, h)],
                    mat,
                    col,
                )

        def block(l, r, z, h, d, f, col, mat="paint"):
            w.box(l, r, d, f, z, h, mat, col)

        holes = []
        for centre, width, z, h, kind in bays:
            x = direction * centre
            l, r = x - width / 2, x + width / 2
            holes.append((l, r, z, h))
            glass = kind == "light"
            colour = pane if glass else door if kind == "entry" else bay
            if lod:
                panel(l - 0.08, r + 0.08, z - 0.07, h + 0.08, -0.025, "paint", trim)
                panel(l, r, z, h, -0.04, "glass" if glass else "paint", colour)
                continue
            panel(
                l,
                r,
                z,
                h,
                0.125,
                "glass" if glass else "wood" if kind == "entry" else "metal_panel",
                colour,
            )
            for t in (l, r):
                block(t - 0.045, t + 0.045, z, h, -0.065, 0.14, trim)
            block(l - 0.09, r + 0.09, h, h + 0.12, -0.09, 0.04, trim)
            block(
                l - 0.07,
                r + 0.07,
                z - 0.065,
                z,
                -0.14,
                0.15,
                trim if glass else "#96928b",
                "paint" if glass else "concrete",
            )
            if glass:
                mid = (z + h) / 2
                block(l + 0.045, r - 0.045, mid - 0.03, mid + 0.03, 0.04, 0.12, trim)
                for k in range(1, round(width / module) + 1):
                    t = l + k * width / (round(width / module) + 1)
                    block(t - 0.02, t + 0.02, z + 0.01, h - 0.01, 0.064, 0.115, trim)
                for t in [(mid + h) / 2, (mid + z) / 2]:
                    block(l + 0.05, r - 0.05, t - 0.014, t + 0.014, 0.06, 0.109, trim)
            elif kind == "entry":
                block(
                    l + 0.13, r - 0.13, h - 0.89, h - 0.14, 0.08, 0.118, pane, "glass"
                )
                block(l + 0.14, r - 0.14, z + 0.17, z + 0.85, 0.087, 0.12, door, "wood")
                block(
                    r - 0.19,
                    r - 0.12,
                    z + 0.89,
                    z + 1.09,
                    -0.012,
                    0.12,
                    "#b99859",
                    "metal",
                )
                block(
                    l - 0.43,
                    l - 0.24,
                    h - 0.49,
                    h - 0.16,
                    -0.18,
                    -0.01,
                    "#323638",
                    "metal",
                )
                block(
                    l - 0.41,
                    l - 0.26,
                    h - 0.44,
                    h - 0.21,
                    -0.19,
                    -0.17,
                    "#ffe0a0",
                    "lit_glass",
                )
                block(
                    l - 0.28,
                    r + 0.28,
                    -0.48,
                    z - 0.07,
                    -0.76,
                    0.012,
                    "#aca598",
                    "concrete",
                )
            else:
                for k in range(1, round((h - z) / 0.48)):
                    t = z + k * 0.48
                    block(l + 0.05, r - 0.05, t, t + 0.025, 0.085, 0.12, trim, "metal")
                n = round(width / 0.68)
                for k in range(n):
                    t = l + (k + 0.5) * width / n
                    block(
                        t - 0.235,
                        t + 0.235,
                        h - 0.82,
                        h - 0.55,
                        0.054,
                        0.08,
                        pane,
                        "glass",
                    )
        if lod:
            panel(a, b, base, height, 0, siding, wall)
        else:
            levels = sorted(
                {base, height, *[v for _, _, z, h in holes for v in (z, h)]}
            )
            for z, h in zip(levels, levels[1:]):
                edge = a
                for l, r, d, u in sorted(holes):
                    if d <= z and u >= h:
                        assert edge <= l and r <= b, (side, line, l, r, edge, b)
                        panel(edge, l, z, h, 0, siding, wall)
                        edge = r
                panel(edge, b, z, h, 0, siding, wall)
            if base < 0:
                panel(a, b, -1.21, 0.015, -0.022, "concrete", "#87847b")
                for t in (a + 0.07, b - 0.07):
                    block(
                        t - 0.06,
                        t + 0.06,
                        0.02 if side in "NS" else 0.035,
                        height - (0.06 if side in "NS" else 0.08),
                        -0.057,
                        0.005,
                        trim,
                    )
        body.add(w, pos, angle)

    def lights(xs, z=0.88, h=2.38, width=1.15):
        return [(x, width, z, h, "light") for x in xs]

    roof(-7.68, -9.79, 10.17, 9.43, 6.79, 11.18, -0.39, -0.37, 6.83)
    roof(-11.48, -4.41, -7.04, 0.8, 3.34, 4.91, -1.78, -9.68, -8.29)
    # Twin north dormers and wider south returns buried into the hip.
    for x in (-0.05, 5.28):
        roof(1.08, -x - 1.31, 5.86, -x + 1.31, 9.67, 10.43, -x, 1.32, 5.86, True)
        face("N", 5.65, x - 1.13, x + 1.13, 9.58, lights([x], 8.69, 9.48, 1.18), 8.21)
        for u in [x - 1.13, x + 1.13]:
            box(u - 0.05, u + 0.05, 2.64, 5.68, 8.32, 9.56, siding, wall)
    for x in (-0.58, 6.45):
        roof(-6.61, -x - 1.43, -1.33, -x + 1.43, 9.35, 10.27, -x, -6.61, -1.59, True)
        face("S", -6.4, x - 1.22, x + 1.22, 9.24, lights([x], 8.43, 9.13, 1.54), 7.99)
        for u in [x - 1.22, x + 1.22]:
            box(u - 0.06, u + 0.06, -6.43, -2.84, 8.22, 9.21, siding, wall)
    face(
        "N",
        9.05,
        -3.81,
        4.5,
        6.69,
        lights([-2.42, 3.13], 0.74, 2.67, 1.35)
        + [(0.35, 1.37, 0.29, 2.65, "entry")]
        + lights([-2.42, 0.35, 3.13], 4.04, 5.85, 1.34),
    )
    face(
        "N",
        7.8,
        -7.45,
        -3.81,
        6.69,
        lights([-5.64], 0.8, 2.62, 1.74) + lights([-5.64], 4, 5.84, 1.74),
    )
    face(
        "N",
        8.07,
        4.5,
        8.01,
        6.69,
        lights([6.22], 0.82, 2.6, 1.72) + lights([6.22], 4, 5.84, 1.72),
    )
    face("W", -3.81, 7.8, 9.05, 6.69)
    face("E", 4.5, 8.07, 9.05, 6.69)
    face(
        "W",
        -7.45,
        -7.31,
        7.8,
        6.69,
        lights([-5.81, 2.11, 5.85]) + lights([-5.82, -2.45, 0.92, 5.86], 4.06, 5.76),
    )
    face("W", -11.19, -4.1, 0.5, 3.24, lights([-3.17, -1.81, -0.45], 0.65, 2.71, 1.09))
    for side, y in [("N", 0.5), ("S", -4.1)]:
        face(side, y, -11.19, -7.45, 3.24, lights([-10.18, -8.54], 0.64, 2.73, 1.24))
    face(
        "E",
        9.36,
        -3.09,
        3.1,
        6.69,
        [(0, 5.17, 0.12, 2.66, "garage")] + lights([-1.37, 1.37], 4.09, 5.78),
    )
    face(
        "E",
        8.01,
        3.1,
        8.07,
        6.69,
        lights([4.43, 6.66], 1.27, 2.65) + lights([5.55], 4, 5.84, 1.53),
    )
    face(
        "E",
        8.39,
        -6.89,
        -3.09,
        6.69,
        lights([-5], 1.3, 2.69) + lights([-5], 4.05, 5.88),
    )
    face("N", 3.1, 8.01, 9.36, 6.69)
    face("S", -3.09, 8.39, 9.36, 6.69)
    face(
        "S", -6.89, 4.32, 8.39, 6.69, lights([5.44, 7.24]) + lights([6.38], 4.01, 5.86)
    )
    face(
        "S",
        -9.45,
        -2.21,
        4.32,
        6.69,
        lights([-1.09, 3.14], 0.64, 2.62)
        + [(1.05, 1.37, 0.22, 2.53, "entry")]
        + lights([-0.88, 1.05, 2.98], 4, 5.86),
    )
    face(
        "S",
        -7.31,
        -7.45,
        -2.21,
        6.69,
        lights([-6.05, -3.66], 0.75, 2.63, 1.53)
        + lights([-6.05, -3.66], 4, 5.84, 1.53),
    )
    face("W", -2.21, -9.45, -7.31, 6.69, lights([-8.39], 1, 2.56, 0.95))
    face("E", 4.32, -9.45, -6.89, 6.69, lights([-8.18], 1, 2.56, 0.95))
    # Brick pilasters and classical entrance hood
    box(-1.22, 1.92, 9.07, 10.32, -0.62, 0.21, "brick", "#955849")
    box(-1.39, 2.09, 10.32, 10.62, -0.41, 0.09, "stone", "#aa9988")
    box(-1.3, 2, 9.01, 10.37, 2.92, 3.18, "paint", trim)
    for x in [-0.91, 1.61]:
        body.tube(
            (x, 10, 0.51),
            (x, 10, 2.86),
            0.142,
            0.112,
            12 if not lod else 6,
            "paint",
            trim,
        )
        box(x - 0.19, x + 0.19, 9.81, 10.19, 0.21, 0.53, "brick", "#a56353")
        box(x - 0.18, x + 0.18, 9.82, 10.18, 2.82, 2.92, "paint", trim)
    for x, y in [(-5.46, 3.07), (8.31, -1.91)]:
        box(x - 0.49, x + 0.49, y - 0.69, y + 0.69, 6.43, 11.25, "brick", "#915443")
        box(x - 0.56, x + 0.56, y - 0.76, y + 0.76, 11.25, 11.38, "stone", "#b5a596")
    if not lod:
        for x, y in [(-2.42, 9.05), (3.13, 9.05), (-5.64, 7.8), (6.22, 8.07)]:
            for sign in [-1, 1]:
                u = x + sign * (0.91 if y == 9.05 else 1.1)
                for z in [0.79, 4.04]:
                    box(
                        u - 0.16,
                        u + 0.16,
                        y + 0.01,
                        y + 0.08,
                        z,
                        z + 1.79,
                        "wood",
                        "#38493e",
                    )
        for x in [-3.5, 4.19]:
            box(x - 0.06, x + 0.06, 9.08, 9.19, 0.02, 6.61, "metal", trim)

    m.add(body, yaw=0.073)
