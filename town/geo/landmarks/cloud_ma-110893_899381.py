"""Gable-end Colonial. Tall south return, narrow link and lower northern ridge from survey. Designed barn-red gable and side porch."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-110893_899381"
IDS = ["ma-110893_899381"]
siding = "clapboard"
wall, trim, roof, door = "#9c5041", "#eee3cc", "#554e49", "#254441"
split, divided = 0.52, False


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box

    def ridge(axis, start, end, low, peak, high, left, top, right, finish=roof, base=None):
        """Sweep two measured planes along the ridge. Close both rakes."""

        def point(u, v, h):
            return (u, v, h) if axis == "x" else (v, u, h)

        def face(points, mat, color):
            house.poly(points if axis == "x" else points[::-1], mat, color)

        floor = min(left, right) - 0.15 if base is None else base
        for u, sign in ((start, -1), (end, 1)):
            for v, h, w, k in ((low, left, peak, top), (peak, top, high, right)):
                pts = [point(u, v, floor), point(u, w, floor), point(u, w, k), point(u, v, h)]
                face(pts if sign == 1 else pts[::-1], siding, wall)
        for v, h, w, k in ((low, left, peak, top), (peak, top, high, right)):
            slope = (k - h) / (w - v)
            if v == low:
                v -= 0.17
                h -= 0.17 * slope
            else:
                w += 0.17
                k += 0.17 * slope
            a, c = start - 0.15, end + 0.15
            panel = [point(a, v, h), point(c, v, h), point(c, w, k), point(a, w, k)]
            underside = [(x, y, z - 0.12) for x, y, z in panel]
            face(panel, "roof_asphalt", finish)
            face(underside[::-1], "paint", trim)
            for j in range(4):
                face([underside[j - 1], underside[j], panel[j], panel[j - 1]], "paint", trim)

    def elevation(side, plane, lo, hi, height, openings, material=siding, color=wall):
        """Opening centres are in plan coordinates. Cut reveals between jambs."""
        f = Mesh()
        block = f.box
        sense = 1 if side in "SE" else -1
        lo, hi = sorted([sense * lo, sense * hi])
        block(lo, hi, 0, 0.19, -1.25, 0.19, "concrete", "#938d80")
        block(lo, hi, -0.055, 0.10, height - 0.16, height, "paint", trim)
        cuts = [lo, hi]
        bays = []
        for center, width, z, h, kind in openings:
            a, c = sense * center - width / 2, sense * center + width / 2
            assert lo < a < c < hi, (side, plane, center)
            bays.append((a, c, z, z + h, kind))
            cuts.extend([a, c])
        cuts = sorted(set(cuts))
        for x, y in zip(cuts, cuts[1:]):
            bottom = 0.19
            for a, c, z, t, kind in sorted(bays, key=lambda row: row[2]):
                if a <= x and c >= y:
                    if z > bottom:
                        block(x, y, 0, 0.16, bottom, z, material, color, "lrbdu")
                    bottom = t
            if bottom < height:
                block(x, y, 0, 0.16, bottom, height, material, color, "lrbdu")
        for a, c, z, t, kind in bays:
            mid = (a + c) / 2
            entry = kind == "door"
            garage = kind == "bay"
            pane = door if entry else trim if garage else "#354958"
            block(a, c, 0.085, 0.14, z, t, "wood" if entry or garage else "glass", pane, "lrdbu")
            if lod:
                block(a - 0.06, c + 0.06, -0.045, 0.03, t, t + 0.075, "paint", trim, "lrbdu")
                continue
            for x in [a, c]:
                block(x - 0.046, x + 0.046, -0.06, 0.12, z, t, "wood", trim)
            block(a - 0.085, c + 0.085, -0.085, 0.12, t, t + 0.10, "wood", trim)
            block(
                a - 0.072,
                c + 0.072,
                -0.115,
                0.12,
                z - 0.055,
                z + 0.035,
                "stone" if entry else "wood",
                trim,
            )
            if entry:
                ground = -0.19 if side == "W" else 0
                # Half-glazed nine-light leaf.
                block(a + 0.12, c - 0.12, 0.04, 0.09, t - 1.05, t - 0.14, "glass", "#30424d")
                for x in [mid - 0.12, mid + 0.12]:
                    block(x - 0.016, x + 0.016, 0.014, 0.048, t - 1.06, t - 0.13, "wood", door)
                    block(x - 0.093, x + 0.093, 0.052, 0.09, z + 0.14, z + 0.85, "wood", door)
                for y in [t - 0.75, t - 0.45]:
                    block(a + 0.12, c - 0.12, -0.005, 0.046, y, y + 0.033, "wood", door)
                block(c - 0.143, c - 0.085, -0.009, 0.09, z + 0.88, z + 1.07, "metal", "#af8843")
                f.tube(
                    (c - 0.114, 0, z + 0.96),
                    (c - 0.114, -0.078, z + 0.96),
                    0.038,
                    slot="metal",
                    color="#ce9f50",
                )
                for j in range(round((z - 0.05 - ground) / 0.16) + 1):
                    block(
                        a - 0.31,
                        c + 0.31,
                        -0.85 - j * 0.29,
                        0.01,
                        -1.21,
                        z - 0.063 - j * 0.16,
                        "stone",
                        "#999385",
                    )
                block(a - 0.32, a - 0.19, -0.16, 0.01, t - 0.43, t - 0.16, "lit_glass", "#edd29a")
                block(a - 0.35, a - 0.16, -0.19, 0.015, t - 0.16, t - 0.10, "metal", "#373633")
            elif garage:
                # Tapered concrete apron at the vehicle threshold.
                block(a, c, -0.19, 0.04, -1.18, z - 0.06, "concrete", "#938d80")
                f.poly(
                    [(a, -1.48, -0.14), (c, -1.48, -0.14), (c, -0.19, z - 0.06), (a, -0.19, z - 0.06)],
                    "concrete",
                    "#9d978d",
                )
                for x, order in [(a, 1), (c, -1)]:
                    f.poly(
                        [(x, -1.48, -0.14), (x, -0.19, -0.14), (x, -0.19, z - 0.06)][::-order],
                        "concrete",
                        "#938d80",
                    )
                for j in range(1, 5):
                    y = z + j * (t - z) / 5
                    block(a + 0.05, c - 0.05, 0.046, 0.088, y, y + 0.026, "metal", "#69675d")
                for j in range(4):
                    x = a + 0.12 + (c - a - 0.16) * j / 4
                    block(x, x + (c - a) / 4 - 0.19, 0.042, 0.09, t - 0.38, t - 0.11, "glass", "#42515a")
            else:
                for j in range(1, kind):
                    x = a + j * (c - a) / kind
                    block(x - 0.033, x + 0.033, -0.02, 0.096, z, t, "wood", trim)
                block(
                    a,
                    c,
                    0.006,
                    0.089,
                    z + (t - z) * split - 0.025,
                    z + (t - z) * split + 0.025,
                    "wood",
                    trim,
                )
                if divided:
                    for j in range(kind):
                        for d in (1 / 3, 2 / 3):
                            x = a + (j + d) * (c - a) / kind
                            block(x - 0.012, x + 0.012, 0.038, 0.088, z, t, "wood", trim)
                    for y in [z + 0.25 * (t - z), z + 0.75 * (t - z)]:
                        block(a, c, 0.027, 0.084, y - 0.012, y + 0.012, "wood", trim)
        if not lod:
            for x in (lo + 0.055, hi - 0.055):
                block(x - 0.055, x + 0.055, -0.047, 0.024, 0.19, height - 0.16, "paint", trim)
            block(lo, hi, -0.035, 0.025, 0.19, 0.27, "wood", trim)
        house.add(
            f,
            (0, plane, 0) if side in "NS" else (plane, 0, 0),
            dict(S=0, N=pi, E=pi / 2, W=-pi / 2)[side],
        )

    ridge("x", -7.2, 4.08, -9.05, -5.32, -1.73, 5.24, 6.9, 5.19)
    ridge("y", -1.73, 3.54, -2.48, 0.73, 4.08, 2.86, 5.39, 2.78, "#625851")
    ridge("y", 3.54, 10.93, -3.8, -0.02, 4.08, 2.65, 5.77, 2.51)
    ridge("x", 4.08, 7.58, -3.93, -1.91, 0.7, 3.07, 4.31, 2.81)
    elevation(
        "W",
        -7.2,
        -9.05,
        -1.73,
        5.06,
        [(-7.72, 1, 0.36, 2.13, "door"), (-5.26, 1.12, 0.84, 1.53, 1), (-3.06, 1.12, 0.84, 1.53, 1)]
        + [(y, 1, 3.19, 1.48, 1) for y in [-7.72, -5.26, -3.06]],
    )
    # Broad return cornice and attic louver.
    box(-7.4, -7.18, -9.18, -1.6, 4.91, 5.09, "wood", trim)
    box(-7.28, -7.19, -5.77, -4.87, 5.38, 6.18, "wood", trim)
    for j in range(6):
        box(-7.33, -7.27, -5.7, -4.94, 5.45 + 0.11 * j, 5.51 + 0.11 * j, "metal", "#564638")
    box(-8.49, -7.17, -8.88, -6.47, 2.71, 2.87, "roof_seam", "#454039")
    for y in [-8.71, -6.66]:
        box(-8.41, -8.26, y - 0.075, y + 0.075, -1.2, 2.72, "wood", trim)
        box(-8.46, -8.21, y - 0.125, y + 0.125, -1.21, 0.68, "brick", "#864737")
        box(-8.47, -8.2, y - 0.14, y + 0.14, 0.68, 0.78, "stone", "#b4a993")
    elevation(
        "S",
        -9.05,
        -7.2,
        4.08,
        5.14,
        [(x, 1.06, z, 1.39, 1) for x in [-5.68, -2.93, 0.15, 2.82] for z in [0.92, 3.23]],
    )
    elevation(
        "E", 4.08, -9.05, -3.93, 5.09, [(y, 0.98, z, 1.31, 1) for y in [-7.69, -5.32] for z in [1, 3.21]]
    )
    elevation("E", 4.08, -3.93, -1.73, 5.08, [])
    elevation("N", -1.73, -7.2, -2.48, 5.08, [(-5.03, 2.16, 0.9, 1.44, 2), (-5.06, 1.12, 3.29, 1.28, 1)])
    elevation("N", -1.73, -2.48, 4.08, 5.08, [])
    elevation(
        "W",
        -2.48,
        -1.73,
        3.54,
        2.72,
        [(0.06, 0.96, 0.27, 2.08, "door"), (2.16, 1.47, 1, 1.35, 2)],
        "board_batten",
        "#b68a66",
    )
    elevation("S", 3.54, -3.8, -2.48, 2.55, [(-3.13, 0.69, 1.11, 1.12, 1)])
    elevation(
        "W", -3.8, 3.54, 10.93, 2.54, [(5.48, 2.85, 0.19, 2.12, "bay"), (9.01, 2.85, 0.19, 2.12, "bay")]
    )
    elevation("N", 10.93, -3.8, 4.08, 2.44, [(-2.21, 1.06, 1.14, 1.09, 1), (2.4, 1.06, 1.14, 1.09, 1)])
    # High barn window above the brick projection.
    box(-0.52, 0.52, 10.92, 11.01, 3.61, 4.7, "wood", trim)
    box(-0.42, 0.42, 11.01, 11.04, 3.71, 4.6, "glass", "#364654")
    box(-0.42, 0.42, 11.04, 11.07, 4.12, 4.18, "wood", trim)
    box(-0.61, 0.91, 10.91, 12.08, -1.2, 3.12, "brick", "#794437")
    box(-0.68, 0.98, 10.85, 12.15, 3.12, 3.26, "stone", "#aca296")
    elevation(
        "E",
        4.08,
        0.7,
        10.93,
        2.44,
        [(2.13, 1.82, 0.92, 1.36, 2), (5.77, 0.93, 0.31, 2, "door"), (8.58, 2.18, 1.19, 1.06, 2)],
    )
    elevation("E", 7.58, -3.93, 0.7, 2.7, [(-1.64, 3.63, 0.51, 1.91, 4)])
    elevation("N", 0.7, 4.08, 7.58, 2.71, [(5.82, 2.78, 0.51, 1.91, 3)])
    elevation("S", -3.93, 4.08, 7.58, 2.94, [(5.88, 2.7, 0.51, 1.91, 3)])

    # Cut back coplanar joinery and gable infill where later faces cover them.
    import numpy as np
    import shapely as sh

    clean = Mesh()
    planes = {}
    vertices = np.round(house.v, 6)
    for indices, slot, tint, smooth in reversed(house.f):
        pts = vertices[list(indices)]
        axes = np.flatnonzero(np.ptp(pts, axis=0) == 0)
        if not len(axes):
            clean.poly(pts, slot, tint, smooth)
            continue
        axis = int(axes[0])
        depth = pts[0, axis]
        panel = sh.Polygon(np.delete(pts, axis, 1))
        ccw = panel.exterior.is_ccw
        cut = panel
        previous = planes.setdefault((axis, depth, ccw), [])
        for other in previous:
            if cut.intersects(other) and not cut.touches(other):
                cut = cut.difference(other)
        previous.append(panel)
        if cut is panel:
            clean.poly(pts, slot, tint, smooth)
        else:
            for tri in sh.get_parts(sh.constrained_delaunay_triangles(cut)):
                if tri.area > 1e-7:
                    coords = np.asarray(tri.exterior.coords)[:-1]
                    if tri.exterior.is_ccw != ccw:
                        coords = coords[::-1]
                    clean.poly(np.insert(coords, axis, depth, axis=1), slot, tint)
    m.add(clean, yaw=0.042)
