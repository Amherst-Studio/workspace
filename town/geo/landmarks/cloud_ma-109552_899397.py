"""West track loft barn.
Measured ring and roof sections from 2024 3DEP. Uses inferred from the
Hadley inventory and aerials. All facade details designed. See out/research/ma-109552_899397.md.
"""

import math
import shapely as shp
from mesh import Mesh

NAME = "West track loft barn"
IDS = ["ma-109552_899397"]
SIDING, WALL, TRIM = "wood", "#89745b", "#c8b99a"
ACCENT, PANEL = "#485553", "#90724f"
COVER, ROOF = "roof_seam", "#c8c7c0"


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
                    bar(l, r, z + 0.25 * h, z + 0.25 * h + 0.03, 0.012)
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
                    for j in range(1, 12):
                        u = l + w * j / 12
                        bar(u - 0.022, u + 0.022, z + 0.04, t - 0.04, 0.001, "#576259", "wood")
                    bar(x - 0.043, x + 0.043, z, t, 0.053, TRIM)
                    for v in (z + 0.26, t - 0.26):
                        for u in (l + 0.02, r - 0.55):
                            bar(u, u + 0.53, v, v + 0.09, 0.074, "#343a36", "metal")
                    for u in (x - 0.15, x + 0.15):
                        bar(u - 0.035, u + 0.035, z + h * 0.39, z + h * 0.49, 0.09, "#272920", "metal")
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

    roof("x", -6.17, 6.17, [(-5.86, 5.44), (-1.08, 8.59), (5.83, 4.14)])
    wall(
        (5.96, -5.6),
        (5.96, 5.6),
        [(0, 5.58), (4.52, 8.56), (11.2, 4.27)],
        [
            (1.16, 1.71, 1.15, 1, "sash"),
            (4.61, 0.13, 3.82, 3.89, "bay"),
            (4.61, 4.73, 2.16, 2.04, "bay"),
            (7.91, 0.16, 0.98, 2.12, "entry"),
            (9.75, 1.76, 0.91, 0.83, "sash"),
        ],
        base=0.11,
    )
    wall((5.96, 5.6), (-5.96, 5.6), 4.27, [(x, 2.3, 1.43, 0.74, "vent") for x in (1.57, 4.45, 7.55, 10.36)])
    wall(
        (-5.96, 5.6),
        (-5.96, -5.6),
        [(0, 4.27), (6.68, 8.56), (11.2, 5.58)],
        [
            (1.89, 1.46, 1.3, 1.21, "sash"),
            (5.37, 0.15, 2.87, 3.15, "bay"),
            (9.48, 1.46, 1.31, 1.21, "sash"),
            (5.76, 5.24, 1.01, 1.54, "vent"),
            (7.64, 5.24, 1.01, 1.54, "vent"),
        ],
        base=0.13,
    )
    wall(
        (-5.96, -5.6),
        (5.96, -5.6),
        5.57,
        [(1.42, 0.17, 1, 2.24, "entry")] + [(x, 1.64, 1.25, 1.3, "sash") for x in (3.78, 6.76, 9.95)],
        base=0.14,
    )
    # Historic vertical plank joints on the high skirt.
    for j in range(26):
        x = -5.68 + j * 0.45
        model.box(x, x + 0.048, -5.64, -5.59, 3.17, 5.39, "wood", "#685845")
    model.box(-5.94, 5.94, -5.71, -5.59, 3.08, 3.19, "wood", TRIM)
    model.box(5.93, 6.69, -1.09, -0.88, 7.24, 7.48, "wood", "#574536")
    model.box(5.96, 6.17, -2.32, 0.35, 4.51, 4.67, "wood", TRIM)
    # Protect the loft sill and divide the upper plank field.
    model.box(5.94, 6.09, -5.6, 5.6, 4.14, 4.26, "wood", "#62513d")
    model.box(-6.04, -5.94, -5.6, 5.6, 4.14, 4.26, "wood", "#62513d")
    for x in (-5.81, 5.81):
        model.tube((x, 5.71, 0.17), (x, 5.71, 4.08), 0.073, slot="metal", color="#656565")
    if near:
        model.tube((6.5, -0.98, 6.91), (6.5, -0.98, 7.25), 0.034, slot="metal", color="#342f2b")
        model.tube((6.5, -1.03, 6.88), (6.5, -0.93, 6.88), 0.105, slot="metal", color="#443e34")
    m.add(model, yaw=0.019277)
