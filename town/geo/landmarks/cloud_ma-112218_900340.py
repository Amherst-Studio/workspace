"""2005 Colonial. Cross gable over east drive, low wrap roof and long transverse ridge.
Measured planes from USGS 3DEP. See out/research/ma-112218_900340.md for public sources.
Openings, finishes and entry details are designed.
"""

from math import pi
from mesh import Mesh

NAME = "cloud_ma-112218_900340"
IDS = ["ma-112218_900340"]
siding, wall, trim, cover, tiles, pane, door, bay = (
    "clapboard",
    "#c6b495",
    "#faf1d9",
    "roof_asphalt",
    "#756961",
    "#344952",
    "#793932",
    "#e6dbc6",
)
module = 1.17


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
                block(l + 0.05, r - 0.05, h - 0.37, h - 0.345, 0.074, 0.1, trim)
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

    # Main gable and perpendicular drive wing
    roof(-5.24, -7.75, 6.63, 3.34, 6.04, 10.61, -2.18, -5.24, 6.63)
    roof(-0.78, -10.66, 6.48, -4.13, 6.08, 9.31, -8.03, -0.78, 6.48, True)
    face(
        "N",
        3.25,
        -5.18,
        4.36,
        5.97,
        lights([-4, -2.18, 1.65, 3.31])
        + [(0, 1.09, 0.29, 2.48, "entry")]
        + lights([-4, -2, 0, 2, 3.6], 3.83, 5.35),
    )
    face(
        "N",
        6.2,
        4.36,
        9.9,
        6,
        [(7.13, 4.67, 0.06, 2.42, "garage")]
        + lights([5.38, 7.13, 8.88], 3.66, 5.3, 1.26),
    )
    face(
        "E",
        9.9,
        -1.2,
        6.2,
        5.99,
        lights([0.08, 1.68, 4.92], 1.23, 2.43) + lights([0.84, 4.18], 3.76, 5.21),
    )
    face("W", 4.36, 3.25, 6.2, 6, lights([4.78], 3.89, 5.12, 0.87))
    face(
        "W",
        -5.18,
        -7.4,
        3.25,
        5.96,
        lights([-6, -4.46, -0.29, 1.76]) + lights([-5.84, -2.2, 1.55], 4.54, 5.8),
    )
    face(
        "S",
        -7.4,
        -5.18,
        6.3,
        5.94,
        lights([-3.79, -2.14, 2.68, 4.64])
        + [(0.31, 1.16, 0.23, 2.33, "entry")]
        + lights([-3.66, -0.96, 1.92, 4.57], 3.79, 5.42),
    )
    face(
        "E",
        6.3,
        -7.4,
        -1.2,
        5.95,
        lights([-5.81, -3.91]) + lights([-4.7], 3.72, 5.34, 1.7),
    )
    face("S", -1.2, 6.3, 9.9, 5.98, lights([8.16], 1.22, 2.38, 1.48))
    # Mitred porch, open around the northwest corner
    for patch in [
        [
            (-8.37, -7.54, 3.32),
            (-5.12, -7.54, 4.39),
            (-5.12, 3.16, 4.39),
            (-8.37, 6.41, 3.32),
        ],
        [
            (-5.12, 3.16, 4.39),
            (4.39, 3.16, 4.39),
            (4.39, 6.41, 3.32),
            (-8.37, 6.41, 3.32),
        ],
    ]:
        plane(patch, cover, tiles)
        plane([(x, y, z - 0.14) for x, y, z in patch[::-1]], "wood", trim)
        for u, v in zip(patch, patch[1:] + patch[:1]):
            if {u[0], v[0]} == {-8.37, -5.12} and u[1] != v[1]:
                continue
            plane([(*u[:2], u[2] - 0.14), (*v[:2], v[2] - 0.14), v, u], "paint", trim)
    box(-8.27, -5.19, -7.4, 6.2, -0.6, 0.21, "stone", "#9d9182")
    box(-5.19, 4.35, 3.26, 6.2, -0.61, 0.21, "wood", "#ae9779")
    for x, y in [(-8, y) for y in [-7, -3.78, -0.52, 2.7, 5.99]] + [
        (x, 5.99) for x in [-5.3, -2.76, -1.08, 1.23, 4.04]
    ]:
        box(x - 0.105, x + 0.105, y - 0.105, y + 0.105, 0.2, 3.35, "paint", trim)
        if not lod:
            for z in [0.22, 2.93]:
                box(x - 0.16, x + 0.16, y - 0.16, y + 0.16, z, z + 0.23, "paint", trim)
    box(-1.1, 1.23, 6.2, 6.64, -0.35, 0.1, "concrete", "#ac9e89")
    if not lod:
        box(7.07, 8.45, 6.49, 6.55, 6.54, 7.72, "paint", trim)
        for j in range(8):
            box(
                7.18,
                8.34,
                6.55,
                6.61,
                6.66 + j * 0.126,
                6.73 + j * 0.126,
                "metal",
                "#726653",
            )
        for y in (-6.8, 5.8):
            box(-8.25, -8.15, y - 0.06, y + 0.06, 0.18, 3.21, "metal", trim)

    m.add(body, yaw=0.054)
