"""Panel roof ranch. Surveyed ridge steps south. West wing hip and east solar array inferred from aerial and scan."""

from math import pi
from mesh import Mesh


NAME = "cloud_ma-110891_899221"
IDS = ["ma-110891_899221"]
siding = "wall_shingle"
wall, trim, roof, door = "#8e9b88", "#eee6d5", "#88877d", "#a45228"
split, divided = 0.58, False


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
                ground = -0.25 if side == "W" else 0
                # Wide, high transom light with ribbed vertical boarding.
                block(a + 0.1, c - 0.1, 0.025, 0.09, t - 0.57, t - 0.12, "glass", "#394c56")
                for x in [mid - 0.18, mid + 0.18]:
                    block(x - 0.02, x + 0.02, 0.006, 0.03, t - 0.57, t - 0.12, "wood", trim)
                for j in range(6):
                    x = a + 0.14 + j * 0.125
                    block(x, x + 0.06, 0.049, 0.09, z + 0.14, t - 0.67, "wood", door)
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

    ridge("y", -5.48, 9.7, -4.93, 0.75, 6.3, 2.66, 5.21, 2.86)
    ridge("y", -10.94, -5.48, -4.93, -1.13, 6.3, 2.65, 4.27, 2.68, "#817e77")
    # Hipped street bay. Truncate the two slopes against the west hip.
    a, b, c, d = (-8.2, 1.9, 2.85), (-1.3, 1.9, 2.85), (-1.3, 9.82, 2.85), (-8.2, 9.82, 2.85)
    e, f = (-4.73, 5.86, 4.47), (-1.3, 5.86, 4.47)
    for facet in [[a, b, f, e], [e, f, c, d], [a, e, d]]:
        house.poly(facet, "roof_asphalt", roof)
    box(-8.2, -4.9, 1.9, 9.82, 2.7, 2.85, "wood", trim)
    elevation("W", -8.08, 2.04, 9.7, 2.74, [(3.66, 1.04, 0.29, 2.09, "door"), (6.9, 3.6, 0.74, 1.64, 4)])
    elevation("S", 2.04, -8.08, -4.93, 2.73, [(-6.42, 1.82, 1.11, 1.21, 2)])
    elevation(
        "N",
        9.7,
        -8.08,
        6.3,
        2.69,
        [
            (-6.41, 1.68, 1.2, 1.16, 2),
            (-2.48, 2.07, 0.99, 1.42, 2),
            (1.32, 1.02, 1.63, 0.74, 1),
            (4.37, 1.32, 1.22, 1.12, 2),
        ],
    )
    elevation(
        "W",
        -4.93,
        -10.94,
        2.04,
        2.55,
        [(-8.17, 4.58, 0.19, 2.12, "bay"), (-3.74, 1.48, 1.01, 1.32, 2), (-0.44, 2.26, 1, 1.33, 2)],
    )
    elevation(
        "S",
        -10.94,
        -4.93,
        6.3,
        2.56,
        [(-2.14, 1.93, 1.39, 0.86, 2), (1.69, 0.95, 0.28, 2.05, "door"), (4.32, 1.43, 1.07, 1.26, 2)],
    )
    elevation(
        "E",
        6.3,
        -10.94,
        9.7,
        2.59,
        [
            (-8.26, 2.34, 1.41, 0.81, 3),
            (-4.05, 1.63, 1.22, 1.14, 2),
            (-0.9, 0.81, 1.6, 0.7, 1),
            (2.55, 1.78, 1.07, 1.31, 2),
            (6.73, 2.64, 0.9, 1.46, 3),
        ],
    )
    # The raised hip has a small triangular return above the inset west wall.
    box(-4.93, -4.81, 2.04, 9.7, 2.49, 2.79, "wood", trim)
    # Metal awning on timber knees over a stone-faced entry.
    box(-9.07, -8, 2.48, 4.84, 2.53, 2.64, "metal", trim)
    for y in [2.6, 4.72]:
        house.tube((-8.14, y, 1.85), (-8.9, y, 2.53), 0.065, n=4, slot="wood", color=trim)
        box(-8.25, -8.06, y - 0.12, y + 0.12, -1.22, 1.85, "stone", "#908575")
    for row in range(3):
        for col in range(8):
            x = 1.04 + 1.47 * row
            y = -2.88 + 1.46 * col
            house.poly(
                [
                    (u, v, 5.3 - (u - 0.75) * 2.35 / 5.55)
                    for u, v in [(x, y), (x + 1.42, y), (x + 1.42, y + 1.41), (x, y + 1.41)]
                ],
                "metal_panel",
                "#283445",
            )
    box(6.29, 6.45, -6.48, -6.08, 0.96, 1.59, "metal", "#767569")
    house.tube((6.38, -6.29, -0.36), (6.38, -6.29, 1), 0.031, slot="metal", color=trim)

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
