"""Chestnut L. Surveyed cross ridge and lower east span. Designed ribbon lights and patio doors."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-110759_899263"
IDS = ["ma-110759_899263"]
siding = "clapboard"
wall, trim, roof, door = "#bbab87", "#eee5ce", "#604d41", "#75422f"
split, divided = 0.65, False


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
                ground = 0.10 if side == "N" else -0.18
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

    # The lower roof breaks just east of the front door.
    ridge("x", -8.5, 4.25, -2.53, 1.57, 7.06, 3.85, 5.62, 3.04)
    ridge("x", 4.25, 11.77, -2.53, 1.98, 7.06, 2.86, 4.96, 2.72, "#70594a")
    ridge("y", -11.69, -0.46, -8.5, -5.08, -1.74, 3.38, 5.04, 3.31)
    elevation(
        "N",
        7.06,
        -8.5,
        4.25,
        2.96,
        [
            (-6.35, 2.15, 1.24, 1.16, 2),
            (-1.6, 3.32, 0.81, 1.62, 3),
            (1.19, 0.47, 0.71, 1.67, 1),
            (2.24, 1.06, 0.36, 2.08, "door"),
        ],
    )
    elevation("N", 7.06, 4.25, 11.77, 2.61, [(8.39, 5.03, 0.19, 2.12, "bay")])
    elevation("E", 11.77, -2.53, 7.06, 2.68, [(0.23, 1.48, 1.4, 0.83, 2), (4.98, 0.85, 1.36, 0.94, 1)])
    elevation("S", -2.53, 4.25, 11.77, 2.74, [(5.4, 0.94, 0.29, 2, "door"), (9.24, 1.83, 1.19, 1.07, 2)])
    elevation("S", -2.53, -1.74, 4.25, 3.72, [(0.12, 2.49, 0.39, 2.2, 2), (2.88, 1.34, 1.27, 1.23, 2)])
    elevation("E", -1.74, -11.69, -2.53, 3.2, [(-9, 1.73, 1, 1.25, 2), (-5.24, 2.28, 0.91, 1.45, 2)])
    elevation("S", -11.69, -8.5, -1.74, 3.22, [(-5.2, 2.91, 1.07, 1.37, 3)])
    elevation(
        "W",
        -8.5,
        -11.69,
        -2.53,
        3.29,
        [(-10, 0.94, 1.12, 1.24, 1), (-7.6, 0.94, 1.12, 1.24, 1), (-4.4, 1.5, 1.7, 0.66, 2)],
    )
    elevation("W", -8.5, -2.53, 7.06, 2.92, [(0.4, 1.51, 1.32, 1.06, 2), (4.63, 2.07, 1.23, 1.14, 2)])
    # Brick screen, blade canopy and paired square posts.
    box(0.53, 3.76, 7, 8.1, 2.65, 2.79, "wood", trim)
    box(3.2, 3.72, 7, 7.85, -1.2, 2.65, "brick", "#934f3a")
    for x in (0.65, 0.85):
        box(x, x + 0.09, 7.83, 7.93, -1.2, 2.66, "wood", trim)
    box(-6.8, -6.04, 0.12, 1.1, 4.46, 6.17, "brick", "#874d3c")
    box(-6.87, -5.97, 0.05, 1.17, 6.17, 6.29, "stone", "#aba18c")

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
    m.add(clean, yaw=-0.0395)
