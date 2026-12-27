"""2005 Colonial with solar arrays, stepped east motor wing and broad hip.
Measured planes from USGS 3DEP. See out/research/ma-112163_900340.md for public sources.
Openings, finishes and entry details are designed.
"""

from math import pi
from mesh import Mesh

NAME = "cloud_ma-112163_900340"
IDS = ["ma-112163_900340"]
siding, wall, trim, cover, tiles, pane, door, bay = (
    "clapboard",
    "#a5b3b3",
    "#f3f0df",
    "roof_asphalt",
    "#838789",
    "#294454",
    "#264440",
    "#d9ded7",
)
module = 1.36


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
                for t in (l + 0.17, r - 0.17):
                    block(t - 0.014, t + 0.014, z + 0.01, h - 0.01, 0.055, 0.113, trim)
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

    roof(-10, -8.65, 5.47, 4.48, 6.15, 10.57, -2.37, -3.84, -0.62)
    roof(-2, -2.63, 6.02, 5.88, 6.19, 9.36, 1.6, -1.18, 6.02, True)
    roof(3.08, -2.62, 13.39, 5.61, 3.95, 6.64, 1.13, 5.32, 10.28)
    roof(-2.51, -10.37, 6.15, -4.15, 3.99, 6.58, -7.56, 0.3, 6.15, True)
    roof(-11.62, -6.09, -8.33, 4.46, 3.14, 4.13, -1, -10.3, -9.71)
    face(
        "W",
        -11.3,
        -5.83,
        4.2,
        3.04,
        lights([-4.36, -2.08, 0.34, 2.8], 0.69, 2.51, 1.72),
    )
    face("N", 4.2, -11.3, -9.65, 3.04, lights([-10.45], 1, 2.4, 0.94))
    face("S", -5.83, -11.3, -9.65, 3.04, lights([-10.45], 1, 2.4, 0.94))
    face("W", -9.65, -5.83, 4.2, 6.06, lights([-3.7, -0.51, 2.3], 4.36, 5.66))
    face(
        "N",
        4.2,
        -9.65,
        -5.65,
        6.06,
        lights([-7.62], 0.79, 2.54, 2.48) + lights([-8.37, -6.88], 3.84, 5.3),
    )
    face("W", -5.65, 4.2, 5.74, 6.07)
    face(
        "N",
        5.74,
        -5.65,
        2.36,
        6.07,
        [(-1.62, 1.21, 0.26, 2.57, "entry")]
        + lights([-4.06, 0.84], 0.78, 2.51, 1.59)
        + lights([-4.06, -1.62, 0.84], 3.8, 5.52, 1.36),
    )
    face("E", 2.36, 4.2, 5.74, 6.07)
    face("N", 4.2, 2.36, 4.45, 6.06, lights([3.39]) + lights([3.39], 3.89, 5.3))
    face("E", 4.45, -2.3, 4.2, 6.06)
    face(
        "N",
        5.75,
        4.45,
        10.1,
        3.87,
        [(5.99, 2.42, 0.12, 2.45, "garage"), (8.61, 2.42, 0.12, 2.45, "garage")],
    )
    face("W", 4.45, 4.2, 5.75, 3.87)
    face("E", 10.1, 5.3, 5.75, 3.87)
    face("N", 5.3, 10.1, 13.08, 3.84, lights([11.6], 1.02, 2.38, 1.54))
    face("E", 13.08, -2.3, 5.3, 3.84, lights([0.33, 2, 3.67], 1.39, 2.49, 1.17))
    face(
        "S",
        -2.3,
        3.25,
        13.08,
        3.84,
        [(11.76, 1, 0.15, 2.3, "entry")] + lights([5.11, 7.86]),
    )
    face(
        "E",
        3.25,
        -7.48,
        -2.3,
        6.06,
        lights([-6.04, -4.16]) + lights([-5.1], 3.95, 5.22),
    )
    face(
        "S",
        -7.48,
        -5,
        3.25,
        6.06,
        lights([-3.51, 1.45], 0.71, 2.58, 1.93)
        + [(-1.05, 1.29, 0.26, 2.52, "entry")]
        + lights([-3.61, -1.05, 1.51], 3.76, 5.33),
    )
    face("W", -5, -7.48, -5.83, 6.06)
    face(
        "S",
        -5.83,
        -9.65,
        -5,
        6.06,
        lights([-7.31], 1, 2.45, 2.53) + lights([-8.24, -6.48], 3.95, 5.48),
    )
    # Portico with paired square standards and deep cornice
    roof(-3.38, 5.61, 0.14, 7.14, 2.93, 3.46, 6.32, -2.61, -0.63)
    for x in [-3.02, -0.22]:
        box(x - 0.115, x + 0.115, 6.67, 6.9, 0.18, 2.85, "paint", trim)
        box(x - 0.195, x + 0.195, 6.59, 6.98, -0.25, 0.78, "stone", "#948775")
    box(-3.29, 0.09, 5.76, 7.15, -0.45, 0.2, "stone", "#aa9d8f")
    box(-1.99, -1.25, 6.03, 6.1, 6.78, 8.03, "glass", pane)
    box(-2.47, 0.31, -9.22, -7.49, -0.54, 0.18, "wood", "#947456")
    for x, y, dx, dy, nx, ny in [
        (-4.82, -7.98, 0, 0.704, 6, 2),
        (-9.32, -4.56, 0.718, 0, 2, 5),
        (9.31, -1.99, 0, 0.717, 2, 2),
    ]:
        for i in range(nx):
            for j in range(ny):
                u = x + i * 1.02
                v = y + j * 1.04
                z = (
                    4.08 + (v + 2.62) * dy
                    if x > 0
                    else 6.27 + (u + 10) * dx + (v + 8.65) * dy
                )
                plane(
                    [
                        (u + s, v + t, z + s * dx + t * dy)
                        for s, t in [(0, 0), (0.978, 0), (0.978, 1), (0, 1)]
                    ],
                    "glass",
                    "#263347",
                )
    box(6.98, 8.09, 6.16, 6.21, 4.51, 5.32, "metal", "#3d5150")
    if not lod:
        for k in range(6):
            box(6.94, 8.13, 6.22, 6.25, 4.55 + k * 0.13, 4.61 + k * 0.13, "paint", trim)
        for x in [-1.99, -1.62, -1.25]:
            box(x - 0.04, x + 0.04, 6.11, 6.15, 6.75, 8.1, "paint", trim)
        for x in [-4.88, 3.08]:
            box(x - 0.06, x + 0.06, -7.65, -7.55, 0.03, 6.04, "metal", trim)

    m.add(body, yaw=0.015)
