"""Cross gables and porch, short link and deep shed. Aerial colours, inferred bays."""

import math
import numpy as np
import shapely as S
from mesh import Mesh


NAME = "sunderland_cross_and_shed"
IDS = ["na312-080"]
TRIM, DOOR = "#eee7d4", "#586862"


def build(b, lod, m, pieces):
    p = local(b, -0.17969)
    f = []
    house = p.intersection(S.box(-30, -15, -7.52, 15))
    hall = p.intersection(S.box(-7.52, -15, 1.59, 15))
    barn = p.intersection(S.box(1.59, -15, 30, 15))
    # The low wrap on the street side terminates below the cross gables.
    low = house.intersection(S.box(-25, -10, -17.96, 12))
    fold(f, low, 0, [(-20, 3.6), (-17.96, 4.45)], "#8f9188")
    lip = house.intersection(S.box(-17.96, -10, -7, -1.94))
    fold(f, lip, 1, [(-3, 3.83), (-1.94, 4.31)], "#96978e")
    house = house.intersection(S.box(-17.96, -1.94, 0, 12))
    cx, cy = -12.01, 3.27
    for dx in (-1, 1):
        for dy in (-1, 1):
            rays = [(12, 0), (7.7, 12), (0, 12)]
            for j, (a, c) in enumerate(zip(rays, rays[1:])):
                wedge = S.Polygon(
                    [(cx, cy), (cx + dx * a[0], cy + dy * a[1]), (cx + dx * c[0], cy + dy * c[1])]
                )

                def pitch(pt, j=j):
                    u, v = abs(pt[0] - cx), abs(pt[1] - cy)
                    return 7.93 - (0.345 * v if j == 0 else 0.538 * u)

                for q in S.get_parts(house.intersection(wedge)):
                    if q.area > 0.001:
                        f.append((S.orient_polygons(q), pitch, "#999793"))
    fold(f, hall, 1, [(-2, 3.43), (2, 5.23), (6, 3.59)], "#83847f")
    fold(f, barn, 0, [(1.5, 3.53), (6.07, 6.31), (10.24, 4.39)], "#949691")
    fold(f, barn, 0, [(10.24, 4.39), (19, 3.66)], "#c3c5bf")
    h = Mesh()
    paint = "#d7d2c4"
    skin(h, p, f, "roof_seam", paint)
    bays = {
        0: [(4.52, "s"), (15.35, "s"), (20.55, "d"), (23.54, "w")],
        1: [(1.4, "w")],
        2: [(1.48, "w"), (4.35, "w"), (7.18, "w"), (9.98, "w")],
        3: [(1.24, "w"), (3.27, "w"), (5.55, "d"), (7.86, "w"), (9.86, "w")],
        4: [(1.53, "w"), (4.21, "w"), (6.97, "w"), (9.45, "w")],
        6: [(1.56, "w"), (3.32, "d"), (6.07, "w"), (7.61, "w")],
        7: [(2.18, "s"), (5.04, "d")],
        8: [(2.42, "g"), (6.04, "g"), (11.71, "g"), (15.16, "s")],
        9: [(2.8, "s"), (9.42, "s")],
    }
    for i in range(10):
        elevation(h, lod, p, i, bays.get(i, []), paint if i not in (7, 8, 9) else "#aaa79b")
    for y in (-1.32, 0.81, 2.87, 5.04, 7.12):
        sash(h, -17.96, y, -math.pi / 2, 4.76)
    for x in (-16.45, -14.21, -12.03, -9.62):
        sash(h, x, -1.94, 0, 4.62)
        sash(h, x, 8.42, math.pi, 3.44)
    h.box(-20.04, -19.01, 1.81, 3.9, -0.32, 0.065, "stone", "#88847c")
    for x in (2.12, 5.76, 9.12, 17.94):
        h.box(x, x + 0.125, -8.64, -8.47, 0.16, 3.02, "wood", "#898678")
    m.add(h, yaw=-0.17969)


def local(b, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return S.Polygon(np.array(b["ring"]) @ [[c, -s], [s, c]])


def fold(faces, area, axis, profile, color):
    """Clip surveyed cross sections to the actual footprint, retaining skew corners."""
    for (a, z), (b, h) in zip(profile, profile[1:]):
        strip = S.box(a, -40, b, 40) if axis == 0 else S.box(-40, a, 40, b)
        for poly in S.get_parts(area.intersection(strip)):
            if poly.area > 1e-7 and poly.geom_type == "Polygon":

                def height(p, a=a, z=z, slope=(h - z) / (b - a)):
                    return z + slope * (p[axis] - a)

                faces.append((S.orient_polygons(poly), height, color))


def skin(m, plan, faces, material, paint):
    """Return fascia at the perimeter and close exposed steps between roof planes."""
    assert abs(sum(q.area for q, _, _ in faces) - plan.area) < 0.001
    for poly, height, color in faces:
        for tri in S.get_parts(S.constrained_delaunay_triangles(poly)):
            m.poly(
                [(*p, height(p)) for p in S.orient_polygons(tri).exterior.coords[:-1]], material, color
            )
        pts = np.array(poly.exterior.coords)
        for a, b in zip(pts, pts[1:]):
            v = b - a
            if np.linalg.norm(v) < 0.001:
                continue
            out = np.array([v[1], -v[0]]) / np.linalg.norm(v)
            # Split a common edge wherever the roof on the other side changes.
            cuts = {0.0, 1.0}
            for other, _, _ in faces:
                for pt in other.exterior.coords[:-1]:
                    t = (pt - a) @ v / (v @ v)
                    if 0 < t < 1 and abs((pt - a) @ out) < 1e-6:
                        cuts.add(t)
            cuts = sorted(cuts)
            for s, t in zip(cuts, cuts[1:]):
                l, r = a + s * v, a + t * v
                if np.linalg.norm(l - r) < 0.001:
                    continue
                sample = (l + r) / 2 + out * 0.0001
                below = next((h for q, h, _ in faces if S.contains_xy(q, *sample)), None)
                za, zb = height(l), height(r)
                lo, hi = (below(l), below(r)) if below else (2.48, 2.48)
                if max(za - lo, zb - hi) < 0.001:
                    continue
                if (za - lo) * (zb - hi) < 0:
                    frac = (za - lo) / (za - lo - zb + hi)
                    joint = l + frac * (r - l)
                    if za < lo:
                        l, za, lo = joint, height(joint), height(joint)
                    else:
                        r, zb, hi = joint, height(joint), height(joint)
                wall = [(*l, lo), (*r, hi)]
                if zb - hi > 0.0001:
                    wall.append((*r, zb))
                if za - lo > 0.0001:
                    wall.append((*l, za))
                if len(wall) > 2:
                    m.poly(wall, "clapboard", paint)
                if not below and np.linalg.norm(l - r) > 0.12:
                    u = (r - l) / np.linalg.norm(r - l)
                    l, r = l - 0.053 * u, r + 0.053 * u
                    za, zb = height(l), height(r)
                    m.tube((*l, za - 0.065), (*r, zb - 0.065), 0.095, n=6, slot="wood", color=TRIM)


def elevation(m, lod, plan, edge, bays, paint):
    """Cut the explicit opening schedule into a wall, in metres along its directed edge."""
    a, b = np.array(plan.exterior.coords[edge : edge + 2])
    length = np.linalg.norm(b - a)
    w = Mesh()
    field = S.box(0, -1.2, length, 2.48)
    for x, typ in bays:
        width, base, top = {
            "w": (1.04, 0.84, 2.12),
            "d": (1.07, 0.16, 2.27),
            "g": (2.76, 0.02, 2.37),
            "s": (0.65, 1.26, 2.06),
        }[typ]
        l, r = x - width / 2, x + width / 2
        assert l > 0 and r < length, (edge, length, x)
        if lod:
            w.poly(
                [(l, -0.04, base), (r, -0.04, base), (r, -0.04, top), (l, -0.04, top)],
                "glass" if typ in ("w", "s") else "wood",
                "#425460" if typ in ("w", "s") else DOOR,
            )
            continue
        field = field.difference(S.box(l, base, r, top))
        window = typ in ("w", "s")
        depth = 0.16 if window else 0.21
        w.box(
            l,
            r,
            depth,
            depth + 0.06,
            base,
            top,
            "glass" if window else "wood",
            "#425460" if window else DOOR,
        )
        for u in (l, r):
            w.box(u - 0.045, u + 0.045, -0.061, depth + 0.01, base - 0.04, top + 0.04, "wood", TRIM)
        w.box(l - 0.075, r + 0.075, -0.096, depth, top, top + 0.083, "wood", TRIM)
        w.box(l - 0.06, r + 0.06, -0.14, depth, base - 0.067, base, "wood", TRIM)
        if window:
            mid = (base + top) / 2
            w.box(l, r, 0.075, 0.162, mid - 0.03, mid + 0.03, "wood", TRIM)
            w.box(x - 0.017, x + 0.017, 0.108, 0.154, base, top, "wood", TRIM)
        elif typ == "d":
            w.box(l + 0.13, r - 0.13, 0.166, 0.215, 1.21, 2.1, "glass", "#394853")
            w.box(x - 0.022, x + 0.022, 0.14, 0.17, 1.2, 2.1, "wood", TRIM)
            w.box(r - 0.16, r - 0.08, 0.095, 0.212, 0.97, 1.05, "metal", "#c3ab72")
            w.box(l - 0.18, r + 0.18, -0.59, 0.04, -0.25, base - 0.055, "concrete", "#948e86")
        else:
            for z in (0.47, 0.94, 1.41, 1.88):
                w.box(l, r, 0.154, 0.22, z, z + 0.038, "wood", TRIM)
    for tri in S.get_parts(S.constrained_delaunay_triangles(field)):
        w.poly([(x, 0, z) for x, z in S.orient_polygons(tri).exterior.coords[:-1]], "clapboard", paint)
    w.box(0.01, length - 0.01, -0.035, 0.055, -1.22, 0.074, "concrete", "#8d877b")
    m.add(w, (*a, 0), math.atan2(*(b - a)[::-1]))


def sash(m, x, y, yaw, sill, width=0.91):
    """Upper storm sash with proud casing and projecting sill."""
    w = Mesh()
    a = width / 2
    w.box(-a, a, -0.066, 0.016, 0, 1.24, "glass", "#45555b")
    for u in (-a, a):
        w.box(u - 0.054, u + 0.054, -0.15, 0.012, -0.05, 1.28, "wood", TRIM)
    w.box(-a - 0.08, a + 0.08, -0.18, 0.02, -0.08, 0.018, "wood", TRIM)
    w.box(-a - 0.07, a + 0.07, -0.16, 0.012, 1.22, 1.32, "wood", TRIM)
    w.box(-a, a, -0.115, -0.062, 0.58, 0.64, "wood", TRIM)
    w.box(-0.018, 0.018, -0.103, -0.065, 0, 1.24, "wood", TRIM)
    m.add(w, (x, y, sill), yaw)
