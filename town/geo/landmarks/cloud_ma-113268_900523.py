"""Agricultural parcel. Inferred high-clearance equipment shed, east loading apron.
Measured planes from USGS 3DEP. See out/research/ma-113268_900523.md for public sources.
Openings, finishes and entry details are designed.
"""

from math import pi
from mesh import Mesh

NAME = "cloud_ma-113268_900523"
IDS = ["ma-113268_900523"]
siding, wall, trim, cover, tiles, pane, door, bay = (
    "metal_panel",
    "#9b4437",
    "#e8dfc9",
    "roof_seam",
    "#d4d4cc",
    "#345160",
    "#25403e",
    "#c9c5b7",
)
module = 1.2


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
                    block(t - 0.06, t + 0.06, 0.02, height - 0.06, -0.057, 0.005, trim)
        body.add(w, pos, angle)

    def lights(xs, z=0.88, h=2.38, width=1.15):
        return [(x, width, z, h, "light") for x in xs]

    roof(-9.73, -15.88, 9.73, 15.88, 6.52, 7.88, 0, -9.73, 9.73)
    face(
        "E",
        9.38,
        -15.55,
        15.55,
        6.41,
        [(t, 5.3, 0.07, 5.15, "roll") for t in (-10.6, -3.6, 3.4)]
        + [(8, 1.1, 0.14, 2.27, "entry")]
        + lights([11.6], 1.13, 2.55, 2.65),
    )
    face(
        "W",
        -9.38,
        -15.55,
        15.55,
        6.41,
        lights([-12, -8, -4, 0, 4, 8, 12], 3.9, 5.25, 2.7)
        + [(-1, 1.1, 0.14, 2.3, "entry")],
    )
    face(
        "N",
        15.55,
        -9.38,
        9.38,
        6.41,
        [(-3.8, 6.3, 0.08, 5.35, "roll")] + lights([2, 6], 3.6, 4.9, 2.65),
    )
    face(
        "S",
        -15.55,
        -9.38,
        9.38,
        6.41,
        lights([-6, -2, 2, 6], 3.9, 5.36, 2.85) + [(6, 1.2, 0.18, 2.35, "entry")],
    )
    for x in [-9.44, 9.44]:
        box(x - 0.055, x + 0.055, -15.56, 15.56, 5.76, 5.94, "metal", trim)
    if not lod:
        for j in range(-15, 16):
            for y in [-15.85, 15.85]:
                body.tube(
                    (j * 0.62, 0, 7.89),
                    (j * 0.62, y, 6.54),
                    0.028,
                    n=5,
                    slot="metal",
                    color="#bbbdb9",
                )
        for y in [-13.62, -7, -0.18, 6.58]:
            body.tube(
                (10.1, y, -0.35),
                (10.1, y, 1.1),
                0.095,
                n=12,
                slot="metal",
                color="#db9b28",
            )
            box(9.39, 9.61, y - 0.14, y + 0.14, 5.38, 5.55, "metal", "#374147")
        for y in [-15.64, 15.64]:
            box(-9.37, 9.37, y - 0.09, y + 0.09, 6.18, 6.37, "metal", trim)
            for x in [-8.9, 8.9]:
                box(x - 0.08, x + 0.08, y - 0.07, y + 0.07, -0.22, 6.18, "metal", trim)

    m.add(body, yaw=-0.121)
