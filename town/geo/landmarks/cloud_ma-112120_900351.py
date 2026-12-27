"""2004 Cape Cod. Intersecting ridges, west drive gable and lower east ell.
Measured planes from USGS 3DEP. See out/research/ma-112120_900351.md for public sources.
Openings, finishes and entry details are designed.
"""

from math import pi
from mesh import Mesh

NAME = "cloud_ma-112120_900351"
IDS = ["ma-112120_900351"]
siding, wall, trim, cover, tiles, pane, door, bay = (
    "wall_shingle",
    "#858e7e",
    "#f2ede3",
    "roof_asphalt",
    "#626c76",
    "#243c4c",
    "#b04b32",
    "#4b595c",
)
module = 1.61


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
                block(l + 0.05, r - 0.05, h - 0.35, h - 0.31, 0.052, 0.117, trim)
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

    roof(-8.63, -6.64, 4.33, 5.93, 3.62, 8.29, -0.68, -8.63, 4.33)
    roof(-0.39, 1.58, 8.01, 8.57, 3.58, 6.53, 5.41, 0.06, 7.39, True)
    roof(0.12, -3.94, 5.91, 3.39, 4.11, 8.12, 0.54, 0.35, 4.65, True)
    roof(-6.13, -0.11, -0.91, 6.43, 4.16, 7.99, 3.53, -6.13, -1.12, True)
    roof(3.78, -6.14, 9.57, 4.17, 3.56, 7.4, -1.63, 3.78, 9.57)
    roof(-7.31, -5.5, -2.61, 1.46, 3.51, 5.73, -1.59, -6.98, -3.52, True)
    face(
        "N",
        7.68,
        -8.22,
        -1.29,
        3.48,
        [(-6.32, 2.61, 0.1, 2.38, "garage"), (-3.17, 2.61, 0.1, 2.38, "garage")],
    )
    face("E", -1.29, 5.61, 7.68, 3.48, lights([6.64], 1.19, 2.32, 0.92))
    face(
        "N",
        5.61,
        -1.29,
        5.02,
        3.52,
        [(1.64, 1.04, 0.23, 2.31, "entry")] + lights([-0.31, 3.82], 0.7, 2.32, 1.36),
    )
    face("E", 5.02, 3.91, 5.61, 3.5)
    face("N", 3.91, 5.02, 9.26, 3.45, lights([6.32, 7.92], 0.68, 2.36, 1.31))
    face(
        "E",
        9.26,
        -5.77,
        3.91,
        3.45,
        lights([-4.36, -2.63, 0.46, 2.31], 0.76, 2.31, 1.18),
    )
    face(
        "W",
        -8.22,
        -5.77,
        7.68,
        3.5,
        lights([-4.44, -2.74, 0.31, 3.85, 5.91], 1.07, 2.48, 1.14)
        + [(-0.92, 1.1, 0.18, 2.31, "entry")],
    )
    face("S", -5.77, -8.22, -1.24, 3.49, lights([-6.37, -3.04], 0.79, 2.41, 2.23))
    face("W", -1.24, -7, -5.77, 3.41)
    face(
        "S",
        -7,
        -1.24,
        5.22,
        3.41,
        [(1.45, 1.55, 0.24, 2.41, "entry")] + lights([-0.42, 3.74], 0.7, 2.44, 1.21),
    )
    face("E", 5.22, -7, -5.77, 3.41)
    face("S", -5.77, 5.22, 9.26, 3.45, lights([7.19], 0.74, 2.4, 2.62))
    # Loft sash windows in gable faces
    for x, y, z, yaw in [
        (-8.66, -0.66, 4.42, -pi / 2),
        (9.6, -1.67, 4.15, pi / 2),
        (-3.54, -6.16, 5.03, 0),
    ]:
        sash = Mesh()
        sash.box(-0.89, 0.89, -0.08, 0.01, 0, 1.54, "paint", trim)
        for t in [-0.4, 0.4]:
            sash.box(t - 0.36, t + 0.36, -0.11, -0.08, 0.1, 1.44, "glass", pane)
            if not lod:
                sash.box(t - 0.37, t + 0.37, -0.14, -0.11, 0.77, 0.84, "wood", trim)
        body.add(sash, (x, y, z), yaw)
    # Wide porch eyebrow and turned-in brackets
    roof(0.04, 5.47, 3.24, 6.96, 2.65, 3.38, 6.17, 0.04, 3.24)
    box(0.25, 2.98, 5.64, 6.96, -0.56, 0.143, "stone", "#968b7f")
    for x in [0.46, 2.82]:
        box(x - 0.08, x + 0.08, 6.61, 6.77, 0.14, 2.56, "wood", trim)
        if not lod:
            body.tube(
                (x, 6.67, 1.95), (x, 5.98, 2.55), 0.064, n=6, slot="wood", color=trim
            )
    box(3.96, 5.01, 3.23, 4.26, 3.23, 9.46, "brick", "#864f3d")
    box(3.88, 5.09, 3.15, 4.34, 9.46, 9.63, "stone", "#ada195")
    box(-0.97, 4.8, -8.77, -7.02, -0.53, 0.154, "wood", "#ae8c69")
    if not lod:
        for x in [-0.86, 4.69]:
            box(x - 0.06, x + 0.06, -8.71, -7.04, 1, 1.09, "wood", trim)
            for j in range(9):
                y = -8.64 + j * 0.19
                box(x - 0.027, x + 0.027, y - 0.028, y + 0.028, 0.15, 1, "wood", trim)
        for x in [-8, -1.55]:
            box(x - 0.06, x + 0.06, 7.71, 7.81, 0.03, 3.46, "metal", trim)

    m.add(body, yaw=0.077)
