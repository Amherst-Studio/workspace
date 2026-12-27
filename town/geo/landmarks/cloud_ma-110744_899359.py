"""Saltbox Colonial. Surveyed long north pitch. Designed paired carriage bays, shuttered south front and glazed breakfast alcove."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-110744_899359"
IDS = ["ma-110744_899359"]
siding = "clapboard"
wall, trim, roof, door = "#a2adb1", "#f4eee3", "#423e3c", "#772c28"
split, divided = 0.5, True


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
                ground = -0.23 if side == "S" else 0
                block(a + 0.14, c - 0.14, 0.042, 0.083, t - 0.77, t - 0.16, "glass", "#364955")
                for x in (mid - 0.12, mid + 0.12):
                    block(x - 0.014, x + 0.014, 0.005, 0.05, t - 0.78, t - 0.15, "wood", door)
                    for y in (z + 0.16, z + 0.72):
                        block(x - 0.09, x + 0.09, 0.05, 0.09, y, y + 0.4, "wood", door)
                block(a + 0.13, c - 0.13, -0.006, 0.04, t - 0.47, t - 0.44, "wood", door)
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

    # Long north slope falls to one storey behind the two-storey facade.
    ridge("x", -2.14, 8.19, -6.66, -3.69, 3.69, 6.85, 9.88, 3.32)
    ridge("x", -9.9, -2.14, -1.09, 1.18, 6.06, 4.28, 6.49, 2.67, "#4b4744")
    ridge("x", 0.19, 3.94, 3.69, 3.84, 4.99, 3.31, 3.34, 2.87)
    bays = [-1.03, 0.93, 5.15, 7.12]
    elevation(
        "S",
        -6.66,
        -2.14,
        8.19,
        6.74,
        [(x, 0.94, z, 1.49, 1) for x in bays for z in [1.05, 4.09]]
        + [(3.04, 1.09, 0.39, 2.16, "door"), (3.04, 1.21, 4.09, 1.49, 1)],
    )
    for x in bays:
        for z in [1.05, 4.09]:
            for offset in [-0.78, 0.54]:
                box(x + offset, x + offset + 0.24, -6.73, -6.65, z, z + 1.48, "wood", "#2c4343")
    # Panelled pilasters and deep, stepped lintel.
    for x in [2.22, 3.86]:
        box(x - 0.13, x + 0.13, -6.79, -6.64, 0.31, 2.7, "wood", trim)
        box(x - 0.17, x + 0.17, -6.83, -6.61, 2.5, 2.71, "wood", trim)
    box(1.98, 4.1, -6.9, -6.62, 2.71, 2.94, "wood", trim)
    box(1.9, 4.18, -7, -6.59, 2.94, 3.04, "wood", trim)
    elevation(
        "S",
        -1.09,
        -9.9,
        -2.14,
        4.16,
        [(-8.08, 2.91, 0.19, 2.42, "bay"), (-4.11, 2.91, 0.19, 2.42, "bay")],
    )
    elevation("W", -9.9, -1.09, 6.06, 2.56, [(0.6, 1.04, 1.1, 1.21, 1), (4.39, 1.04, 1.1, 1.21, 1)])
    elevation(
        "W", -2.14, -6.66, -1.09, 3.19, [(-5.12, 1.02, 0.97, 1.53, 1), (-2.53, 1.02, 0.97, 1.53, 1)]
    )
    elevation(
        "E",
        8.19,
        -6.66,
        3.69,
        3.21,
        [(-5.28, 1.01, 0.97, 1.53, 1), (-2.12, 1.01, 0.97, 1.53, 1), (1.89, 1.96, 1.13, 1.37, 2)],
    )
    for x in [-2.14, 8.19]:
        sign = 1 if x > 0 else -1
        for y in [-5.49, -2.12]:
            box(x, x + sign * 0.055, y - 0.58, y + 0.58, 4.02, 5.72, "wood", trim)
            box(x + sign * 0.05, x + sign * 0.07, y - 0.47, y + 0.47, 4.13, 5.61, "glass", "#374959")
            box(x + sign * 0.07, x + sign * 0.09, y - 0.47, y + 0.47, 4.84, 4.91, "wood", trim)
    elevation(
        "N", 6.06, -9.9, -2.14, 2.58, [(-8.19, 0.95, 0.27, 2.04, "door"), (-4.67, 1.7, 1.16, 1.11, 2)]
    )
    elevation("E", -2.14, 3.69, 6.06, 2.57, [(4.87, 0.89, 1.14, 1.07, 1)])
    elevation("N", 3.69, -2.14, 0.19, 3.22, [(-1, 0.95, 0.34, 2.07, "door")])
    elevation("N", 3.69, 3.94, 8.19, 3.22, [(6.13, 2.03, 1.01, 1.51, 2)])
    elevation("N", 4.99, 0.19, 3.94, 2.75, [(2.06, 3.07, 0.56, 1.93, 3)])
    for side, x in [("W", 0.19), ("E", 3.94)]:
        elevation(side, x, 3.69, 4.99, 2.78, [(4.32, 0.84, 0.56, 1.93, 1)])
    box(-2.49, -1.79, -4.46, -3.72, -1.2, 10.26, "brick", "#854f3a")
    box(-2.56, -1.72, -4.53, -3.65, 10.26, 10.42, "concrete", "#918b84")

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
    m.add(clean, yaw=0.128)
