"""Bay Road recessed professional court.
Measured ring and roof sections from 2024 3DEP. Uses inferred from the
Hadley inventory and aerials. All facade details designed. See out/research/ma-109082_899135.md.
"""

import math
import shapely as shp
from mesh import Mesh

NAME = "Bay Road recessed professional court"
IDS = ["ma-109082_899135"]
SIDING, WALL, TRIM = "clapboard", "#b7ad97", "#eee4cd"
ACCENT, PANEL = "#28483e", "#406153"
COVER, ROOF = "roof_asphalt", "#705749"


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
                    for q in (0.25, 0.75):
                        bar(l, r, z + h * q - 0.015, z + h * q + 0.015, 0.014)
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

    # Raised office block with lower flanking sheds and a perpendicular return.
    roof("x", -8.43, 7.38, [(-2.63, 5.55), (2.12, 7.89), (6.5, 5.74)])
    roof("y", -2.65, 6.46, [(-12.91, 2.96), (-8.18, 4.5)])
    roof("y", -10.28, -2.31, [(1.37, 2.91), (5.68, 5.21), (9.55, 3.31)])
    roof("y", -2.31, 6.46, [(7.09, 4.42), (9.55, 3.31)])
    wall(
        (-8.22, -2.43),
        (7.16, -2.43),
        5.68,
        [(x, 0.82, 1.24, 1.64, "sash") for x in (1.18, 3.38, 7.05, 8.88)]
        + [(5.23, 0.16, 1.14, 2.25, "entry")]
        + [(x, 3.62, 1.04, 1.27, "sash") for x in (1.18, 3.38, 5.23, 7.05, 8.88, 11.3, 13.9)],
    )
    wall(
        (7.16, 6.28),
        (-8.22, 6.28),
        5.77,
        [(x, z, 1.28, 1.35, "sash") for x in (1.56, 4.02, 6.53, 9.1, 11.61, 13.84) for z in (0.95, 3.64)],
    )
    wall(
        (-8.22, 6.28),
        (-8.22, -2.43),
        [(0, 5.79), (4.16, 7.85), (8.71, 5.62)],
        [(4.14, 5.05, 1.35, 1.63, "sash")],
    )
    wall(
        (7.16, -2.43),
        (7.16, 6.28),
        [(0, 5.62), (4.55, 7.85), (8.71, 5.79)],
        [(x, 4.83, 0.91, 1.34, "sash") for x in (3.38, 5.5)],
    )
    wall((-12.68, 6.28), (-12.68, -2.43), 3.02, [(x, 0.94, 1.38, 1.37, "sash") for x in (1.7, 4.46, 7)])
    wall(
        (-12.68, -2.43),
        (-8.22, -2.43),
        [(0, 3.02), (4.46, 4.46)],
        [(x, 0.85, 1.27, 1.61, "sash") for x in (1.4, 3.04)],
    )
    wall((-8.22, 6.28), (-12.68, 6.28), [(0, 4.46), (4.46, 3.02)], [(2.28, 0.17, 1, 2.13, "entry")])
    wall((9.32, 6.28), (7.16, 6.28), [(0, 3.4), (2.16, 4.37)], [(1.08, 1.24, 0.8, 1.1, "sash")])
    wall(
        (1.6, -10.08),
        (9.32, -10.08),
        [(0, 3.02), (4.08, 5.18), (7.72, 3.4)],
        [(x, 0.82, 1.29, 1.61, "sash") for x in (1.62, 3.86, 6.12)] + [(4.08, 3.25, 0.79, 0.94, "sash")],
    )
    wall((1.6, -2.43), (1.6, -10.08), 3.02, [(x, 0.94, 1.12, 1.42, "sash") for x in (1.44, 3.54, 6.24)])
    wall(
        (9.32, -10.08),
        (9.32, 6.28),
        3.4,
        [(x, 1, 1.14, 1.43, "sash") for x in (1.54, 4.08, 6.32, 10.64, 13.03, 14.98)]
        + [(8.55, 0.14, 1, 2.14, "entry")],
    )
    roof("x", -4.56, -1.43, [(-3.86, 2.71), (-2.41, 3.24)])
    for x in (-4.31, -1.68):
        model.box(x - 0.105, x + 0.105, -3.73, -3.52, -0.44, 2.68, "wood", TRIM)
        model.box(x - 0.16, x + 0.16, -3.78, -3.47, -0.49, 0.34, "brick", "#864e3c")
    model.box(-4.55, -1.43, -3.91, -2.58, -0.65, 0.1, "brick", "#966551")
    model.box(-4.22, -1.76, -4.24, -3.91, -0.65, -0.05, "stone", PANEL)
    # Deep horizontal trim and rain leaders at the two lower eaves.
    for x in (-12.78, 9.44):
        y0 = -2.43 if x < 0 else -10.08
        model.box(
            x - 0.08, x + 0.08, y0, 6.33, 2.85 if x < 0 else 3.19, 3 if x < 0 else 3.33, "metal", TRIM
        )
        if near:
            for y in (y0 + 0.29, 5.92):
                model.tube((x, y, 0.12), (x, y, 2.94 if x < 0 else 3.26), 0.055, slot="metal", color=TRIM)
    model.box(-8.21, 7.13, -2.51, -2.42, 3.31, 3.46, "paint", TRIM)
    m.add(model, yaw=-0.36205)
