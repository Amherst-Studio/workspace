"""Car skins. A body is a few smooth surfaces f(a, b) -> point; every panel is a flat outline in (a, b) laid on one of them. So gaps, arches and window openings are cut as outlines, and all normals come from the surface itself."""
from _kit import *
import shapely
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union, polygonize
from scipy.interpolate import PchipInterpolator, CubicSpline

class KMesh(Mesh):
    """Mesh that also takes triangles with ready normals."""
    def __init__(s, name=''): super().__init__(name); s.ex = []
    def tri(s, p, n, slot, color): s.ex.append((np.asarray(p, float), np.asarray(n, float), slot, color))
    def arrays(s):
        d = super().arrays() if s.f else dict(pos=np.zeros((0, 3), np.float32), nrm=np.zeros((0, 3), np.float32), uv=np.zeros((0, 2), np.float32), slot=np.zeros(0, np.uint8), color=np.zeros(0, np.uint16), colors=np.array(['#000000']))
        if not s.ex: return d
        P = np.array([e[0] for e in s.ex]); N = np.array([e[1] for e in s.ex]); g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); keep = np.linalg.norm(g, axis=1) > 2e-8; E = [e for e, k in zip(s.ex, keep) if k]; P, N, g = P[keep], N[keep], g[keep]
        rev = (g * N.sum(1)).sum(1) < 0; P[rev] = P[rev][:, ::-1]; N[rev] = N[rev][:, ::-1]; ax = np.abs(g).argmax(1); uv = np.where((ax == 0)[:, None, None], P[:, :, [1, 2]], np.where((ax == 1)[:, None, None], P[:, :, [0, 2]], P[:, :, [0, 1]]))
        old = d['colors'].tolist(); cols = sorted(set(old) | {e[3] for e in E}); ix = {c: i for i, c in enumerate(cols)}; re = np.array([ix[c] for c in old], np.uint16)
        return dict(pos=np.vstack([d['pos'], P.reshape(-1, 3)]).astype(np.float32), nrm=np.vstack([d['nrm'], N.reshape(-1, 3)]).astype(np.float32), uv=np.vstack([d['uv'], uv.reshape(-1, 2)]).astype(np.float32), slot=np.concatenate([d['slot'], np.repeat([mesh.SLOTS.index(e[2]) for e in E], 3)]).astype(np.uint8), color=np.concatenate([re[d['color']], np.repeat([ix[e[3]] for e in E], 3)]).astype(np.uint16), colors=np.array(cols))

class Surf:
    """f: arrays a, b -> (n, 3). out: a point the surface looks away from, or a direction with out_dir."""
    def __init__(s, f, away=(0, 0, .5), step=(.12, .10)): s.f = f; s.away = np.array(away, float); s.step = step; s.sgn = None
    def P(s, a, b): return s.f(np.atleast_1d(np.asarray(a, float)), np.atleast_1d(np.asarray(b, float)))
    def N(s, a, b, e=4e-3):
        a, b = np.atleast_1d(np.asarray(a, float)), np.atleast_1d(np.asarray(b, float)); n = np.cross(s.f(a + e, b) - s.f(a - e, b), s.f(a, b + e) - s.f(a, b - e)); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
        if s.sgn is None: s.sgn = 1.
        return n * s.sgn
    def orient(s, a, b):
        """Fix the outside once, from a place where it is plain."""
        s.sgn = 1.; p, n = s.P(a, b)[0], s.N(a, b)[0]; s.sgn = 1. if n @ (p - s.away) > 0 else -1.; return s
    def panel(s, m, poly, slot, color, lod=0, gap=.004, edge=.018, inner=None, mirror=False, off=0., step=None, edgec=None, outer=True, twin=None, flip=False):
        """Lay the outline poly on the surface. gap: half of it is taken off all round; edge: how deep the rim turns in; inner=(depth, slot, colour): a skin on the inside; off: raise (+) or sink (-) the whole panel; mirror: also on the other side (a -> -a); twin: mesh for that other side; flip: the rim is seen from inside, as in a lamp bucket."""
        if gap and lod == 0: poly = poly.buffer(-gap / 2, join_style='mitre')
        for g in getattr(poly, 'geoms', [poly]):
            if g.is_empty or g.area < 1e-5 or g.geom_type != 'Polygon': continue
            da, db = step or [q * (1, getattr(s, 'k1', 3.2), 9)[lod] for q in s.step]; g = shapely.geometry.polygon.orient(g.simplify((1e-5, 1e-5, .02)[lod])); x0, y0, x1, y1 = g.bounds; A = _lines(x0, x1, da, getattr(s, 'la', None) if not step else None, lod); B = _lines(y0, y1, db, getattr(s, 'lb', None) if not step else None, lod); T = []
            cuts = getattr(s, 'cuts', None) if lod == 0 and not step else None                                          # lines the triangles must follow: crests of body lines, rings round the wheels
            for i in range(len(A) - 1):
                col = g.intersection(box(A[i], y0 - 1, A[i + 1], y1 + 1))
                if col.is_empty: continue
                for j in range(len(B) - 1):
                    c = col.intersection(box(A[i] - 1, B[j], A[i + 1] + 1, B[j + 1])) if len(B) > 2 else col
                    if cuts is not None and not c.is_empty and cuts.intersects(c): c = shapely.MultiPolygon([q for q in polygonize(unary_union([c.boundary, cuts.intersection(c)])) if c.contains(q.representative_point())])
                    for q in getattr(c, 'geoms', [c]):
                        if q.geom_type != 'Polygon' or q.area < 1e-8: continue
                        if len(q.exterior.coords) == 4: T.append(np.array(q.exterior.coords)[:3]); continue
                        if len(q.exterior.coords) == 5 and q.convex_hull.area - q.area < 1e-10: k = np.array(q.exterior.coords)[:4]; T += [k[[0, 1, 2]], k[[0, 2, 3]]]; continue
                        T += [np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(q).geoms]
            if not T: continue
            es, ec = edgec if isinstance(edgec, tuple) else (slot, edgec or color)
            T = np.array(T); a, b = T[..., 0].ravel(), T[..., 1].ravel(); P, N = s.P(a, b), s.N(a, b); fg = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); fl = np.linalg.norm(fg, axis=1); fg /= np.maximum(fl, 1e-12)[:, None]; mn = N.reshape(-1, 3, 3).mean(1); fg *= np.sign((fg * mn).sum(1))[:, None]; bad = ((fg * mn).sum(1) < .45) & (fl > 1e-9); N = np.where(np.repeat(bad, 3)[:, None], np.repeat(fg, 3, 0), N); rings = []
            for r in [g.exterior, *g.interiors]: rings.append(_split(np.array(r.coords), A, B))
            for sx in ((1, -1) if mirror else (1,)):
                M = m if sx == 1 or twin is None else twin; F = np.array([sx, 1, 1.]); p, n = P * F, N * F; q = p + n * off
                kq = np.ones(len(q) // 3, bool) if off > -.02 else (np.cross(q[1::3] - q[::3], q[2::3] - q[::3]) * n[::3]).sum(1) * (np.cross(p[1::3] - p[::3], p[2::3] - p[::3]) * n[::3]).sum(1) > 0
                if off <= -.02: h = np.cross(q[1::3] - q[::3], q[2::3] - q[::3]); h /= np.maximum(np.linalg.norm(h, axis=1), 1e-12)[:, None]; h *= np.sign((h * n[::3]).sum(1))[:, None]; fl_ = (h * (n[::3] + n[1::3] + n[2::3]) / 3).sum(1) < .35; n = np.where(np.repeat(fl_, 3)[:, None], np.repeat(h, 3, 0), n)
                if outer: [M.tri(q[k:k + 3], n[k:k + 3], slot, color) for k in range(0, len(q), 3) if kq[k // 3]]
                if inner:                                                                                            # a skin deeper than a corner is round folds over: those slivers are left out
                    w = p + n * (off - inner[0]); G = np.cross(w[1::3] - w[::3], w[2::3] - w[::3]); H0 = np.cross(p[1::3] - p[::3], p[2::3] - p[::3]); keep = (G * H0).sum(1) > .3 * np.linalg.norm(G, axis=1) * np.linalg.norm(H0, axis=1) - 1e-14
                    G *= np.sign((G * n[::3]).sum(1))[:, None] / np.maximum(np.linalg.norm(G, axis=1), 1e-12)[:, None]; ni = np.where(np.repeat((G * (n[::3] + n[1::3] + n[2::3]) / 3).sum(1) < .35, 3)[:, None], np.repeat(G, 3, 0), n)
                    [M.tri(w[k:k + 3], -ni[k:k + 3], inner[1], inner[2]) for k in range(0, len(w), 3) if keep[k // 3]]
                if edge:
                    for r in rings:
                        rp, rn = s.P(r[:, 0], r[:, 1]) * F, s.N(r[:, 0], r[:, 1]) * F; o, d = rp + rn * off, rp + rn * (off - edge)
                        for k in range(len(r) - 1):
                            t = o[k + 1] - o[k]
                            if np.linalg.norm(t) < 1e-6: continue
                            w = unit(np.cross(t, rn[k])) * sx * s.sgn * (-1 if flip else 1); M.tri([o[k], o[k + 1], d[k + 1]], [w] * 3, es, ec); M.tri([o[k], d[k + 1], d[k]], [w] * 3, es, ec)
        return poly
    def strip(s, m, line, w, slot, color, off=.002, mirror=False, lod=0, h=None):
        """Raised moulding along a line in (a, b)."""
        s.panel(m, LineString(line).buffer(w / 2, cap_style='flat', join_style='mitre'), slot, color, lod, gap=0, edge=(h or off) + .003 if lod == 0 else 0, off=h or off, mirror=mirror)
def _lines(a, b, d, given=None, lod=0):
    if given is not None: g = np.asarray(given, float)[::(1, 2, 4)[lod]]; g = g[(g > a + .02) & (g < b - .02)]; return np.r_[a - 1e-4, g, b + 1e-4]
    n = max(1, int(round((b - a) / d))); L = np.linspace(a, b, n + 1); L[0] -= 1e-4; L[-1] += 1e-4; return L
def _split(r, A, B):
    out = []
    for p, q in zip(r[:-1], r[1:]):
        t = [0.]
        for L, k in ((A[1:-1], 0), (B[1:-1], 1)):
            if abs(q[k] - p[k]) > 1e-9: u = (L - p[k]) / (q[k] - p[k]); t += [float(c) for c in u if 1e-6 < c < 1 - 1e-6]
        out += [p + (q - p) * c for c in sorted(t)]
    return np.array(out + [r[-1]])
def poly(*p, r=0., k=4):
    """Outline from corners; r rounds them."""
    g = Polygon(p)
    if r: g = g.buffer(-r, join_style='mitre').buffer(r, quad_segs=k)
    return g
def circle(y, z, r, n=40): return Polygon([(y + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)])
def smoothline(P, n=400):
    """Dense curve through control points, even in arc length; also the place of each control point."""
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), 1e-9) ** .7)]; c = PchipInterpolator(t, P, axis=0); q = c(np.linspace(0, t[-1], n)); return q, np.linspace(0, t[-1], n), t, c
