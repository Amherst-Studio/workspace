"""Low L with perpendicular garage and rear gable. Roof from 3DEP. Bays inferred."""

import math
import numpy as np
import shapely as S
from mesh import Mesh


NAME = "sunderland_garden_ell"
IDS = ["na312-092"]
TRIM, DOOR = "#ede8df", "#687475"


def build(b, lod, m, pieces):
    p = local(b, -0.31606)
    f = []
    # The long ridge falls slightly toward the eastern end.
    west = p.intersection(S.box(-25, -12, -9.6, 12))
    connector = p.intersection(S.box(-9.6, -10, -5.42, 12))
    rear = p.intersection(S.box(-4, -10, 3, -2.12))
    long = p.intersection(S.box(-5.42, -15, 30, 20).difference(S.box(-4, -10, 3, -2.12)))
    fold(f, west, 0, [(-16, 3.02), (-12.08, 4.83), (-9.5, 3.45)], "#767376")
    fold(f, connector, 1, [(-5, 2.76), (-0.12, 4.72), (4, 2.73), (6, 2.6)], "#686468")
    fold(f, long, 1, [(-5, 2.54), (1.12, 5.13), (6, 2.94)], "#6a696a")
    fold(f, rear, 0, [(-4, 2.76), (-0.38, 4.35), (3, 2.87)], "#746f6d")
    h = Mesh()
    wall = "#d0cbc2"
    skin(h, p, f, "roof_asphalt", wall)
    bays = {
        0: [(1.98, "s"), (5.41, "s")],
        1: [(2.43, "s"), (6.43, "d"), (10.74, "w")],
        2: [(1.76, "w")],
        3: [(1.24, "w"), (2.87, "d"), (4.46, "w")],
        4: [(2.2, "w")],
        5: [(1.65, "w"), (3.16, "w"), (6.88, "w"), (10.81, "w")],
        6: [(2.28, "s"), (5.9, "w")],
        7: [
            (1.65, "w"),
            (4.61, "w"),
            (7.69, "w"),
            (10.5, "d"),
            (13.08, "w"),
            (14.36, "w"),
            (17.89, "s"),
            (20.88, "w"),
        ],
        9: [(2.46, "g"), (5.94, "g")],
    }
    for i in range(10):
        elevation(h, lod, p, i, bays.get(i, []), wall)
    # North entry on the road side and the garden landing at the south projection.
    h.box(3.52, 5.81, 5.54, 6.58, -0.42, 0.078, "concrete", "#9f968a")
    h.box(-1.76, 0.74, -8.78, -7.57, -0.31, 0.069, "wood", "#877467")
    for x in (-1.64, 0.6):
        h.box(x - 0.056, x + 0.056, -8.7, -8.58, 0.02, 0.93, "wood", TRIM)
        h.box(x - 0.064, x + 0.064, -8.75, -7.53, 0.91, 1, "wood", TRIM)
    # Raised return north of the ridge beside the drive.
    h.box(-4.47, -3.64, 1.55, 3.58, 3.67, 5.82, "brick", "#9e9184")
    h.box(-4.53, -3.58, 1.5, 3.63, 5.81, 5.94, "concrete", "#aaa79e")
    m.add(h, yaw=-0.31606)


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
