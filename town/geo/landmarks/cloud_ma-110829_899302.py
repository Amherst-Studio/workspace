"""Greek Revival. Measured east block and lower ell. Assumed western shed and designed broad pilasters."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-110829_899302"
IDS = ["ma-110829_899302"]
siding = "clapboard"
wall, trim, roof, door = "#ddd9c8", "#f4eedc", "#86817b", "#343f39"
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
                ground = -0.09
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

    # Two roof breaks at the rear, with a low gallery facing the cross street.
    ridge("x", 1.32, 11.52, -5.17, -1.91, 2.13, 6.5, 8.55, 6.18)
    ridge("x", -7.6, 1.32, -5.18, -2.62, 1.02, 5.16, 6.72, 4.73, "#797774")
    ridge("x", -8.63, 3.92, 1.02, 1.24, 3.37, 3.91, 3.94, 3.07)
    ridge("y", -3.57, 8.61, -13.07, -10.85, -8.63, 3.2, 4.69, 3.22, "#77756c")
    ridge("x", -8.63, -7.6, -3.57, -1.82, 1.02, 3.44, 4.34, 3.36)
    ridge("x", 3.92, 11.52, 2.13, 2.32, 4.71, 3.92, 3.94, 3.34)
    ridge("y", -5.03, 4.71, 11.52, 11.73, 13.27, 3.89, 3.91, 3.26)
    # Main south range. Twin projecting hoods pick up the footprint jogs.
    south = [
        (2.67, 0.98, 0.84, 1.64, 1),
        (5.03, 1.04, 0.38, 2.27, "door"),
        (8.52, 1.31, 0.69, 1.91, 2),
        (10.39, 0.88, 0.91, 1.65, 1),
    ]
    south.extend((x, 0.96, 3.72, 1.74, 1) for x in [2.67, 5.03, 7.55, 10.07])
    elevation("S", -5.17, 1.32, 11.52, 6.39, south)
    for x in [5.03, 8.52]:
        box(x - 1.2, x + 1.2, -6.33, -5.12, 3.05, 3.19, "roof_seam", "#777770")
        box(x - 1.16, x + 1.16, -6.29, -5.16, 2.86, 3.05, "wood", trim)
        for u in [x - 1, x + 1]:
            box(u - 0.085, u + 0.085, -6.17, -6, -1.2, 2.89, "wood", trim)
            for z in [0.08, 2.64]:
                box(u - 0.13, u + 0.13, -6.22, -5.95, z, z + 0.19, "wood", trim)
    for x in [1.55, 11.28]:
        box(x - 0.17, x + 0.17, -5.26, -5.16, 0.2, 6.07, "wood", trim)
    box(1.27, 11.58, -5.33, -5.15, 5.93, 6.29, "wood", trim)
    elevation(
        "E",
        11.52,
        -5.17,
        2.13,
        6.08,
        [(y, 1.03, z, 1.72, 1) for y in [-3.94, -1.56, 0.83] for z in [1, 3.8]],
    )
    elevation("N", 2.13, 1.32, 11.52, 6.1, [(x, 0.95, 4.08, 1.51, 1) for x in [2.65, 5.24, 7.65, 9.97]])
    elevation(
        "N",
        4.71,
        3.92,
        13.27,
        3.22,
        [(5.34, 1.56, 1.25, 1.23, 2), (8.44, 0.97, 0.34, 2.12, "door"), (11.42, 2.03, 0.9, 1.62, 2)],
    )
    elevation("W", 3.92, 2.13, 4.71, 3.2, [(3.48, 0.9, 1.11, 1.36, 1)])
    elevation("W", 1.32, -5.17, 2.13, 6.09, [])
    for y in [-4.85, -2.58, -0.28, 2.02]:
        box(12.88, 13.08, y - 0.1, y + 0.1, -1.2, 3.24, "wood", trim)
    box(11.51, 13.25, -5.02, 2.13, -1.2, 0.28, "stone", "#a09b89")
    elevation("E", 13.27, 2.13, 4.71, 3.15, [(3.45, 1.41, 0.94, 1.71, 2)])
    elevation("S", 2.13, 11.52, 13.27, 3.16, [(12.38, 0.95, 0.35, 2.08, "door")])
    elevation(
        "S",
        -5.18,
        -7.6,
        1.32,
        5.04,
        [(x, 0.98, 0.84, 1.64, 1) for x in [-6.41, -4.39, 0.53]]
        + [(-1.87, 1, 0.3, 2.12, "door")]
        + [(x, 0.85, 3.45, 0.89, 1) for x in [-6.41, -4.39, -1.87, 0.53]],
    )
    elevation("W", -7.6, -5.18, 1.02, 4.65, [(-4.39, 0.81, 1.11, 1.28, 1)])
    elevation("N", 1.02, -7.6, 1.32, 4.63, [])
    elevation("N", 3.37, -8.63, 3.92, 2.99, [(x, 1.72, 0.93, 1.5, 2) for x in [-6.96, -3.08, 1.73]])
    elevation(
        "S", -3.57, -13.07, -7.6, 3.11, [(-11.35, 1.92, 1, 1.38, 2), (-8.84, 0.9, 0.26, 2.07, "door")]
    )
    elevation(
        "W", -13.07, -3.57, 8.61, 3.09, [(y, 1.03, 1.13, 1.29, 1) for y in [-1.9, 1.55, 4.69, 7.14]]
    )
    elevation("N", 8.61, -13.07, -8.63, 3.1, [(-10.88, 1.88, 1.22, 1.28, 2)])
    elevation(
        "E", -8.63, 3.37, 8.61, 3.09, [(5.1, 0.92, 0.34, 2.06, "door"), (7.52, 1.04, 0.92, 1.47, 1)]
    )
    # Close the short return between the ell and the north shed.
    elevation("E", -8.63, 1.02, 3.37, 3.13, [])
    for x in [-7.46, 1.12]:
        box(x - 0.07, x + 0.07, -5.31, -5.16, 0.19, 4.94, "wood", trim)
    box(6.65, 7.35, -2.19, -1.49, 7.95, 9.13, "brick", "#965f50")
    box(6.58, 7.42, -2.26, -1.42, 9.13, 9.3, "brick", "#754f43")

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
    m.add(clean, yaw=0.068)
