"""Russell west wing and kitchen ell.
Measured ring and roof sections from 2024 3DEP. Uses inferred from the
Hadley inventory and aerials. All facade details designed. See out/research/ma-109328_899557.md.
"""

import math
import shapely as shp
from mesh import Mesh

NAME = "Russell west wing and kitchen ell"
IDS = ["ma-109328_899557"]
SIDING, WALL, TRIM = "clapboard", "#c6a768", "#f2ecd9"
ACCENT, PANEL = "#374858", "#985d43"
COVER, ROOF = "roof_asphalt", "#544e49"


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
                    bar(l, r, z + 0.75 * h, z + 0.75 * h + 0.03, 0.01)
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

    # The high western return dies into the steep main pitch.
    roof("y", -7.59, 2.03, [(-2.9, 7.23), (-0.49, 9.13), (3.32, 6.03)])
    roof("x", -6.31, -1.83, [(-1.33, 7.14), (-0.72, 7.61), (3.24, 5.38)])
    roof("x", -0.12, 4.73, [(1.77, 4.05), (7.91, 2.73)], "#777d73")
    roof("x", -2.86, 3.21, [(-8.67, 3.06), (-7.26, 3.62)])
    wall(
        (-2.69, -7.34),
        (3.08, -7.34),
        [(0, 7.38), (2.2, 9.09), (5.77, 6.2)],
        [
            (1.05, 1, 1, 1.65, "sash"),
            (2.45, 1, 1, 1.65, "sash"),
            (4.62, 0.36, 1.08, 2.24, "entry"),
            (1.07, 4.09, 1.04, 1.53, "sash"),
            (2.49, 4.09, 1.04, 1.53, "sash"),
            (4.62, 4.16, 0.88, 1.37, "sash"),
            (2.2, 6.87, 0.79, 1.08, "sash"),
        ],
    )
    wall(
        (3.08, -7.34),
        (3.08, 1.86),
        6.19,
        [(x, z, 1.04, 1.55, "sash") for x in (1.5, 4.3, 7.72) for z in (0.95, 3.99)],
    )
    wall(
        (3.08, 1.86),
        (-2.69, 1.86),
        [(0, 6.19), (3.57, 9.09), (5.77, 7.37)],
        [(1.34, 4.45, 0.98, 1.24, "sash"), (3.6, 6.29, 1, 1.37, "sash")],
    )
    wall(
        (-2.69, -1.12),
        (-2.69, -7.34),
        7.37,
        [(x, z, 1.12, 1.65, "sash") for x in (1.34, 4.83) for z in (1, 4.13)],
    )
    wall(
        (-6.09, -1.12),
        (-2.69, -1.12),
        7.26,
        [(1.71, z, 1.18, 1.65, "sash") for z in (1, 4.13)],
        "wall_shingle",
        "#aa784c",
    )
    wall(
        (-6.09, 3.07),
        (-6.09, -1.12),
        [(0, 5.46), (3.79, 7.59), (4.19, 7.24)],
        [(1.31, 1.06, 1, 1.52, "sash"), (2.82, 1.06, 1, 1.52, "sash"), (2.58, 3.9, 1.14, 1.53, "sash")],
        "wall_shingle",
        "#aa784c",
    )
    wall(
        (-1.85, 3.07),
        (-6.09, 3.07),
        5.46,
        [(x, z, 0.85, 1.24, "sash") for x in (1.14, 3.21) for z in (1.19, 3.79)],
    )
    wall((-1.85, 1.86), (-1.85, 3.07), [(0, 6.15), (1.21, 5.46)], [(0.61, 2.42, 0.58, 1.15, "sash")])
    wall(
        (0.02, 7.67),
        (0.02, 1.86),
        [(0, 2.77), (5.81, 4.01)],
        [(1.32, 1.06, 0.98, 1.18, "sash"), (3.88, 0.23, 0.97, 2.06, "entry")],
    )
    wall(
        (4.53, 1.86),
        (4.53, 7.67),
        [(0, 4.01), (5.81, 2.77)],
        [(x, 1.14, 1.05, 1.17, "sash") for x in (1.76, 3.17, 4.68)],
    )
    wall(
        (4.53, 7.67),
        (0.02, 7.67),
        2.77,
        [(1.17, 0.24, 0.98, 2.1, "entry"), (3.09, 1.19, 1.19, 1.01, "sash")],
    )
    wall((3.08, 1.86), (4.53, 1.86), 4.01, [(0.73, 1.3, 0.72, 1.03, "sash")])
    model.box(-2.75, 3.09, -7.48, -7.32, 5.97, 6.12, "wood", TRIM)
    model.box(-2.7, 3.09, -8.49, -7.32, -1.17, 0.29, "brick", "#955f4b")
    for x in (-2.5, 0.69, 2.9):
        model.box(x - 0.17, x + 0.17, -8.45, -8.11, 0.29, 1.04, "brick", "#93523a")
        model.tube((x, -8.28, 1.04), (x, -8.28, 3.12), 0.139, 0.088, n=8, slot="wood", color=TRIM)
    for z in (0.52, 0.97):
        model.box(-2.42, 0.6, -8.33, -8.22, z, z + 0.085, "wood", ACCENT)
    for j in range(14):
        x = -2.25 + j * 0.21
        model.box(x, x + 0.047, -8.3, -8.25, 0.56, 1.02, "wood", TRIM)
    model.box(1.17, 2.71, -8.86, -8.47, -0.39, 0.16, "stone", "#867e71")
    # Close the exposed cheek above the lower western roof.
    model.poly([(-2.69, 1.86, 5.86), (-2.69, -0.48, 7.36), (-2.69, 1.86, 7.36)], "clapboard", WALL)
    model.box(-2.73, 3.13, -8.51, -8.38, 2.9, 3.06, "wood", TRIM)
    for x in (-2.5, 0.69, 2.9):
        model.box(x - 0.145, x + 0.145, -8.425, -8.135, 2.84, 3.04, "wood", ACCENT)
    for x in (0.14, 4.38):
        model.tube((x, 7.77, 0.14), (x, 7.77, 2.62), 0.056, slot="metal", color=TRIM)
    m.add(model, yaw=0.223938)
