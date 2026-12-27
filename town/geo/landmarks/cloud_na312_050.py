"""Sunderland linked roofs. Measured slopes and setbacks, inferred clapboards and bays."""

import math
import numpy as np
import shapely as S
from mesh import Mesh


NAME = "sunderland_road_ell"
IDS = ["na312-050"]
TRIM, DOOR = "#e5dfcc", "#5a493d"


def build(b, lod, m, pieces):
    p = local(b, 1.37903)
    f = []
    # South garage ridge perpendicular to the narrow link.
    garage = p.intersection(S.box(-30, -20, -8.32, 20))
    link = p.intersection(S.box(-8.32, -20, -1.53, 20))
    north = p.intersection(S.box(7.80, -20, 30, 20))
    core = p.intersection(S.box(-1.53, -20, 7.80, 20))
    fold(f, garage, 0, [(-16, 2.76), (-11.81, 3.93), (-8, 2.73)], "#756e62")
    fold(f, link, 1, [(-2, 2.94), (1.25, 4.67), (4.5, 2.84)], "#565558")
    fold(f, north, 1, [(-2.2, 2.68), (0.94, 4.64), (3.7, 2.76)], "#6c6963")
    fold(f, core, 1, [(-8, 2.94), (-6.28, 3.66)], "#888981")
    fold(f, core, 1, [(-6.28, 5.21), (-2.06, 8.48), (2.9, 4.05), (4.3, 2.88)], "#544f4e")
    h = Mesh()
    paint = "#b4a992"
    skin(h, p, f, "roof_asphalt", paint)
    bays = {
        0: [(1.55, "w"), (3.88, "w")],
        1: [(1.43, "d"), (4.94, "w")],
        2: [(1.53, "w"), (4.02, "w")],
        3: [(2.7, "s"), (6.28, "w")],
        5: [(1.74, "w"), (5.43, "w")],
        7: [(3.66, "s")],
        9: [(2.05, "s")],
        10: [(3.5, "s")],
        11: [(1.92, "g"), (5.26, "g"), (9.27, "d"), (12.1, "w")],
        12: [(1.39, "w"), (4.52, "w")],
        13: [(1.46, "w"), (3.29, "w"), (5.16, "d"), (7.02, "w"), (8.37, "w")],
    }
    for i in range(14):
        elevation(h, lod, p, i, bays.get(i, []), paint)
    # Low street shed supported at the outer edge.
    for x in (-1.37, 1, 3.59, 5.62, 7.6):
        h.box(x - 0.065, x + 0.065, -7.76, -7.59, 0.05, 3.14, "wood", TRIM)
    h.box(-1.51, 7.78, -7.78, -7.58, 2.89, 3.06, "wood", TRIM)
    for y in (-4.85, -2.38):
        sash(h, -1.53, y, -math.pi / 2, 4.08)
        sash(h, 7.80, y, math.pi / 2, 4.08)
    for x in (0.12, 3.17, 6.24):
        sash(h, x, -6.28, 0, 3.77)
    sash(h, -1.53, -2.21, -math.pi / 2, 6.13, 0.75)
    # Compact ridge returns at 9.5 m, separate from the tall roadside tree.
    h.box(1.73, 2.36, -2.36, -1.79, 7.86, 9.46, "brick", "#854f3e")
    h.box(1.67, 2.42, -2.43, -1.73, 9.43, 9.56, "stone", "#8b8281")
    m.add(h, yaw=1.37903)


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
