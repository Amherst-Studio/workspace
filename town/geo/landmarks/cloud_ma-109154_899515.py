"""Russell Queen Anne gallery.
Measured ring and roof sections from 2024 3DEP. Uses inferred from the
Hadley inventory and aerials. All facade details designed. See out/research/ma-109154_899515.md.
"""

import math
import shapely as shp
from mesh import Mesh

NAME = "Russell Queen Anne gallery"
IDS = ["ma-109154_899515"]
SIDING, WALL, TRIM = "clapboard", "#889a8d", "#f6e6c6"
ACCENT, PANEL = "#763d36", "#49594f"
COVER, ROOF = "roof_asphalt", "#444344"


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
                    for q in (0.66, 0.83):
                        bar(l, r, z + h * q - 0.018, z + h * q + 0.018, 0.014)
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

    roof("y", -5.63, 4.84, [(-3.33, 5.62), (1.24, 9.18), (4.18, 6.61)])
    roof("x", -5.16, 0.27, [(0.85, 6.23), (2.18, 8.05), (4.66, 6.24)])
    roof("x", -5.13, 4.1, [(4.51, 4.46), (5.83, 3.68)])
    roof("x", -3.33, 4.16, [(-6.78, 3.38), (-5.29, 3.99)])
    wall(
        (-3.13, -5.38),
        (3.96, -5.38),
        [(0, 5.74), (4.37, 9.14), (7.09, 6.74)],
        [
            (1.31, 0.43, 1.03, 2.28, "entry"),
            (3.94, 0.97, 1.12, 1.78, "sash"),
            (5.42, 0.97, 1.12, 1.78, "sash"),
            (1.32, 4.13, 1, 1.38, "sash"),
            (3.93, 4.15, 1.04, 1.57, "sash"),
            (5.41, 4.15, 1.04, 1.57, "sash"),
            (4.36, 6.68, 0.87, 1.21, "sash"),
        ],
    )
    wall(
        (3.96, -5.38),
        (3.96, 4.61),
        6.74,
        [(x, z, 1.06, 1.66, "sash") for x in (1.6, 4.85, 6.31, 8.69) for z in (1, 4.15)],
    )
    wall(
        (3.96, 4.61),
        (-3.13, 4.61),
        [(0, 6.74), (2.72, 9.14), (7.09, 5.74)],
        [(x, 4.65, 0.94, 1.16, "sash") for x in (1.31, 3.17, 5.64)],
    )
    wall(
        (-3.13, 1.02),
        (-3.13, -5.38),
        5.74,
        [(x, z, 0.94, 1.42, "sash") for x in (1.17, 4.84) for z in (1.1, 3.81)],
    )
    wall(
        (-5, 4.61),
        (-5, 1.02),
        [(0, 6.25), (2.43, 8), (3.59, 6.4)],
        [(1.74, z, 1.34, 1.65, "sash") for z in (0.92, 4.03)],
    )
    wall((-5, 1.02), (-3.13, 1.02), 6.39, [(0.94, z, 0.71, 1.42, "sash") for z in (1.12, 4.14)])
    wall((-3.13, 4.61), (-5, 4.61), 6.27, [(0.94, 4.66, 0.71, 1.14, "sash")])
    wall(
        (3.96, 5.66),
        (-5, 5.66),
        3.76,
        [(1.32, 0.19, 1, 2.13, "entry"), (4.71, 1.2, 1.48, 1.12, "sash"), (7.24, 1.2, 1, 1.12, "sash")],
    )
    wall((-5, 5.66), (-5, 4.61), [(0, 3.76), (1.05, 4.38)], [(0.5, 1.4, 0.49, 0.9, "sash")])
    wall((3.96, 4.61), (3.96, 5.66), [(0, 4.38), (1.05, 3.76)], [(0.53, 1.4, 0.49, 0.9, "sash")])
    model.box(-3.16, 4, -5.49, -5.37, 5.91, 6.07, "wood", ACCENT)
    for j in range(24):
        x = -0.61 + j * 0.171
        model.box(x, x + 0.043, -6.34, -6.29, 0.39, 1.23, "wood", TRIM, skip="d")
    model.box(-0.86, 3.81, -6.4, -6.24, 1.21, 1.3, "wood", ACCENT)
    # Open gallery along the low survey strip.
    model.box(-3.13, 3.96, -6.47, -5.38, -1.2, 0.31, "wood", PANEL)
    model.box(-3.13 - 0.06, 3.96 + 0.06, -6.47 - 0.06, -5.38, 0.31, 0.39, "wood", TRIM)
    for x in (-2.95, -0.81, 1.48, 3.78):
        model.box(x - 0.08, x + 0.08, -6.47 + 0.08, -6.47 + 0.24, 0.39, 3.36, "wood", TRIM)
        if near:
            for z in [0.4, 3.36 - 0.32]:
                model.box(x - 0.13, x + 0.13, -6.47 + 0.03, -6.47 + 0.29, z, z + 0.23, "wood", ACCENT)
    model.box(-3.13, 3.96, -6.47 + 0.06, -6.47 + 0.26, 3.36 - 0.14, 3.36 + 0.08, "wood", TRIM)
    for j in range(2):
        model.box(
            -1.82 - 0.8,
            -1.82 + 0.8,
            -6.47 - 0.7 + j * 0.32,
            -6.47 - 0.38 + j * 0.32,
            -0.4,
            0.13 + j * 0.13,
            "stone",
            "#978e81",
        )
    # Fan brackets at the gallery posts.
    if near:
        for x, d in [(-2.95, 1), (-0.81, -1), (-0.81, 1), (1.48, -1), (1.48, 1), (3.78, -1)]:
            model.tube((x, -6.31, 2.81), (x + 0.43 * d, -6.31, 3.26), 0.052, n=6, slot="wood", color=TRIM)
    for y in (-5.14, 4.31):
        model.tube((4.05, y, 0.09), (4.05, y, 6.53), 0.053, slot="metal", color=ACCENT)
    m.add(model, yaw=0.26514)
