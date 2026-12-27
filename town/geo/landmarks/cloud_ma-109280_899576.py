"""Russell green saltbox carriage shed.
Measured ring and roof sections from 2024 3DEP. Uses inferred from the
Hadley inventory and aerials. All facade details designed. See out/research/ma-109280_899576.md.
"""

import math
import shapely as shp
from mesh import Mesh

NAME = "Russell green saltbox carriage shed"
IDS = ["ma-109280_899576"]
SIDING, WALL, TRIM = "wall_shingle", "#bfa87b", "#e6dfc9"
ACCENT, PANEL = "#385647", "#655340"
COVER, ROOF = "roof_seam", "#477564"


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
                    bar(x - 0.32, x - 0.29, z, t, 0.016)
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
                    for j in range(4):
                        u = l + 0.13 + j * w / 4
                        f.box(u, u + 0.47, 0.011, 0.087, t - 0.61, t - 0.18, "glass", "#364a55")
                        for v in (0.11, 0.74, 1.37):
                            bar(u, u + 0.48, z + v, z + v + 0.40, 0.018, ACCENT, "wood")
                    for j in range(1, 4):
                        bar(l, r, z + j * h / 4 - 0.023, z + j * h / 4 + 0.023, 0.041, TRIM)
                    bar(x - 0.17, x + 0.17, z + 0.59, z + 0.65, 0.08, "#343431", "metal")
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

    roof("x", -4.99, 4.99, [(-5.7, 3.18), (-2.01, 5.79), (2.44, 2.77), (5.71, 2.32)])
    wall(
        (-4.79, -5.46),
        (4.79, -5.46),
        3.33,
        [(2.01, 0.13, 2.96, 2.52, "bay"), (5.43, 0.13, 2.96, 2.52, "bay"), (8.25, 0.16, 1, 2.13, "entry")],
        base=0.1,
    )
    wall(
        (4.79, -5.46),
        (4.79, 5.46),
        [(0, 3.34), (3.45, 5.78), (7.9, 2.76), (10.92, 2.35)],
        [
            (1.73, 1, 1.17, 1.09, "sash"),
            (3.44, 3.65, 0.95, 0.91, "vent"),
            (5.46, 1, 1.17, 1.09, "sash"),
            (9.38, 1.04, 0.72, 0.68, "vent"),
        ],
    )
    wall((4.79, 5.46), (-4.79, 5.46), 2.35, [(x, 1.14, 1.39, 0.65, "sash") for x in (2.02, 3.74, 7.31)])
    wall(
        (-4.79, 5.46),
        (-4.79, -5.46),
        [(0, 2.35), (3.02, 2.76), (7.47, 5.78), (10.92, 3.34)],
        [
            (1.4, 1.12, 1, 0.67, "sash"),
            (4.32, 0.17, 0.98, 2.09, "entry"),
            (7.47, 3.27, 1.49, 1.27, "sash"),
            (8.6, 0.97, 1.4, 1.15, "sash"),
        ],
    )
    model.box(-4.91, 4.91, -5.64, -5.43, 2.89, 3.11, "wood", TRIM)
    for x in (-4.67, 4.67):
        model.tube((x, -5.61, 0.19), (x, -5.61, 2.92), 0.056, slot="metal", color=ACCENT)
    if near:
        for x in (-4.23, -1.36, -0.81, 2.08):
            model.box(x - 0.09, x + 0.09, -5.61, -5.49, 0.05, 0.41, "metal", "#595951")
    m.add(model, yaw=0.159315)
