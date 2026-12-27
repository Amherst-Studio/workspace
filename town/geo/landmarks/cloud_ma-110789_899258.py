"""Buttercream ranch. Unequal surveyed slopes. Designed cedar entry and grouped casements."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-110789_899258"
IDS = ["ma-110789_899258"]
siding = "board_batten"
wall, trim, roof, door = "#d7c9a7", "#594d42", "#928e82", "#9b4d2b"
split, divided = 0.32, False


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
                ground = -0.04
                # Three offset square lights in a flush cedar slab.
                for y in [z + 0.92, z + 1.28, z + 1.64]:
                    block(a + 0.14, a + 0.47, 0.036, 0.09, y, y + 0.29, "wood", trim)
                    block(a + 0.18, a + 0.43, 0.021, 0.039, y + 0.04, y + 0.25, "glass", "#2e4347")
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

    ridge("x", -8.49, 3.96, -7.26, 1.36, 6.94, 3.69, 4.68, 2.65)
    ridge("y", 3.38, 8.96, -1.46, 1.31, 4, 2.77, 4.18, 2.78)
    ridge("x", 3.96, 11.03, -4.82, -2.98, 2.42, 3.85, 4.53, 2.53, "#847e72")
    elevation(
        "N", 6.94, -8.49, -1.46, 2.56, [(-6.78, 1.68, 0.88, 1.42, 2), (-3.85, 2.38, 0.88, 1.42, 3)]
    )
    elevation(
        "N",
        8.96,
        -1.46,
        4,
        2.67,
        [(-0.36, 1, 0.29, 2.03, "door"), (1.9, 2.36, 0.59, 1.83, 3)],
        "wood",
        "#a77551",
    )
    elevation("W", -1.46, 6.94, 8.96, 2.68, [(7.9, 0.62, 1, 1.18, 1)])
    elevation("E", 4, 2.42, 8.96, 2.68, [(4.38, 1.48, 1.32, 0.98, 2), (7.43, 1.25, 0.92, 1.36, 2)])
    elevation("N", 2.42, 3.96, 11.03, 2.45, [(7.34, 5.35, 0.19, 2.08, "bay")])
    elevation("E", 11.03, -4.82, 2.42, 2.44, [(-2.8, 2.49, 1.54, 0.65, 3), (0.35, 1.24, 1.48, 0.72, 2)])
    elevation("S", -4.82, 3.96, 11.03, 3.76, [(5.49, 1, 0.27, 2.08, "door"), (8.87, 2.3, 1.26, 1.18, 2)])
    elevation("E", 3.96, -7.26, -4.82, 2.91, [(-6.03, 1.52, 1.08, 1.43, 2)])
    elevation(
        "S",
        -7.26,
        -8.49,
        3.96,
        3.58,
        [
            (-6.8, 1.92, 1.39, 1.18, 2),
            (-3.32, 2.49, 0.6, 1.98, 3),
            (0.48, 2.53, 0.4, 2.2, 2),
            (2.96, 0.88, 1.42, 1.08, 1),
        ],
    )
    elevation(
        "W",
        -8.49,
        -7.26,
        6.94,
        2.56,
        [
            (-5.13, 2.8, 0.88, 1.42, 3),
            (-1.9, 1.14, 1.61, 0.66, 2),
            (1.54, 1.77, 1.1, 1.23, 2),
            (4.93, 1.77, 1.1, 1.23, 2),
        ],
    )
    # Steel eyebrow with a slatted wind screen.
    box(-1.53, 0.56, 8.88, 10, 2.49, 2.57, "metal", trim)
    for j in range(6):
        box(-1.28, -1.18, 9 + j * 0.16, 9.075 + j * 0.16, -0.75, 2.49, "wood", "#935d39")
    box(3.18, 3.8, 3.34, 3.99, 3.28, 5.4, "brick", "#a0654e")
    box(3.11, 3.87, 3.27, 4.06, 5.4, 5.51, "concrete", "#ada492")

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
    m.add(clean, yaw=0)
