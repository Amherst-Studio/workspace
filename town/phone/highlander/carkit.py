"""Shared toolkit for hand-made cars (Highlander, Acura). Needs numpy, scipy, shapely.
Axes: X right, Y forward, Z up, metres; origin on the ground, midway between the axles.

The body is ONE smooth implicit surface F(x,y,z)=0 (class Skin). A panel is a region cut out of it, meshed by adding
points where the flat triangles miss the surface or its normal, and given a rolled edge, so shut lines have real depth.
Normals come from the surface itself, never from the triangles, which keeps reflections calm."""
import numpy as np, json, math, struct
import shapely
from shapely.geometry import Polygon
from scipy.spatial import Delaunay
from scipy.interpolate import CubicSpline
A = np.asarray
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * t * (t * (6 * t - 15) + 10)
def smax(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.maximum(a, b) + h ** 3 * k / 6
def smin(a, b, k): return -smax(-a, -b, k)
def spline(xs, ys):
    """Smooth curve through the points, straight on beyond the ends."""
    c = CubicSpline(xs, ys, bc_type='natural'); a, b = xs[0], xs[-1]; da, db = c(a, 1), c(b, 1); ya, yb = c(a), c(b)
    return lambda x: np.where(x < a, ya + da * (x - a), np.where(x > b, yb + db * (x - b), c(np.clip(x, a, b))))
def lin(h):
    """'#rrggbb' to linear light."""
    h = h.lstrip('#'); c = A([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

SLOTS = ['paint', 'plastic', 'rubber', 'chrome', 'alloy', 'steel', 'tyre', 'glass', 'glass_dark', 'glass_band', 'lens', 'lens_red', 'lens_amber', 'reflector',
         'leather', 'fabric', 'soft', 'satin', 'wood', 'gloss', 'mirror', 'plate', 'under', 'clear',
         'lamp_low', 'lamp_high', 'lamp_fog', 'lamp_turn', 'lamp_tail', 'lamp_brake', 'lamp_reverse', 'glow_dials', 'glow_radio', 'glow_compass', 'glow_shift', 'glow_dome', 'frame']
DOUBLE = ['tyre', 'rubber', 'frame', 'under', 'plate', 'clear']   # thin things: draw both sides (glass has its inner side modelled)

# ------------------------------------------------------------------ container
class Car:
    """Collects triangles per part and material slot, in car space; the writer moves them to the pivot of their part."""
    def __init__(s): s.parts = {}; s.ch = []; s.frozen = {}
    def part(s, name, pivot=(0, 0, 0), parent=None, group='exterior', **kw): s.parts[name] = dict(name=name, pivot=[float(round(c, 5)) for c in pivot], parent=parent, group=group, **kw); return name
    def add(s, part, slot, color, P, N, T, uv=None, mirror=None, dirt=None):
        """mirror: name of the part that gets the mirrored copy (x -> -x)."""
        if part not in s.parts: raise KeyError(part)
        P = A(P, float); N = unit(A(N, float)); T = A(T, int).reshape(-1, 3)
        if not len(T): return
        ar = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); T = T[ar > 1e-9]
        col = np.broadcast_to(lin(color) if isinstance(color, str) else A(color, float), (len(P), 3)).copy()
        uv = P[:, [1, 2]] if uv is None else A(uv, float); d = np.zeros(len(P)) if dirt is None else np.broadcast_to(dirt, len(P)).copy()
        s.ch.append([part, SLOTS.index(slot), P, N, uv, col, d, T])
        if mirror: s.add(mirror, slot, color, P * [-1, 1, 1], N * [-1, 1, 1], T[:, ::-1], uv, None, dirt)
    def freeze(s, n0):
        """Everything added since n0 = len(car.ch) keeps all its triangles (lettering)."""
        for i in range(n0, len(s.ch)): s.frozen[i] = True
    def solid(s, part, slot, color, m, crease=42, mirror=None, uv=None):
        """Plain mesh (P, T) with computed normals."""
        P, N, T = soft(*m, crease); s.add(part, slot, color, P, N, T, uv(P) if callable(uv) else None, mirror)
    def tris(s, f=lambda p, sl: True): return sum(len(c[7]) for c in s.ch if f(c[0], SLOTS[c[1]]))

def soft(P, T, crease=42):
    """Normals for plain meshes: smooth over edges flatter than crease degrees. Returns split P, N, T."""
    P = A(P, float); T = A(T, int); _, w = np.unique(np.round(P / 2e-5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel()
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 1e-10; T = T[ok]; fu = unit(fn[ok]); c = math.cos(math.radians(crease)); ang = np.zeros((len(T), 3))
    for k in range(3): a = unit(P[T[:, (k + 1) % 3]] - P[T[:, k]]); b = unit(P[T[:, (k + 2) % 3]] - P[T[:, k]]); ang[:, k] = np.arccos(np.clip((a * b).sum(1), -1, 1))
    f = np.repeat(np.arange(len(T)), 3); vid = w[T.ravel()]; an = ang.ravel(); o = np.argsort(vid, kind='stable'); st = np.r_[0, np.nonzero(np.diff(vid[o]))[0] + 1, len(o)]; N = np.zeros((len(f), 3))
    for a, b in zip(st, st[1:]): i = o[a:b]; n = fu[f[i]]; N[i] = (((n @ n.T) >= c - 1e-9) * an[i]) @ n
    N = unit(N); Q = P[T.ravel()]; k = np.c_[np.round(Q / 2e-5), np.round(N * 500)].astype(np.int64); _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    return Q[first], N[first], inv.ravel().reshape(-1, 3)

# ------------------------------------------------------------------ simple solids; each returns (P, T)
def join(*ms):
    P, T, n = [], [], 0
    for p, t in ms: p = A(p, float).reshape(-1, 3); P.append(p); T.append(A(t, int).reshape(-1, 3) + n); n += len(p)
    return np.concatenate(P), np.concatenate(T)
def grid(R, close_u=False, close_v=False):
    """R: array (nu, nv, 3). Front side is du x dv."""
    R = A(R, float); nu, nv = R.shape[:2]; i, j = np.meshgrid(np.arange(nu if close_u else nu - 1), np.arange(nv if close_v else nv - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); I, J = (i + 1) % nu, (j + 1) % nv
    f = lambda a, b: a * nv + b; return R.reshape(-1, 3), np.concatenate([np.c_[f(i, j), f(I, j), f(I, J)], np.c_[f(i, j), f(I, J), f(i, J)]])
def both(m, t=.0015): return join(m, (m[0] - soft_n(m) * t, m[1][:, ::-1]))
def soft_n(m): f = np.cross(m[0][m[1][:, 1]] - m[0][m[1][:, 0]], m[0][m[1][:, 2]] - m[0][m[1][:, 0]]); n = np.zeros_like(m[0]); [np.add.at(n, m[1][:, k], f) for k in range(3)]; return unit(n)
def flip(m): return m[0], m[1][:, ::-1]
def move(m, at=(0, 0, 0), M=None): return (m[0] @ A(M).T if M is not None else m[0]) + A(at, float), (m[1] if M is None or np.linalg.det(A(M)) > 0 else m[1][:, ::-1])
def rot(axis, deg): a = unit(A(axis, float)); t = math.radians(deg); K = A([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
def rrect(w, h, r, n=3):
    """Rounded rectangle, counter-clockwise, centred. r may be four radii (++, -+, --, +-)."""
    rs = np.broadcast_to(r, 4); a = np.linspace(0, math.pi / 2, n + 1); o = []
    for k, (i, j) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): q = min(rs[k], w / 2 - 1e-5, h / 2 - 1e-5); o.append(np.c_[i * (w / 2 - q) + q * np.cos(a + k * math.pi / 2), j * (h / 2 - q) + q * np.sin(a + k * math.pi / 2)])
    return np.concatenate(o)
def fan(ring, up=True): n = len(ring); return A(ring, float), A([(0, i, i + 1) if up else (0, i + 1, i) for i in range(1, n - 1)])
def outward(m):
    """Turn a closed mesh inside in, outside out."""
    P, T = m; a, b, c = (P[T[:, k]] - P.mean(0) for k in range(3)); return m if (a * np.cross(b, c)).sum() >= 0 else flip(m)
def loft(rings, caps=(True, True)):
    R = A(rings, float); m = [grid(R.transpose(1, 0, 2), close_u=True)]
    if caps[0]: m.append(fan(R[0], False))
    if caps[1]: m.append(fan(R[-1], True))
    m = join(*m); a = R.mean(1); q = R[len(R) // 2] - a[len(R) // 2]; d = a[-1] - a[0]                  # which way round are the rings?
    ar = sum(np.cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q))); d = d if np.linalg.norm(d) > 1e-6 else A([0, 0, 1.]); return m if ar @ d >= 0 else flip(m)
def rbox(size, r=.01, at=(0, 0, 0), M=None, n=2, k=1, bottom=True):
    """Box with rounded edges: a rounded rectangle in x,y with bevelled top and bottom."""
    w, l, h = size; r = min(r, w / 2.01, l / 2.01, h / 2.01); a = np.linspace(0, math.pi / 2, k + 1); L = [(r * (1 - math.sin(t)), -h / 2 + r * (1 - math.cos(t))) for t in a]; L += [(i, -z) for i, z in L[::-1]]
    if not bottom: L = [(0, -h / 2)] + L[k + 1:]
    base = rrect(w, l, max(r, 1e-4), n); return move(loft([np.c_[base * [(w / 2 - i) / (w / 2), (l / 2 - i) / (l / 2)], np.full(len(base), z)] for i, z in L], (bottom, True)), at, M)
def revolve(prof, n=24, axis='x', a0=0, a1=360, wob=None):
    """prof: (radius, along axis) points. Walk it so that the visible side is on the right hand (radius to the right, axis up)... or use facing()."""
    p = A(prof, float); full = abs(a1 - a0) >= 360; t = np.radians(np.linspace(a0, a1, n + (0 if full else 1), endpoint=not full)); c, s = np.cos(t)[:, None], np.sin(t)[:, None]; r = p[None, :, 0] * (1 if wob is None else wob); z = np.broadcast_to(p[None, :, 1], (len(t), len(p)))
    R = dict(x=lambda: np.stack([z, r * c, r * s], -1), y=lambda: np.stack([r * s, z, r * c], -1), z=lambda: np.stack([r * c, r * s, z], -1))[axis](); return grid(R, close_u=full)
def tube(path, r, n=8, caps=True, up=(0, 0, 1)):
    P = A(path, float); d = unit(np.gradient(P, axis=0) if len(P) > 2 else np.repeat((P[1] - P[0])[None], 2, 0)); u = np.cross(d, A(up, float)); bad = np.linalg.norm(u, axis=1) < .05; u[bad] = np.cross(d[bad], [1, 0, .01]); u = unit(u); w = np.cross(u, d); t = np.arange(n) * 2 * np.pi / n; r = np.broadcast_to(r, len(P))
    return outward(loft([P[i] + r[i] * (np.cos(t)[:, None] * u[i] + np.sin(t)[:, None] * w[i]) for i in range(len(P))], (caps, caps))) if caps else loft([P[i] + r[i] * (np.cos(t)[:, None] * u[i] + np.sin(t)[:, None] * w[i]) for i in range(len(P))], (False, False))
def sweep(path, prof, up=(0, 0, 1), side=None, caps=True, scale=None):
    """prof: closed (sideways, up) section carried along the path. side: sideways vector per point."""
    P = A(path, float); d = unit(np.gradient(P, axis=0)); s = unit(np.cross(d, A(up, float))) if side is None else unit(np.broadcast_to(A(side, float), P.shape)); w = unit(np.cross(s, d)); q = A(prof, float); k = np.ones(len(P)) if scale is None else scale
    return loft([P[i] + k[i] * (q[:, :1] * s[i] + q[:, 1:] * w[i]) for i in range(len(P))], (caps, caps))
def facing(m, d):
    """Turn an open mesh so that its triangles mostly look towards d (a vector, or a function of the face centres)."""
    P, T = m; n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); c = P[T].mean(1); v = d(c) if callable(d) else np.broadcast_to(A(d, float), c.shape); return m if (n * v).sum() >= 0 else flip(m)
def bowl(r, depth, n=20, m=4, lip=.006, power=2.):
    """Reflector looking to +y, mouth at y=0, with a small raised ring round it."""
    a = np.linspace(0, 1, m + 1); return facing(revolve([(r * q, -depth * (1 - q ** power)) for q in a] + [(r + lip * .5, lip * .6), (r + lip, 0), (r + lip, -lip * 2)], n, 'y'), [0, 1, 0])

# ------------------------------------------------------------------ meshing a region of a surface
def rings_of(poly): return [A(r.coords)[:-1] for r in [poly.exterior, *poly.interiors]]
def largest(g): return g if g.geom_type == 'Polygon' else max((a for a in g.geoms if a.geom_type == 'Polygon'), key=lambda a: a.area)
def dense(ring, step):
    q = np.r_[ring, ring[:1]]; o = []
    for a, b in zip(q, q[1:]): n = max(1, int(math.ceil(np.linalg.norm(b - a) / step))); o.append(a + (b - a) * np.arange(n)[:, None] / n)
    return np.concatenate(o)
def thin(P3, tol, maxlen):
    """Indices kept from a closed 3D polyline (Douglas-Peucker with a longest step)."""
    n = len(P3); far = int(np.argmax(np.linalg.norm(P3 - P3[0], axis=1))); keep = {0, far}
    def go(i, j):
        if j - i < 2: return
        a, b = P3[i], P3[j % n]; k = np.arange(i + 1, j); d = b - a; L = np.linalg.norm(d); e = np.linalg.norm(np.cross(P3[k % n] - a, d), axis=1) / L if L > 1e-9 else np.linalg.norm(P3[k % n] - a, axis=1); m = int(np.argmax(e))
        if e[m] > tol or L > maxlen:
            if e[m] <= tol: m = len(k) // 2
            keep.add(int(k[m]) % n); go(i, int(k[m])); go(int(k[m]), j)
    go(0, far); go(far, n); return sorted(keep)
class Sheet: pass
def mesh_region(surf, nrm, poly, tol=.0008, ang=4., edge=.0007, maxlen=.16, squash=1., nmax=900, cand=.014, minlen=.004):
    """surf(q)->points, nrm(q, points)->normals. Returns a Sheet: P, N, T, uv, rings [(indices, outward directions)]."""
    S = lambda q: q * [squash, 1]; R = []
    for r in rings_of(poly): d = dense(r, .006); R.append(d[thin(surf(d), edge, maxlen)])
    for _ in range(9):                                                  # every border piece keeps its own circle free of other border points
        allp = S(np.concatenate(R)); new = []; hit = 0; off = 0
        for r in R:
            a = S(r); b = np.roll(a, -1, 0); m = (a + b) / 2; rad = np.linalg.norm(b - a, axis=1) / 2; D = np.linalg.norm(m[:, None] - allp[None], axis=2); n = len(r); i = np.arange(n); D[i, off + i] = 9; D[i, off + (i + 1) % n] = 9
            bad = (D.min(1) < rad * .999) & (rad * 2 > minlen); hit += bad.sum(); o = []
            for k in range(n):
                o.append(r[k])
                if bad[k]: o.append((r[k] + r[(k + 1) % n]) / 2)
            new.append(A(o)); off += n
        R = new
        if not hit: break
    Q = np.concatenate(R); pp = Polygon(R[0], R[1:]).buffer(0); shapely.prepare(pp)
    x0, y0, x1, y1 = pp.bounds; gx = max(cand, (x1 - x0) / 150); gy = max(cand, (y1 - y0) / 150); X, Y = np.meshgrid(np.arange(x0 + gx / 2, x1, gx), np.arange(y0 + gy / 2, y1, gy)); C = np.c_[X.ravel(), Y.ravel()]; C = C[shapely.contains_xy(pp, C[:, 0], C[:, 1])]
    if len(C):
        a = np.concatenate([S(r) for r in R]); b = np.concatenate([np.roll(S(r), -1, 0) for r in R]); m = (a + b) / 2; rad = np.linalg.norm(b - a, axis=1) / 2; c = S(C); C = C[(np.linalg.norm(c[:, None] - m[None], axis=2) > rad * 1.02 + .0015).all(1)]
    Pq = surf(Q); Nq = nrm(Q, Pq); Pc = surf(C) if len(C) else np.zeros((0, 3)); Nc = nrm(C, Pc) if len(C) else Pc; used = np.zeros(len(C), bool)
    for it in range(18):
        D = Delaunay(S(Q))
        if not len(C) or used.all() or len(Q) >= nmax: break
        k = D.find_simplex(S(C)); ok = (k >= 0) & ~used; tr = D.transform[k]; b = np.einsum('nij,nj->ni', tr[:, :2], S(C) - tr[:, 2]); b = np.c_[b, 1 - b.sum(1)]; v = D.simplices[k]
        pi = np.einsum('ni,nij->nj', b, Pq[v]); ni = unit(np.einsum('ni,nij->nj', b, Nq[v])); ep = np.abs(((pi - Pc) * Nc).sum(1)) / tol; en = np.degrees(np.arccos(np.clip((ni * Nc).sum(1), -1, 1))) / ang; e = np.where(ok, np.nan_to_num(np.maximum(ep, en)), 0)
        if e.max() < 1: break
        o = np.lexsort((-e, k)); f = np.r_[True, k[o][1:] != k[o][:-1]]; pick = o[f]; pick = pick[e[pick] >= 1]; pick = pick[np.argsort(-e[pick])][:max(1, nmax - len(Q))]
        used[pick] = True; Q = np.r_[Q, C[pick]]; Pq = np.r_[Pq, Pc[pick]]; Nq = np.r_[Nq, Nc[pick]]
    T = D.simplices.copy(); cen = Q[T].mean(1); T = T[shapely.contains_xy(pp, cen[:, 0], cen[:, 1])]
    fn = np.cross(Pq[T[:, 1]] - Pq[T[:, 0]], Pq[T[:, 2]] - Pq[T[:, 0]]); w = (fn * Nq[T].sum(1)).sum(1) < 0; T[w] = T[w][:, ::-1]
    s = Sheet(); s.P, s.N, s.T, s.uv, s.surf = Pq, Nq, T, Q, surf; s.rings = []; i = 0
    for r in R:                                                         # outward direction on the surface
        n = len(r); d = unit(np.roll(r, -1, 0) - np.roll(r, 1, 0)); o2 = np.c_[d[:, 1], -d[:, 0]]; o2 = o2 if Polygon(r).exterior.is_ccw else -o2; o2 = -o2 if i else o2
        e = surf(r + o2 * 1e-4) - surf(r - o2 * 1e-4); nn = Nq[i:i + n]; e = unit(e - (e * nn).sum(1)[:, None] * nn); s.rings.append((np.arange(i, i + n), e)); i += n
    return s
def flange(s, bev=.0015, depth=.012, which=None, keep=None):
    """Rolled edge round a sheet: (P, N, T). keep(P)->bool picks the border points that get one."""
    P, N, T, m = [np.zeros((0, 3))], [np.zeros((0, 3))], [np.zeros((0, 3), int)], 0
    for j, (idx, o) in enumerate(s.rings):
        if which is not None and j not in which: continue
        p, q = s.P[idx], s.N[idx]; b = p + o * bev - q * bev; c = b - q * depth; n = len(idx); k = np.arange(n); l = (k + 1) % n; on = np.ones(n, bool) if keep is None else keep(p); g = on & on[l]; k, l = k[g], l[g]
        t = np.concatenate([np.c_[k, k + n, l], np.c_[l, k + n, l + n], np.c_[k + n, k + 2 * n, l + n], np.c_[l + n, k + 2 * n, l + 2 * n]]); Q = np.r_[p, b, c]; M = np.r_[q, o, o]
        f = np.cross(Q[t[:, 1]] - Q[t[:, 0]], Q[t[:, 2]] - Q[t[:, 0]]); w = (f * M[t].sum(1)).sum(1) < 0; t[w] = t[w][:, ::-1]; P.append(Q); N.append(M); T.append(t + m); m += len(Q)
    return np.concatenate(P), np.concatenate(N), np.concatenate(T)
def offset(surf, nrm, d):
    """The surface moved inwards by d (number or function of q)."""
    def f(q): p = surf(q); return p - nrm(q, p) * (d(q)[:, None] if callable(d) else d)
    return f
def fdn(surf, like=None, e=6e-4):
    """Normals of any surf by finite differences, turned towards like(q, p)."""
    def f(q, p):
        a = surf(q + [e, 0]) - surf(q - [e, 0]); b = surf(q + [0, e]) - surf(q - [0, e]); n = unit(np.cross(a, b)); g = like(q, p) if callable(like) else np.broadcast_to(A(like, float), n.shape); return np.where((n * g).sum(1)[:, None] < 0, -n, n)
    return f
def plane(o, u, v): o, u, v = A(o, float), A(u, float), A(v, float); return lambda q: o + A(q)[:, :1] * u + A(q)[:, 1:] * v

# ------------------------------------------------------------------ the body surface
class Skin:
    """Body as F<0. A car class fills in F and z1.
    Wrap coordinates (u, v): u runs round the car from the middle of the front over the right side to the middle of the back, v runs up and over the edge of the roof."""
    XC, YF0, YR0, R, R2 = .45, 1.75, -1.75, .45, .35
    def F(s, p): raise NotImplementedError
    def z1(s, y): return np.full_like(y, 1.0)
    def __init__(s): a = s.R * math.pi / 2; s.u1 = s.XC; s.u2 = s.u1 + a; s.u3 = s.u2 + s.YF0 - s.YR0; s.u4 = s.u3 + a; s.U = s.u4 + s.XC
    def cast(s, O, D, t1=1.6, n=30):
        O, D = np.broadcast_arrays(A(O, float), A(D, float)); a = np.zeros(len(O)); b = np.full(len(O), t1)
        for _ in range(n): m = (a + b) / 2; i = s.F(O + D * m[:, None]) < 0; a = np.where(i, m, a); b = np.where(i, b, m)
        return O + D * ((a + b) / 2)[:, None]
    def grad(s, p, e=4e-4):
        p = A(p, float); g = np.zeros_like(p)
        for k in range(3): d = np.zeros(3); d[k] = e; g[:, k] = s.F(p + d) - s.F(p - d)
        return unit(g)
    def nrm(s, q, p): return s.grad(p)
    def ray(s, q):
        q = A(q, float); u, v = q[:, 0].copy(), q[:, 1]; sg = np.where(u < 0, -1., 1.); u = np.abs(u); w = u > s.U; u = np.where(w, 2 * s.U - u, u); sg = np.where(w, -sg, sg)
        O = np.zeros((len(q), 3)); D = np.zeros((len(q), 3)); m = u <= s.u1; O[m, 0] = u[m]; O[m, 1] = s.YF0; D[m, 1] = 1
        m = (u > s.u1) & (u <= s.u2); t = (u[m] - s.u1) / s.R; O[m, 0] = s.XC; O[m, 1] = s.YF0; D[m, 0] = np.sin(t); D[m, 1] = np.cos(t)
        m = (u > s.u2) & (u <= s.u3); O[m, 0] = s.XC; O[m, 1] = s.YF0 - (u[m] - s.u2); D[m, 0] = 1
        m = (u > s.u3) & (u <= s.u4); t = (u[m] - s.u3) / s.R; O[m, 0] = s.XC; O[m, 1] = s.YR0; D[m, 0] = np.cos(t); D[m, 1] = -np.sin(t)
        m = u > s.u4; O[m, 0] = s.XC - (u[m] - s.u4); O[m, 1] = s.YR0; D[m, 1] = -1
        z1 = s.z1(O[:, 1]); a = np.maximum(v - z1, 0) / s.R2; O[:, 2] = np.minimum(v, z1); D *= np.cos(a)[:, None]; D[:, 2] = np.sin(a); O[:, 0] *= sg; D[:, 0] *= sg; return O, D
    def surf(s, q): return s.cast(*s.ray(q))
    def uv(s, p):
        """Wrap coordinates of surface points."""
        p = A(p, float); neg = p[:, 0] < -1e-9; x = np.abs(p[:, 0]); y = p[:, 1]; u = np.zeros(len(p)); d = np.zeros(len(p)); oy = np.clip(y, s.YR0, s.YF0)
        m = y > s.YF0; a = m & (x <= s.XC); u[a] = x[a]; d[a] = y[a] - s.YF0; a = m & (x > s.XC); u[a] = s.u1 + s.R * np.arctan2(x[a] - s.XC, y[a] - s.YF0); d[a] = np.hypot(x[a] - s.XC, y[a] - s.YF0)
        a = (y <= s.YF0) & (y >= s.YR0); u[a] = s.u2 + s.YF0 - y[a]; d[a] = x[a] - s.XC
        m = y < s.YR0; a = m & (x > s.XC); u[a] = s.u3 + s.R * np.arctan2(s.YR0 - y[a], x[a] - s.XC); d[a] = np.hypot(x[a] - s.XC, y[a] - s.YR0); a = m & (x <= s.XC); u[a] = s.u4 + s.XC - x[a]; d[a] = s.YR0 - y[a]
        z1 = s.z1(oy); v = np.where(p[:, 2] <= z1, p[:, 2], z1 + s.R2 * np.arctan2(p[:, 2] - z1, np.maximum(d, 1e-6))); return np.c_[np.where(neg, np.where(y < 0, 2 * s.U - u, -u), u), v]
    def side(s, pts): p = A(pts, float); return s.cast(np.c_[np.full(len(p), .2), p[:, 0], p[:, 1]], [1., 0, 0], 1.1)
    def front(s, pts): p = A(pts, float); return s.cast(np.c_[p[:, 0], np.full(len(p), 1.3), p[:, 1]], [0, 1., 0], 1.4)
    def rear(s, pts): p = A(pts, float); return s.cast(np.c_[p[:, 0], np.full(len(p), -1.3), p[:, 1]], [0, -1., 0], 1.6)
    def top(s, pts, z=.7): p = A(pts, float); return s.cast(np.c_[p[:, 0], p[:, 1], np.full(len(p), z)], [0, 0, 1.], 1.4)
def region(uv, *runs, r=0.):
    """Polygon in flat coordinates from runs of surface points, corners rounded by r."""
    g = largest(Polygon(np.concatenate([uv(p) for p in runs])).buffer(0)); return largest(g.buffer(-r).buffer(2 * r).buffer(-r)) if r else g
def line(pts, step=.02, curve=False):
    """Points along a 2D line; curve=True draws a smooth curve through them."""
    p = A(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, d[-1], max(2, int(d[-1] / step) + 2))
    if curve and len(p) > 2: return CubicSpline(d, p, bc_type='natural')(t)
    t = np.unique(np.r_[t, d]); return np.stack([np.interp(t, d, p[:, k]) for k in range(p.shape[1])], 1)
def arc(c, r, a0, a1, n=30): t = np.radians(np.linspace(a0, a1, n)); return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]
def inset(poly, g, surf, step=.012):
    """Shrink a region by g metres measured on the surface, not in the flat coordinates."""
    out = []
    for i, r in enumerate(rings_of(poly)):
        r = dense(r, step); d = unit(np.roll(r, -1, 0) - np.roll(r, 1, 0)); n = np.c_[d[:, 1], -d[:, 0]]; n = n if Polygon(r).exterior.is_ccw else -n; n = -n if i else n
        J = np.linalg.norm(surf(r + n * 5e-4) - surf(r - n * 5e-4), axis=1) / 1e-3; out.append(r - n * (g / np.maximum(J, .2))[:, None])
    return largest(Polygon(out[0], out[1:]).buffer(0))

# ------------------------------------------------------------------ writing
def pack(car):
    """Vertices shared where equal, sorted by part and slot."""
    names = list(car.parts); groups = {}
    for part, sl, P, N, uv, col, d, T in car.ch: groups.setdefault((names.index(part), sl), []).append((np.c_[P, N, uv, col, d], T))
    V, I, sub, nv, ni = [], [], [], 0, 0
    for (p, sl) in sorted(groups):
        v, t, n = [], [], 0
        for a, b in groups[p, sl]: v.append(a); t.append(b + n); n += len(a)
        v = np.concatenate(v); t = np.concatenate(t); v = v[t.ravel()]; k = np.round(v * A([2e4] * 3 + [400] * 3 + [2000] * 2 + [400] * 4)).astype(np.int64); _, f, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
        o = np.argsort(f); rk = np.empty(len(o), int); rk[o] = np.arange(len(o)); v = v[f[o]]; t = rk[inv.ravel()].reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        V.append(v); I.append(t + nv); sub.append(dict(part=names[p], slot=SLOTS[sl], vertexStart=nv, vertexCount=len(v), indexStart=ni, indexCount=int(t.size))); nv += len(v); ni += t.size
    return np.concatenate(V), np.concatenate(I), sub
def write(path, name, cars, meta):
    """path/name.npz (as the other models: car space, triangle soup) and path/name.bin + name.json (part space, indexed)."""
    z = {'slots': np.array(SLOTS)}; blob = struct.pack('<4sIII', b'ACAR', 1, len(cars), 48); lods = []; names = list(cars[0].parts); piv = {k: A(v['pivot']) for k, v in cars[0].parts.items()}
    for i, c in enumerate(cars):
        V, I, sub = pack(c); f = V[I.ravel()]; col = np.round(np.clip(f[:, 8:11], 0, 1) * 1023).astype(int); cu, ci = np.unique(col, axis=0, return_inverse=True); L = cu / 1023; srgb = np.where(L <= .0031308, L * 12.92, 1.055 * np.maximum(L, 1e-9) ** (1 / 2.4) - .055)
        slot = np.concatenate([np.full(s['indexCount'], SLOTS.index(s['slot'])) for s in sub]); part = np.concatenate([np.full(s['indexCount'], names.index(s['part'])) for s in sub])
        z |= {f'pos{i}': f[:, :3].astype('f4'), f'nrm{i}': f[:, 3:6].astype('f4'), f'uv{i}': f[:, 6:8].astype('f4'), f'slot{i}': slot.astype('u1'), f'color{i}': ci.ravel().astype('u2'), f'colors{i}': np.array(['#%02x%02x%02x' % tuple(int(round(q * 255)) for q in r) for r in srgb]), f'dirt{i}': f[:, 11].astype('f4'), f'part{i}': part.astype('u1')}
        W = V.copy()
        for s in sub: W[s['vertexStart']:s['vertexStart'] + s['vertexCount'], :3] -= piv[s['part']]
        vo = len(blob); blob += W.astype('<f4').tobytes(); io = len(blob); blob += I.astype('<u4').tobytes(); lods.append(dict(vertexOffset=vo, vertexCount=len(V), indexOffset=io, indexCount=int(I.size), triangles=int(len(I)), submeshes=sub))
    m = dict(meta, name=name, file=name + '.bin', bytes=len(blob), vertexStride=48, vertexLayout=[['position', 3], ['normal', 3], ['uv', 2], ['colorLinear', 3], ['dirt', 1]], slots=SLOTS, doubleSided=DOUBLE, parts=list(cars[0].parts.values()), lods=lods)
    open(f'{path}/{name}.bin', 'wb').write(blob); json.dump(m, open(f'{path}/{name}.json', 'w'), indent=1); z['parts'] = np.array(names); z['meta'] = np.array(json.dumps(dict(meta, lods=len(cars), parts=m['parts']))); np.savez_compressed(f'{path}/{name}.npz', **z); return m
