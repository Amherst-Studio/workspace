"""Bay field bank of sliding doors.
Measured ring and roof sections from 2024 3DEP. Uses inferred from the
Hadley inventory and aerials. All facade details designed. See out/research/ma-109555_899094.md.
"""

import math
import shapely as shp
from mesh import Mesh

NAME = "Bay field bank of sliding doors"
IDS = ["ma-109555_899094"]
SIDING, WALL, TRIM = "board_batten", "#924938", "#e0cda8"
ACCENT, PANEL = "#70392e", "#9c6447"
COVER, ROOF = "roof_seam", "#bbbcb9"


def build(b, lod, m, pieces):
    model = Mesh()
    near = lod == 0

    def roof(axis, start, end, section, color=ROOF):
        # Section coordinates are perpendicular to the ridge.
        for (a, h), (c, k) in zip(section, section[1:]):
            pts = [(start, a, h), (end, a, h), (end, c, k), (start, c, k)]
            if axis == "y":
                pts = [(y, x, z) for x, y, z in reversed(pts)]
            model.poly(pts, COVER, color)
            below = [(x, y, z - 0.13) for x, y, z in pts]
            model.poly(below[::-1], "wood", TRIM)
            for j in range(4):
                if j % 2 or (j == 0 and a == section[0][0]) or (j == 2 and c == section[-1][0]):
                    model.poly([below[j], below[(j + 1) % 4], pts[(j + 1) % 4], pts[j]], "paint", TRIM)

    def wall(start, end, profile, openings, finish=SIDING, color=WALL, base=0.18):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        f = Mesh()
        if isinstance(profile, (float, int)):
            profile = [(0, profile), (length, profile)]
        face = shp.Polygon([(0, base), (length, base), *reversed(profile)])
        f.poly([(0, 0, -1.2), (length, 0, -1.2), (length, 0, base), (0, 0, base)], "stone", "#827c71")
        for x, z, w, h, kind in openings:
            l, r, t = x - w / 2, x + w / 2, z + h
            face = face.difference(shp.box(l, z, r, t))

            def bar(a, b, c, d, depth=0.065, tint=TRIM, slot="paint"):
                f.box(a, b, -depth, 0.115, c, d, slot, tint, skip="b")

            if near:
                for u in [l, r]:
                    bar(u - 0.054, u + 0.054, z, t)
                bar(l - 0.09, r + 0.09, t, t + 0.10, 0.085)
                bar(l - 0.08, r + 0.08, z - 0.075, z, 0.14)
            if kind == "sash":
                f.box(l, r, 0.085 if near else 0, 0.12, z, t, "glass", "#364f5b", skip="lrudb")
                if near:
                    bar(l, r, z + h * 0.49, z + h * 0.53, 0.025, ACCENT)
                    bar(x - 0.019, x + 0.019, z, t, 0.012)
                    bar(l, r, z + 0.21, z + 0.24, 0.012)
            elif kind == "entry":
                f.box(l, r, 0.075 if near else 0, 0.13, z, t, "wood", ACCENT)
                if near:
                    f.box(l + 0.14, r - 0.14, 0.039, 0.08, z + 0.94, t - 0.15, "glass", "#354953")
                    bar(l + 0.1, r - 0.1, z + 0.85, z + 0.94, 0.02, ACCENT)
                    for u in [x - 0.19, x + 0.19]:
                        bar(u - 0.12, u + 0.12, z + 0.14, z + 0.73, 0.006, PANEL, "wood")
                    bar(r - 0.16, r - 0.1, z + 0.94, z + 1.12, 0.06, "#bc9455", "metal")
                    bar(r + 0.19, r + 0.40, t - 0.42, t - 0.14, 0.18, "#493e34", "metal")
                    bar(r + 0.22, r + 0.37, t - 0.38, t - 0.18, 0.20, "#ffe3ab")
                    f.box(l - 0.24, r + 0.24, -0.52, 0.05, -0.58, z - 0.02, "concrete", "#a69c87")
            elif kind == "vent":
                f.box(l, r, 0.07 if near else 0, 0.14, z, t, "wood", "#292822")
                if near:
                    for j in range(7):
                        bar(
                            l + 0.02, r - 0.02, z + 0.025 + j * h / 7, z + (j + 0.57) * h / 7, 0.025, ACCENT
                        )
            elif kind == "bay":
                f.box(l, r, 0.08 if near else 0, 0.14, z, t, "wood", ACCENT)
                if near:
                    bar(x - 0.044, x + 0.044, z, t, 0.035, TRIM)
                    for v in (z + 0.28, t - 0.28):
                        bar(l + 0.05, r - 0.05, v, v + 0.1, 0.055, TRIM)
                    for u in (l + 0.14, r - 0.14):
                        f.tube(
                            (u, -0.03, z + 0.37), (x, -0.03, t - 0.29), 0.059, n=4, slot="wood", color=TRIM
                        )
                    for u in (x - 0.15, x + 0.15):
                        bar(u - 0.024, u + 0.024, z + 1, z + 1.28, 0.12, "#353532", "metal")
        for tri in shp.get_parts(shp.constrained_delaunay_triangles(face)):
            p = shp.orient_polygons(tri).exterior.coords
            f.poly([(x, 0, z) for x, z in list(p)[:3]], finish, color)
        if near:
            for x, h in (profile[0], profile[-1]):
                f.box(
                    max(0, x - 0.115),
                    min(length, x + 0.115),
                    -0.045,
                    0.02,
                    base,
                    h - 0.12,
                    "paint",
                    TRIM,
                    skip="dulr",
                )
        model.add(f, (*start, 0), math.atan2(dy, dx))

    # Long shed pitch breaks at the south eave and continues over the ell.
    roof("x", -8.56, 7.06, [(1.25, 8.46), (7.31, 4.59)])
    roof("x", -8.56, 7.06, [(-4.17, 5.13), (1.25, 8.46)], "#605c54")
    roof("x", -0.48, 7.06, [(-9.51, 3.05), (-4.17, 5.13)], "#605c54")
    wall(
        (6.82, -9.33),
        (6.82, 7.02),
        [(0, 3.1), (5.16, 5.12), (10.58, 8.44), (16.35, 4.72)],
        [
            (2.09, 0.12, 2.72, 2.69, "bay"),
            (5.1, 0.15, 1, 2.12, "entry"),
            (10.34, 0.11, 4.74, 4.19, "bay"),
            (10.6, 5.63, 1.55, 1.34, "vent"),
            (14.49, 1.66, 1, 1.13, "sash"),
        ],
        base=0.1,
    )
    wall(
        (6.82, 7.02),
        (-8.32, 7.02),
        4.73,
        [(x, 2.37, 1.59, 1.08, "sash") for x in (2.02, 5.73, 9.31, 13.08)],
    )
    wall(
        (-8.32, 7.02),
        (-8.32, -3.96),
        [(0, 4.73), (5.77, 8.44), (10.98, 5.24)],
        [(x, 1.54, 1.11, 1.37, "sash") for x in (1.79, 9.11)]
        + [(5.7, 4.75, 1.96, 2, "vent"), (5.7, 0.15, 3.04, 3.4, "bay")],
        base=0.12,
    )
    wall(
        (-8.32, -3.96),
        (-0.33, -3.96),
        5.24,
        [(1.31, 0.13, 1, 2.18, "entry"), (5.13, 0.14, 3.8, 3.79, "bay")],
        base=0.11,
    )
    wall((-0.33, -3.96), (-0.33, -9.33), [(0, 5.22), (5.37, 3.1)], [(2.6, 1.32, 1.53, 1.1, "sash")])
    wall(
        (-0.33, -9.33),
        (6.82, -9.33),
        3.11,
        [(1.68, 1.46, 1.45, 0.87, "sash"), (4.96, 0.14, 2.79, 2.44, "bay")],
        base=0.12,
    )
    for x in (-8.06, -4.71, -1.23, 2.01, 5.91):
        model.box(x - 0.06, x + 0.06, 7.01, 7.12, 0.24, 4.54, "wood", ACCENT)
    model.box(6.8, 7.01, -2.01, 5.77, 4.5, 4.66, "metal", "#4c4b47")
    if near:
        for y in (-2.28, 3.92):
            model.box(6.81, 7.07, y - 0.11, y + 0.11, -0.18, 0.83, "metal", "#534f46")
        for y in (-0.71, 2.87):
            model.box(6.87, 7.13, y - 0.09, y + 0.09, 4.31, 4.56, "metal", "#292e2e")
    m.add(model, yaw=0.022524)
