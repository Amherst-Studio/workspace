"""Clean ground: turns the 0.5 m cells of a street map into surfaces with straight edges, round corners and no slivers.
Borders between lawn, walk and asphalt are traced once, as one network, so that neighbours share the same edge:
cells -> close the slivers, drop the crumbs -> trace the borders -> join them into strokes that run on through a junction -> fit straight runs, laid along the wall or road beside them
-> round the corners -> cut with the walls and the curb line -> faces -> surfaces. Used by ground.py; nothing in here knows about downtown."""
import math
from concurrent.futures import ThreadPoolExecutor
import numpy as np, shapely
from scipy import ndimage as ND
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import polygonize, substring
LAWN, WALK, PAVED = 0, 1, 2; S = .25                                          # the cells are worked on at 0.25 m
disk = lambda r: np.hypot(*np.mgrid[-int(r / S):int(r / S) + 1, -int(r / S):int(r / S) + 1]) * S <= r + 1e-6
def grow(m, r): return ND.distance_transform_edt(~m) * S <= r
def shrink(m, r): return ND.distance_transform_edt(m) * S > r
def opened(m, r): return grow(shrink(m, r), r)
def closed(m, r): return ~grow(~grow(m, r), r + S / 2)
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 1e-4]
def safe(f, a, b):
    """An overlay that survives untidy input."""
    try: return only(f(a, b, grid_size=.001))
    except shapely.errors.GEOSException: v = lambda g: only(shapely.set_precision(only(shapely.make_valid(g)), .001)); return only(f(v(a), v(b), grid_size=.001))
def only(g): return shapely.union_all(polys(g)) if not (g.geom_type in ('Polygon', 'MultiPolygon')) else g
def lines_of(g): return [l for p in polys(g) for l in [LineString(p.exterior.coords), *[LineString(i.coords) for i in p.interiors]]]
# ---- tracing
def trace(L, x0, y0):
    """All borders between different labels as chains of lattice points: (points, closed)."""
    n, m = L.shape; adj = {}
    def link(a, b): adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    for j, i in np.argwhere(L[:, 1:] != L[:, :-1]): link((i + 1, j), (i + 1, j + 1))
    for j, i in np.argwhere(L[1:] != L[:-1]): link((i, j + 1), (i + 1, j + 1))
    used = set(); out = []
    def walk_(a, b):
        c = [a, b]; used.add((a, b)); used.add((b, a))
        while len(adj[c[-1]]) == 2 and c[-1] != a:
            q = [v for v in adj[c[-1]] if v != c[-2]]; q = q[0] if q else c[-2]
            if (c[-1], q) in used: break
            used.add((c[-1], q)); used.add((q, c[-1])); c.append(q)
        return c
    for a in [k for k, v in adj.items() if len(v) != 2]:
        for b in adj[a]:
            if (a, b) not in used: out.append((walk_(a, b), False))
    for a in adj:
        for b in adj[a]:
            if (a, b) not in used: c = walk_(a, b); out.append((c, c[0] == c[-1]))
    return [(np.array(c, float) * S + (x0, y0), k) for c, k in out]
def strokes(arcs):
    """Joins the arcs that run on through a junction. Returns (points, closed, (start hangs on another stroke, end hangs on another))."""
    ends = {}
    for k, (p, c) in enumerate(arcs):
        if not c: ends.setdefault(tuple(p[0]), []).append((k, 0)); ends.setdefault(tuple(p[-1]), []).append((k, 1))
    def way(k, e): p = arcs[k][0] if e == 0 else arcs[k][0][::-1]; q = p[min(len(p) - 1, 10)] - p[0]; return q / (np.hypot(*q) or 1)
    mate = {}
    for v, E in ends.items():
        C = sorted((float(way(*a) @ way(*b)), a, b) for i, a in enumerate(E) for b in E[i + 1:] if a[0] != b[0])
        for d, a, b in C:
            if d < -.6 and a not in mate and b not in mate: mate[a] = b; mate[b] = a
    done = set(); out = []
    for k, (p, c) in enumerate(arcs):
        if k in done: continue
        done.add(k)
        if c: out.append((p, True, (False, False))); continue
        P = p; tail = (k, 1); head = (k, 0); loop = False
        while tail in mate:
            q, e = mate[tail]
            if q in done: loop = mate[tail] == head; break
            done.add(q); a = arcs[q][0] if e == 0 else arcs[q][0][::-1]; P = np.vstack([P, a[1:]]); tail = (q, 1 - e)
        while not loop and head in mate:
            q, e = mate[head]
            if q in done: break
            done.add(q); a = arcs[q][0] if e == 1 else arcs[q][0][::-1]; P = np.vstack([a[:-1], P]); head = (q, 1 - e)
        out.append((P, loop, (not loop, not loop)))
    return out
# ---- straightening
def _dp(p, tol):
    keep = np.zeros(len(p), bool); keep[0] = keep[-1] = True; st = [(0, len(p) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = p[b] - p[a]; l = np.hypot(*d); q = p[a + 1:b] - p[a]; e = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / l if l > 1e-9 else np.hypot(*q.T); i = int(e.argmax())
        if e[i] > tol: keep[a + 1 + i] = True; st += [(a, a + 1 + i), (a + 1 + i, b)]
    return np.flatnonzero(keep)
def _meet(a, u, b, v):
    c = u[0] * v[1] - u[1] * v[0]
    if abs(c) < 1e-6: return None
    w = b - a; return a + u * ((w[0] * v[1] - w[1] * v[0]) / c)
def turns(p, closed_):
    q = p[:-1] if closed_ else p; n = len(q)
    if closed_: a, b = q - np.roll(q, 1, 0), np.roll(q, -1, 0) - q
    else: a, b = q[1:-1] - q[:-2], q[2:] - q[1:-1]
    return np.degrees(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1)))
def straighten(p, closed_, ref, tol=.55, jog=2.6, pins=(), sq=True):
    """A stair of cells becomes a few straight runs. ref(x, y): directions (radians) worth following there."""
    # middles of the steps, smoothed over a metre: a slope of cells becomes a slope
    q = (p[1:] + p[:-1]) / 2; w = 5
    if len(q) < 5: return p[[0, -1]] if not closed_ else None
    if closed_: q = np.stack([ND.uniform_filter1d(q[:, k], w, mode='wrap') for k in (0, 1)], 1); s = int(np.argmax(np.hypot(*(q - q.mean(0)).T))); q = np.roll(q, -s, 0); q = np.vstack([q, q[:1]])
    else: e = np.vstack([np.repeat(p[:1], w, 0), q, np.repeat(p[-1:], w, 0)]); q = np.stack([ND.uniform_filter1d(e[:, k], w, mode='nearest') for k in (0, 1)], 1)[w:-w]; q[0] = p[0]; q[-1] = p[-1]
    I = list(_dp(q, tol)) if not closed_ else sorted({0, len(q) // 2, len(q) - 1} | {k for a, b in ((0, len(q) // 2), (len(q) // 2, len(q) - 1)) for k in a + _dp(q[a:b + 1], tol)})
    pin = [np.array(x) for x in pins]
    if pin: I = sorted(set(I) | {int(np.hypot(*(q - x).T).argmin()) for x in pin}); I = [i for k, i in enumerate(I) if k in (0, len(I) - 1) or i - I[k - 1] > 1]
    F = []
    for a, b in zip(I, I[1:]):
        s = q[a:b + 1]; L = float(np.hypot(*(s[-1] - s[0]))); t = s[2:-2] if len(s) > 12 else s; c = t.mean(0); u = np.linalg.svd(t - c, full_matrices=False)[2][0] if L > 1.5 and len(t) > 3 else (s[-1] - s[0]) / (L or 1); u = u if u @ (s[-1] - s[0]) >= 0 else -u
        if L > 2.5:
            h = math.atan2(u[1], u[0]); lim = math.radians(3 + min(5, 14 / L)); best = min(((abs((r - h + math.pi / 4) % (math.pi / 2) - math.pi / 4), r) for r in ref(*c)), default=(9, 0))
            if best[0] < lim: d = (best[1] - h + math.pi / 4) % (math.pi / 2) - math.pi / 4; u = np.array([math.cos(h + d), math.sin(h + d)])
        F.append((c, u, L))
    V = [q[i].copy() for i in I]; n = len(F)
    for k in range(0 if closed_ else 1, n):
        (a, u, la), (b, v, lb) = F[k - 1], F[k]; x = _meet(a, u, b, v) if abs(u[0] * v[1] - u[1] * v[0]) > .12 else None; o = q[I[k]]
        if any(math.dist(o, x_) < .3 for x_ in pin): V[k] = o
        elif x is not None and np.hypot(*(x - o)) < 1.1: V[k] = x
        else: V[k] = ((a + u * ((o - a) @ u)) + (b + v * ((o - b) @ v))) / 2
    if closed_: V[-1] = V[0]
    else: V[0] = F[0][0] + F[0][1] * ((q[0] - F[0][0]) @ F[0][1]); V[-1] = F[-1][0] + F[-1][1] * ((q[-1] - F[-1][0]) @ F[-1][1])
    V = tidy(np.array(V), closed_, jog, pin); return tidy(square(V, closed_, ref), closed_, jog, pin) if sq else V
def square(V, closed_, ref):
    """Long runs that nearly follow the wall or street beside them are turned about their middle until they do."""
    n = len(V) - 1; F = []
    for k in range(n):
        a, b = V[k], V[k + 1]; w = b - a; L = float(np.hypot(*w)); u = w / (L or 1); c = (a + b) / 2
        if L > 5:
            h = math.atan2(u[1], u[0]); d = min((((r - h + math.pi / 4) % (math.pi / 2) - math.pi / 4) for r in ref(*c)), key=abs, default=9)
            if abs(d) < math.radians(5.5) and abs(d) * L / 2 < .7: u = np.array([math.cos(h + d), math.sin(h + d)])
        F.append((c, u))
    O = V.copy()
    for k in range(0 if closed_ else 1, n):
        (a, u), (b, v) = F[k - 1], F[k]; x = _meet(a, u, b, v) if abs(u[0] * v[1] - u[1] * v[0]) > .12 else None; o = V[k]
        if x is None or np.hypot(*(x - o)) > 1.2: x = ((a + u * ((o - a) @ u)) + (b + v * ((o - b) @ v))) / 2
        O[k] = x
    if closed_: O[-1] = O[0]
    else: O[0] = F[0][0] + F[0][1] * ((V[0] - F[0][0]) @ F[0][1]); O[-1] = F[-1][0] + F[-1][1] * ((V[-1] - F[-1][0]) @ F[-1][1])
    return O
def tidy(V, closed_, jog=2.6, pin=()):
    """Takes out short jogs (a short run between two opposite turns) and points that turn hardly at all."""
    V = [v for v in V]
    for _ in range(200):
        P = np.array(V)
        if len(P) < (5 if closed_ else 3): break
        t = turns(P, closed_); m = len(P) - 1; hit = False
        l = np.hypot(*(P[1:] - P[:-1]).T)
        for k in np.argsort(l):
            if l[k] > jog: break
            i, j = (k, (k + 1) % m) if closed_ else (k - 1, k)
            if not closed_ and (k == 0 or k == m - 1):
                if l[k] < .7: V.pop(1 if k == 0 else -2); hit = True; break
                continue
            if any(min(math.dist(P[k], x), math.dist(P[k + 1], x)) < 1.5 for x in pin): continue
            if l[k] < .5 or t[i] * t[j] < 0 and min(abs(t[i]), abs(t[j])) > 7:
                c = (P[k] + P[k + 1]) / 2
                if closed_: R = [v for q, v in enumerate(V[:-1]) if q not in (k, (k + 1) % m)]; R.insert(min(k, len(R)), c) if (k + 1) % m else R.append(c); V = R + [R[0]]
                else: V[k:k + 2] = [c]
                hit = True; break
        if not hit:
            w = np.flatnonzero(np.abs(t) < 2.5)
            if len(w):
                k = int(w[0]); hit = True
                if closed_: R = V[:-1]; R.pop(k); V = R + [R[0]]
                else: V.pop(k + 1)
        if not hit: break
    return np.array(V)
def fillet(V, closed_, r):
    """Round corners as arcs that leave the straight runs without a kink, a point at least every 10 degrees. r(turn, x, y) -> radius wanted."""
    P = np.array(V)
    if closed_: P = P[:-1]
    n = len(P); out = [] if closed_ else [P[0]]
    for k in range(n) if closed_ else range(1, n - 1):
        a, b, c = P[k - 1], P[k], P[(k + 1) % n]; u, v = a - b, c - b; lu, lv = np.hypot(*u), np.hypot(*v)
        if min(lu, lv) < 1e-6: continue
        u, v = u / lu, v / lv; t = math.pi - math.acos(max(-1, min(1, float(u @ v))))
        if t < .02: out.append(b); continue
        want = r(math.degrees(t), *b); d = min(want * math.tan(t / 2), .49 * lu if (closed_ or k > 1) else .9 * lu, .49 * lv if (closed_ or k < n - 2) else .9 * lv); R = d / math.tan(t / 2); m = max(1, int(math.ceil(math.degrees(t) / 9))); p0 = b + u * d; w = (u + v) / np.hypot(*(u + v)); cc = b + w * (R / math.cos(t / 2)); s0 = p0 - cc; sg = 1 if u[0] * v[1] - u[1] * v[0] < 0 else -1
        for i in range(m + 1): h = sg * t * i / m; out.append(cc + (s0[0] * math.cos(h) - s0[1] * math.sin(h), s0[0] * math.sin(h) + s0[1] * math.cos(h)))
    if closed_: out.append(out[0])
    else: out.append(P[-1])
    out = np.array(out); keep = np.r_[True, np.hypot(*(out[1:] - out[:-1]).T) > .025]; keep[-1] = True; return out[keep]
def far(a, b):
    """How far the points a lie from the line b at most."""
    if len(b) < 2: return 99.
    l = LineString(b); return float(shapely.distance(shapely.points(a), l).max())
def clean_strokes(st, ref, r, tol=.55, most=.9, tight=None):
    """-> [clean line, closed, (hangs, hangs), how far the straight runs lie from the cells, raw line]. tight(x, y): how many times closer to keep there"""
    out = []
    for p, c, hang in st:
        L = np.hypot(*(p[1:] - p[:-1]).T).sum()
        if c and L < 5: continue
        best = None; pins = []; m = (p[1:] + p[:-1]) / 2; f = tight(*m.T) if tight else 1.
        if c and (o := oval(p, ref)) is not None: out.append([o, c, hang, 0., p]); continue
        for _ in range(120):                                                    # loose first; only where the line leaves the cells too far it is held to them
            for sq in (True, False):
                V = straighten(p, c, ref, tol, 2.6, pins, sq)
                if V is None or len(V) < (4 if c else 2): break
                e = shapely.distance(shapely.points(m), LineString(V)) * f
                if e.max() < most: break
            if V is None or len(V) < (4 if c else 2): break
            k = int(e.argmax()); F = fillet(V, c, r)
            if len(F) > 1 and (best is None or e[k] < best[0]): best = (float(e[k]), F)
            new = [tuple(m[(k + o) % len(m)] if c else m[min(max(k + o, 0), len(m) - 1)]) for o in (0, 10, -10, 20, -20)]; new = [z for z in new if all(math.dist(z, x) > .8 for x in pins)]
            if e[k] < most or not new: break
            pins.append(new[0])
        if best is None and not c and np.hypot(*(p[0] - p[-1])) > .05: best = (0., p[[0, -1]])
        if best: out.append([best[1], c, hang, best[0], p])
    return out
def oval(p, ref):
    """A small island as a clean rounded box, if it nearly is one."""
    g = Polygon(p).buffer(0)
    if g.geom_type != 'Polygon' or not .5 < g.area < 45: return None
    r = g.minimum_rotated_rectangle; q = list(r.exterior.coords); a, b = math.dist(q[0], q[1]), math.dist(q[1], q[2]); h = math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]); f = math.sqrt(g.area / (a * b) * 1.03); C = g.centroid
    if min(a, b) * f < 1.1: return None
    near = min((((d - h + math.pi / 4) % (math.pi / 2) - math.pi / 4) for d in ref(C.x, C.y)), key=abs, default=0); h += near if abs(near) < .35 else 0; u, v = np.array([math.cos(h), math.sin(h)]), np.array([-math.sin(h), math.cos(h)]); c = np.array([C.x, C.y]); V = np.array([c + u * a * f / 2 * s + v * b * f / 2 * t for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])
    if Polygon(V).symmetric_difference(g).area > .3 * g.area: return None
    return fillet(V, True, lambda t, x, y: min(1.2, .45 * min(a, b) * f))
def hang(st):
    """The end of a stroke that stopped at a junction is drawn on, or back, to the clean line of the stroke that runs through it; where none does the ends share one point."""
    L = [LineString(q[0]) for q in st]; through = {}; ends = {}
    for k, (p, c, h, d, raw) in enumerate(st):
        for v in map(tuple, raw if c else raw[1:-1]): through.setdefault(v, []).append(k)
        for e in (0, 1):
            if not c: (ends if h[e] else through).setdefault(tuple(raw[-e]), []).append((k, e) if h[e] else k)
    P = [q[0].copy() for q in st]; add = []
    for v, E in ends.items():
        T = through.get(v, [])
        if not T: m = np.mean([P[k][-e] for k, e in E], 0)
        for k, e in E:
            q = P[k] if e == 0 else P[k][::-1]; a = q[0]
            if T:
                g = min((L[i] if i != k else substring(L[i], 1.5 if e == 0 else 0, max(1.6, L[i].length - (1.5 if e else 0))) for i in T), key=lambda l: l.distance(Point(a)));       # a path may end on itself
                u = q[0] - q[1]; l = np.hypot(*u); u = u / (l or 1); ray = LineString([a - u * min(1.2, l * .9), a + u * 2]); X = [x for g_ in [ray.intersection(g)] for x in (g_.geoms if hasattr(g_, 'geoms') else [g_]) if x.geom_type == 'Point']
                if X: x = min(X, key=lambda z: z.distance(Point(a))); z = np.array([x.x, x.y]) + u * .02
                else: x = g.interpolate(g.project(Point(a))); z = np.array([x.x, x.y]); w = z - a; z = z + w / (np.hypot(*w) or 1) * .02
            else: z = m
            if len(E) == 1 and not T: u = q[0] - q[1]; z = a + u / (np.hypot(*u) or 1) * 2           # at the edge of the cells: out over it
            if np.hypot(*(z - a)) > .003: add.append(np.array([a, z]))                      # the lines themselves stay where they are: another may hang on them
    return P + add
# ---- narrow walks: a middle line and a steady width
def longest(cells_):
    """The longest way through a set of cells (as (row, column)), from end to end."""
    import heapq
    C = set(map(tuple, cells_)); N = [(a, b, math.hypot(a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    def far_(s0):
        D = {s0: 0.}; Q = [(0., s0)]; back = {}
        while Q:
            d, c = heapq.heappop(Q)
            if d > D[c]: continue
            for a, b, l in N:
                n = (c[0] + a, c[1] + b)
                if n in C and d + l < D.get(n, 1e9): D[n] = d + l; back[n] = c; heapq.heappush(Q, (d + l, n))
        e = max(D, key=D.get); p = [e]
        while p[-1] in back: p.append(back[p[-1]])
        return e, p, D[e]
    e, _, _ = far_(next(iter(C))); _, p, l = far_(e); return p, l
def ribbons(masks, all_, off, x0, y0, ref, r=1.45):
    """Paths narrower than 2 r in the cells of masks {surface: cells}. off: walls and streets. -> {surface: [(area, middle line)]}, and the cells they stood for.
    Where paths meet in a small patch, they are led to one point there and the patch goes."""
    t = ~off & all_ & ~opened(all_, r); solid = all_ & ~t; lb, n = ND.label(solid & ~off, np.ones((3, 3))); dist = ND.distance_transform_edt(all_) * S; node = {}; hits = {}
    for q, sl in enumerate(ND.find_objects(lb), 1):
        m = lb[sl] == q; big = tuple(slice(max(0, v.start - 2), v.stop + 2) for v in sl)
        if m.sum() * S * S > 26 or dist[sl][m].max() > 2.3 or (ND.binary_dilation(lb[big] == q, iterations=2) & off[big]).any(): continue
        c = np.argwhere(m).mean(0); node[q] = (x0 + (c[1] + sl[1].start + .5) * S, y0 + (c[0] + sl[0].start + .5) * S)
    found = []; gone = np.zeros_like(all_)
    for kind, M in masks.items():
        lt, n = ND.label(t & M, np.ones((3, 3)))
        for q, sl in enumerate(ND.find_objects(lt), 1):
            m = lt[sl] == q; left = m.copy()
            for _ in range(12):
                L, k = ND.label(left, np.ones((3, 3)))
                if not k: break
                z = ND.sum_labels(left, L, range(1, k + 1)); j = int(z.argmax()) + 1
                if z.max() * S * S < 1.1: break
                c = np.argwhere(L == j); p, l = longest(c); l *= S; w = len(c) * S * S / max(l, .1); near = np.zeros_like(m)
                for a, b in p: near[a, b] = True
                zone = grow(near, max(.8, w * .8)) & left; left &= ~zone; W_ = 2 * dist[sl][near]
                if l < 2 or w > 2.9 or l < 1.4 * w or np.percentile(W_, 90) - np.percentile(W_, 30) > .95: continue
                bg = tuple(slice(max(0, v.start - 2), v.stop + 2) for v in sl); zb = np.zeros(all_[bg].shape, bool); o_ = sl[0].start - bg[0].start, sl[1].start - bg[1].start; zb[o_[0]:o_[0] + zone.shape[0], o_[1]:o_[1] + zone.shape[1]] = zone
                if (ND.binary_dilation(zb) & ~zb & all_[bg]).sum() * S > .45 * l + 2 * w: continue          # the rim of something wider, not a path
                q_ = np.array([(x0 + (b + sl[1].start + .5) * S, y0 + (a + sl[0].start + .5) * S) for a, b in p]); w_ = max(1.2, min(2.8, round(w * 5) / 5)); f = 9
                P_ = np.stack([x0 + (c[:, 1] + sl[1].start + .5) * S, y0 + (c[:, 0] + sl[0].start + .5) * S], 1); T = shapely.STRtree(shapely.points(P_)); I = [T.query(Point(v).buffer(max(.7, w * .7))) for v in q_]; mid = np.array([P_[i].mean(0) if len(i) else v for i, v in zip(I, q_)])
                e = np.vstack([np.repeat(mid[:1], f, 0), mid, np.repeat(mid[-1:], f, 0)]); g = np.stack([ND.uniform_filter1d(e[:, i], 7, mode='nearest') for i in (0, 1)], 1)[f:-f]; V = straighten(g, False, ref, .3, 2.2) if len(g) > 5 else g[[0, -1]]
                if V is None or len(V) < 2 or math.dist(V[0], V[-1]) < .3: continue
                ends = []
                for i in (0, 1):                                                      # the ends run on into what they lead to
                    a, b = (V[0], V[1]) if i == 0 else (V[-1], V[-2]); u = a - b; u = u / (np.hypot(*u) or 1); hit = None; to = None
                    for v in [a + u * s for s in np.arange(.1, 2.6, .15)]:
                        j_, i_ = int((v[1] - y0) / S), int((v[0] - x0) / S)
                        if not (0 <= j_ < M.shape[0] and 0 <= i_ < M.shape[1]): hit = v; break
                        if all_[j_, i_] and not zone_at(zone, sl, j_, i_): hit = v; to = int(lb[j_, i_]); break
                    if to not in node:                                                 # a patch beside the end, if none lies ahead
                        k_ = min(node, key=lambda q: math.dist(node[q], a), default=None)
                        if k_ is not None and math.dist(node[k_], a) < 1.9: to = k_
                    if to in node: ends.append(to); hits.setdefault(to, []).append(len(found))
                    else: ends.append(None if hit is None else tuple(hit + u * .7))
                found.append([kind, V, w_, ends, (sl, zone)])
    drop = {q for q, h in hits.items() if len(h) > 1}; out = {k: [] for k in masks}; joins = []
    lines = [LineString(f[1]) for f in found]
    for n_, (kind, V, w, ends, (sl, zone)) in enumerate(found):
        for i in (0, 1):
            e = ends[i]; z = node[e] if isinstance(e, int) else e
            if not (isinstance(e, int) and e in drop):                                # or it leads into the side, or the end, of another path
                q = Point(V[0] if i == 0 else V[-1]); o = min((j for j in range(len(lines)) if j != n_), key=lambda j: lines[j].distance(q), default=None)
                if o is not None and lines[o].distance(q) < found[o][2] / 2 + 1.5: x = lines[o].interpolate(lines[o].project(q)); V = np.vstack([[(x.x, x.y)], V]) if i == 0 else np.vstack([V, [(x.x, x.y)]]); joins.append((kind, x.buffer(min(w, found[o][2]) / 2, quad_segs=8))); continue
            if z is None: continue
            if isinstance(e, int) and e not in drop: a, b = (V[0], V[1]) if i == 0 else (V[-1], V[-2]); u = a - b; z = tuple(a + u / (np.hypot(*u) or 1) * .9)
            V = np.vstack([[z], V]) if i == 0 else np.vstack([V, [z]])
        V = fillet(tidy(V, False, .9), False, lambda t, x, y: max(1.0, 7 - t * .07)); g = LineString(V); a = shapely.union_all([g.buffer(w / 2, cap_style=2, quad_segs=8)] + [Point(node[e]).buffer(w / 2 + .05, quad_segs=8) for e in ends if isinstance(e, int) and e in drop]); out[kind].append((a, g)); gone[sl] |= zone
    # what touched on the map touches again: path and path, path and dropped patch
    at = np.full(all_.shape, -1); put = [None] * len(found); idx = {k: 0 for k in masks}
    for n_, f in enumerate(found): put[n_] = out[f[0]][idx[f[0]]]; idx[f[0]] += 1; sl, z = f[4]; at[sl][z] = n_
    for q, i in enumerate(sorted(drop)): at[lb == i] = 10000 + q
    dn = sorted(drop); P_ = set()
    for da, db in ((0, 1), (1, 0), (1, 1), (1, -1), (0, 2), (2, 0)):
        h, w_ = at.shape; a = at[:h - da, max(0, -db):w_ - max(0, db)]; b_ = at[da:, max(0, db):w_ + min(0, db)]; m = (a >= 0) & (b_ >= 0) & (a != b_); P_ |= {(min(p), max(p)) for p in set(zip(a[m].tolist(), b_[m].tolist()))}
    for i, j in P_:
        if i >= 10000: continue
        A_, g = put[i]; w = found[i][2]
        if j >= 10000: q = Point(node[dn[j - 10000]]); o = found[i][0]
        else: q = put[j][1]; w = min(w, found[j][2]); o = found[i][0]
        if g.distance(q) > .05 and not (j < 10000 and A_.intersection(put[j][0]).area > .5 * w * w): a, b = shapely.ops.nearest_points(g, q); joins.append((o, LineString([a, b]).buffer(w / 2, quad_segs=8)))
    for k, a in joins: out[k].append((a, LineString([a.centroid, a.centroid])))
    # where each path touched anything else on the map: (surface, width, its area, middle line, place)
    touch = []; gone |= np.isin(lb, list(drop)); 
    for n_, f in enumerate(found):
        sl, z = f[4]; big = tuple(slice(max(0, v.start - 2), v.stop + 2) for v in sl); m = ND.binary_dilation(at[big] == n_, np.ones((3, 3))) & all_[big] & (at[big] != n_); l_, k = ND.label(m, np.ones((3, 3)))
        for c in ND.center_of_mass(m, l_, range(1, k + 1)): touch.append((f[0], f[2], *put[n_], (x0 + (c[1] + big[1].start + .5) * S, y0 + (c[0] + big[0].start + .5) * S)))
    big_ = all_ & (at < 0)
    for q, i in enumerate(dn):                                                        # and each patch
        sl = ND.find_objects((lb == i).astype(int))[0]; big = tuple(slice(max(0, v.start - 2), v.stop + 2) for v in sl); m = ND.binary_dilation(lb[big] == i, np.ones((3, 3))) & big_[big]; l_, k = ND.label(m, np.ones((3, 3))); h = [f for f in range(len(found)) if i in found[f][3]]; w = float(np.median([found[f][2] for f in h])) if h else 1.5; kd = found[h[0]][0] if h else WALK; p = Point(node[i])
        for c in ND.center_of_mass(m, l_, range(1, k + 1)): touch.append((kd, w, p.buffer(w / 2), LineString([p, p]), (x0 + (c[1] + big[1].start + .5) * S, y0 + (c[0] + big[0].start + .5) * S)))
    return out, gone, touch
def reach(touch, A, B, ST):
    """Every path runs on to all it touched on the map. -> {surface: [added pieces]}"""
    more = {}; L = [p for g in (A[WALK], A[PAVED], B, ST) for p in polys(g)]; T = shapely.STRtree(L)
    for kind, w, own, line, at in touch:
        c = Point(at); z = c.buffer(4.5); o = [L[i].intersection(z) for i in T.query(z)]; o = safe(shapely.difference, only(shapely.union_all([only(g) for g in o], grid_size=.001)), own.buffer(.02))
        if o.is_empty: continue
        o = shapely.union_all([p for p in polys(o) if p.area > .15]); 
        if o.is_empty or o.distance(c) > 3.4 or o.intersection(c.buffer(max(1.2, w * .8))).distance(own) < .06: continue
        b = shapely.ops.nearest_points(c, o)[1]; a = line.interpolate(line.project(b)); d = max(a.distance(b), .1); e = (b.x + (b.x - a.x) / d * .5, b.y + (b.y - a.y) / d * .5); more.setdefault(kind, []).append(LineString([a, e]).buffer(w / 2, cap_style=2))
        more[kind].append(a.buffer(w / 2))
    return more
def zone_at(z, sl, j, i):
    a, b = j - sl[0].start, i - sl[1].start; return 0 <= a < z.shape[0] and 0 <= b < z.shape[1] and z[a, b]
# ---- surfaces
def faces(lines, blocks, L, x0, y0, win):
    """The plane cut by the strokes, the walls and the curb line. blocks: [(name, area)] that win over the cells. -> {name or label: area}"""
    U = shapely.unary_union([LineString(p) for p in lines] + [l for _, g in blocks for l in lines_of(g)] + [LineString(win.exterior.coords)], grid_size=.001); out = {}
    for _, g in blocks: shapely.prepare(g)
    for f in polygonize(U):
        c = f.representative_point(); k = next((n for n, g in blocks if g.contains(c)), None)
        if k is None:
            b = f.bounds; s = max(.13, math.sqrt(f.area) / 30); X, Y = np.meshgrid(np.arange(b[0] + s / 2, b[2], s), np.arange(b[1] + s / 2, b[3], s)); m = shapely.contains_xy(f, X, Y); X, Y = (X[m], Y[m]) if m.any() else (np.array([c.x]), np.array([c.y]))
            j, i = ((Y - y0) / S).astype(int), ((X - x0) / S).astype(int); ok = (j >= 0) & (i >= 0) & (j < L.shape[0]) & (i < L.shape[1])
            k = int(np.bincount(L[j[ok], i[ok]]).argmax()) if ok.any() else LAWN
        out.setdefault(k, []).append(f)
    return {k: only(shapely.union_all(v, grid_size=.001)) for k, v in out.items()}
def thin(g, w):
    """The parts of an area narrower than w."""
    t = safe(shapely.difference, g, g.buffer(-w / 2, join_style=2).buffer(w / 2 + .004, join_style=2, mitre_limit=2.5)); return [p for p in polys(t)]
def taper(p, most=3.4):
    """The pointed tip where a curve runs into a line: not a strip."""
    r = p.minimum_rotated_rectangle
    if r.geom_type != 'Polygon': return True
    q = list(r.exterior.coords); a, b = math.dist(q[0], q[1]), math.dist(q[1], q[2]); return max(a, b) < most and p.area < .66 * a * b
def slivers(A, names=(LAWN, WALK, PAVED), w=.62, fixed=None):
    """Gives every strip narrower than w to the neighbour it shares most edge with, paving before lawn."""
    for _ in range(4):
        out = {k: [] for k in names}; to = {k: [] for k in names}; T = {}
        for k in names: L = polys(A[k]); T[k] = (shapely.STRtree(L), L)
        for k in names:
            with ThreadPoolExecutor(4) as X: found = list(X.map(lambda g: thin(g, w), T[k][1]))
            for ps in found:
                for p in ps:
                    if p.area < .02 or taper(p): continue
                    b = p.boundary; best = (0, None); z = p.buffer(.012)
                    for q in names:
                        if q == k: continue
                        t, L = T[q]; e = sum(L[i].intersection(z).area for i in t.query(z)) * (1.0 if q == LAWN else 1.6)
                        if e > best[0]: best = (e, q)
                    if best[1] is not None: out[k].append(p); to[best[1]].append(p)
        if not any(out.values()): break
        for k in names:
            g = A[k]
            if out[k]: g = safe(shapely.difference, g, shapely.union_all(out[k], grid_size=.001))
            if to[k]: g = safe(shapely.union, g, only(shapely.union_all(to[k], grid_size=.001)))
            A[k] = g
    return A
def joints(P, W, most=7):
    """Where a path changes from concrete to asphalt the joint goes straight across."""
    from shapely.ops import linemerge
    I = P.boundary.intersection(W.boundary); I = [l for l in (I.geoms if hasattr(I, 'geoms') else [I]) if l.geom_type == 'LineString']; I = linemerge(I) if len(I) > 1 else None; toP, toW = [], []
    for l in (I.geoms if hasattr(I, 'geoms') else [I] if I is not None else []):
        c = l.coords; d = math.dist(c[0], c[-1])
        if not .3 < d < most or l.length > 2 * d + 1 or l.length - d < .002: continue
        h = LineString([c[0], c[-1]])
        if l.hausdorff_distance(h) > 1.3: continue
        for f in polygonize(shapely.unary_union([l, h])):
            q = f.representative_point(); (toW if P.contains(q) else toP if W.contains(q) else []).append(f)
    f = lambda g, m, p: safe(shapely.difference, safe(shapely.union, g, only(shapely.union_all(p))) if p else g, only(shapely.union_all(m))) if m else safe(shapely.union, g, only(shapely.union_all(p))) if p else g
    return f(P, toW, toP), f(W, toP, toW)
def share(W, P, hard):
    """Hard ground as walk and asphalt: what is new goes to the one it touches more, what touches neither stays green."""
    f = lambda g: safe(shapely.intersection, g, hard); W, P = f(W), f(P); tw, tp = [shapely.STRtree(polys(g)) for g in (W, P)]; more = [], []
    for p in polys(safe(shapely.difference, hard, only(shapely.union(W, P, grid_size=.001)))):
        z = p.buffer(.01); a, b = [sum(t.geometries[i].intersection(z).area for i in t.query(z)) for t in (tw, tp)]
        if a + b > 0: more[a <= b].append(p)
    return [only(shapely.union_all([only(shapely.make_valid(g)) for g in [G, *m]], grid_size=.001)) for G, m in zip((W, P), more)]
def polish(A, B, ST, r=.5, join=True):
    """Every free corner gets at least this radius, inside and out; notches and spikes smaller than that go."""
    q = 10; opn = lambda g, r: g.buffer(-r, quad_segs=q).buffer(r, quad_segs=q); cls = lambda g, r: g.buffer(r, quad_segs=q).buffer(-r, quad_segs=q); un = lambda *a: only(shapely.union_all([only(shapely.make_valid(g)) for g in a], grid_size=.001)); sub = lambda a, b: safe(shapely.difference, a, b); cut = lambda a, b: safe(shapely.intersection, a, b)
    win = un(B, ST, *A.values()); X = un(A[WALK], A[PAVED], ST); X = un(X, sub(cls(X, r), B)); X = un(cut(opn(un(X, B), r - .05), X), ST); off = un(B, ST); hard = sub(X, off)
    # no path narrower than a metre at a waist
    all_ = un(hard, off); core_ = opn(all_, .5); neck = [p for p in polys(sub(all_, core_.buffer(.01))) if p.area > .004 and len(polys(p.buffer(.05).intersection(core_))) > 1]
    if neck: z = shapely.union_all([p.buffer(.32) for p in neck]); hard = un(hard, sub(cut(cls(un(all_, z), r), z.buffer(1)), off))
    _, P = share(A[WALK], A[PAVED], hard); hard = un(_, P); P = un(P, ST); P = un(P, sub(cls(P, r), B)); P = cut(opn(un(P, B), r - .05), P); P = cut(P, hard); P, W = joints(P, sub(hard, P))
    A = slivers({LAWN: sub(win, un(hard, off)), WALK: W, PAVED: P})
    # once more the corners, now that strips and waists are gone
    h0 = un(A[WALK], A[PAVED]); X = un(h0, ST); X = un(X, sub(cls(X, r), B)); hard = sub(un(cut(opn(un(X, B), r - .04), X), ST), off); W, P = share(A[WALK], A[PAVED], hard); hard = un(W, P)
    A = {LAWN: sub(win, un(hard, off)), WALK: W, PAVED: P}; return joined(A, B, ST) if join else A
def _tile(a): A, B, ST, t = a; q = polish(A, B, ST, join=False); return {k: shapely.to_wkb(safe(shapely.intersection, g, t)) for k, g in q.items()}
def polish_all(A, B, ST, size=90, margin=24):
    """polish in tiles, four at a time."""
    import multiprocessing; from concurrent.futures import ProcessPoolExecutor; A = {k: A[k] for k in (LAWN, WALK, PAVED)}
    x0, y0, x1, y1 = ST.union(A[LAWN]).bounds; nx, ny = math.ceil((x1 - x0) / size), math.ceil((y1 - y0) / size); J = []
    for i in range(nx):
        for j in range(ny):
            t = box(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * (j + 1) / ny); w = t.buffer(margin, join_style=2); c = lambda g: only(shapely.make_valid(only(shapely.clip_by_rect(g, *w.bounds)))); J.append(({k: c(g) for k, g in A.items()}, c(B), c(ST), t))
    with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context('fork')) as X: R = list(X.map(_tile, J))
    A = swept(slivers({k: only(shapely.union_all([only(shapely.make_valid(shapely.from_wkb(r[k]))) for r in R], grid_size=.001)) for k in A}))
    # where two tiles did not agree there is a step on their border: those places once more, as a whole
    xs, ys = [x0 + (x1 - x0) * i / nx for i in range(1, nx)], [y0 + (y1 - y0) * j / ny for j in range(1, ny)]; M = []
    for g in (A[WALK], A[PAVED]):
        for l in lines_of(g):
            c = np.array(l.coords); t = np.abs(turns(c, True)); on = np.zeros(len(t), bool)
            for i, v in ((0, xs), (1, ys)):
                for a in v: on |= np.abs(c[:-1, i] - a) < .004
            M += [Point(p).buffer(2) for p in c[:-1][on & (t > 14)]]
    print('steps between tiles', len(M)); return joined(again(A, B, ST, shapely.union_all(M)) if M else A, B, ST)
def again(A, B, ST, m):
    """polish, only around m."""
    far_, w = m.buffer(16), m.buffer(5); c = lambda g: only(safe(shapely.intersection, g, far_)); A0 = polish(slivers({k: c(g) for k, g in A.items()}), c(B), c(ST), join=False)
    return swept({k: safe(shapely.union, safe(shapely.difference, A[k], w), safe(shapely.intersection, A0[k], w)) for k in A})
def joined(A, B, ST, tol=.012):
    """The areas again with truly shared edges and without points that say nothing."""
    G = dict(A, B=B, S=ST); U = shapely.unary_union([l for g in G.values() for l in lines_of(g)], grid_size=.002); F = list(polygonize(U)); C = {}; T = {k: (shapely.STRtree(L), L) for k, g in G.items() for L in [polys(g)]}
    for f in F:
        c = f.representative_point(); k = next((k for k in ('B', 'S', WALK, PAVED, LAWN) for i in T[k][0].query(c, 'within')), LAWN); C.setdefault(k, []).append(f)
    K = [k for k in C if k in A]; q = shapely.coverage_simplify(np.array([only(shapely.union_all(C[k], grid_size=.002)) for k in K]), tol, simplify_boundary=False); return dict(zip(K, eased([only(shapely.make_valid(g)) if not g.is_valid else g for g in q])))
def weld(G, hid, near=.03):
    """Corner points closer together than this become one, the same one in every area; a point on a wall or curb line stays."""
    key = lambda c: (round(c[0], 4), round(c[1], 4)); E = lines_of(hid); T = shapely.STRtree(E); to = {}; held = {}
    def fixed(k):
        if k not in held: held[k] = len(T.query(Point(k), 'dwithin', distance=.004)) > 0
        return held[k]
    def root(k):
        while k in to: k = to[k]
        return k
    for g in G:
        for l in lines_of(g):
            c = np.array(l.coords); d = np.hypot(*(c[1:] - c[:-1]).T)
            for i in np.flatnonzero(d < near):
                a, b = root(key(c[i])), root(key(c[i + 1]))
                if a == b or math.dist(a, b) > near * 1.5 or fixed(a) and fixed(b) and math.dist(a, b) > .02: continue
                if fixed(a): a, b = b, a
                to[a] = b
    ring = lambda r: [root(key(c)) for c in r.coords]
    def clean(r): q = [c for i, c in enumerate(r) if i == 0 or c != r[i - 1]]; return q if len(q) > 3 else None
    out = []
    for g in G:
        L = []
        for p in polys(g):
            e = clean(ring(p.exterior)); e and L.append(only(shapely.make_valid(Polygon(e, [q for i in p.interiors if (q := clean(ring(i)))]))))
        out.append(only(shapely.union_all(L)))
    return out
def eased(G, lo=14, hi=48, cut=.09, skip=None):
    """A last blunt corner in a curve is cut into two halves, or dropped beside a very short side, the same way in every area that has it."""
    key = lambda c: (round(c[0], 4), round(c[1], 4))
    for turn_ in range(8):
        near = {}; new = {}; R = [[np.array(r.coords)[:-1] for p in polys(g) for r in (p.exterior, *p.interiors)] for g in G]
        for rs in R:
            for r in rs:
                for a, b, c in zip(np.roll(r, 1, 0), r, np.roll(r, -1, 0)): near.setdefault(key(b), set()).update((key(a), key(c)))
        for rs in R:
            for r in rs:
                if len(r) < 6: continue
                t = np.abs(turns(np.vstack([r, r[:1]]), True))
                short = np.hypot(*(r - np.roll(r, 1, 0)).T) < .05
                for k in np.flatnonzero(((t > lo) & (t < hi)) | (short & (t < hi))):
                    a, b, c = r[k - 1], r[k], r[(k + 1) % len(r)]; la, lc = np.hypot(*(a - b)), np.hypot(*(c - b))
                    if len(near[key(b)]) != 2 or key(a) in new or key(c) in new or skip is not None and len(skip.query(Point(b).buffer(.03), 'intersects')): continue
                    new[key(b)] = {key(a): None, key(c): None} if min(la, lc) < .05 else {key(q): b + (q - b) * min(cut / l, .4) for q, l in ((a, la), (c, lc))}
        if not new: break
        def ring(r):
            c = np.array(r.coords)[:-1]; out = []
            for a, b, d in zip(np.roll(c, 1, 0), c, np.roll(c, -1, 0)): n = new.get(key(b)); out += [q for q in (n[key(a)], n[key(d)]) if q is not None] if n and key(a) in n and key(d) in n else [b]
            return out if len(out) > 3 else c
        G = [only(shapely.union_all([only(shapely.make_valid(Polygon(ring(p.exterior), [ring(i) for i in p.interiors]))) for p in polys(g)])) for g in G]
    return G
def swept(A, least=.3):
    """Splinters go to the surface beside them."""
    for k in list(A):
        L = {o: polys(A[o]) for o in A}; T = {o: shapely.STRtree(L[o]) for o in A}; to = {o: [] for o in A}
        for p in (p for p in L[k] if p.area < least):
            z = p.buffer(.01); a = {o: sum(L[o][i].intersection(z).area for i in T[o].query(z)) * (1 if o == LAWN else 1.6) for o in A if o != k}; best = max(a, key=a.get)
            if a[best] > 1e-5: to[best].append(p)
        gone = [p for v in to.values() for p in v]
        if gone: A[k] = safe(shapely.difference, A[k], only(shapely.union_all(gone, grid_size=.001)))
        for o, v in to.items():
            if v: A[o] = safe(shapely.union, A[o], only(shapely.union_all(v, grid_size=.001)))
    return A
def mend(A, hid, wide=(1.3, .8, .5)):
    """A step left where two windows of work met: a straight line across it, between the two surfaces that have it."""
    n = 0
    for turn_ in range(3):
        M = []
        for k in (WALK, PAVED):
            for l in lines_of(A[k]):
                c = np.array(l.coords); d = np.hypot(*(np.roll(c[:-1], 1, 0) - c[:-1]).T); keep = d > .02; c = c[:-1][keep]
                if len(c) < 4: continue
                t = np.abs(turns(np.vstack([c, c[:1]]), True)); M += [tuple(p) for p in c[t > 48]]
        if not M: break
        T = shapely.STRtree(L := polys(hid)); done = []; change = 0
        for p in M:
            c = Point(p)
            if any(math.dist(p, q) < 2.7 for q in done): continue
            for r in wide:
                z = c.buffer(r)
                if len(T.query(z, 'intersects')): continue
                q = {k: shapely.intersection(A[k], z, grid_size=.001) for k in A}; on = [k for k in q if q[k].area > .002 * r * r]
                if len(on) != 2: continue
                a, b = on; j = q[a].boundary.intersection(q[b].buffer(.004)); ends = [e for e in polys(z.boundary.buffer(.01).intersection(j.buffer(.01)))]
                if len(ends) != 2: continue
                u, v = [np.array(e.centroid.coords[0]) for e in ends]; w = (v - u) / (np.hypot(*(v - u)) or 1); cut = LineString([u - w * r * 2, v + w * r * 2]); from_ = [g for g in shapely.ops.split(z, cut).geoms]
                if len(from_) != 2: continue
                first = from_[0].intersection(q[a]).area / from_[0].area > from_[1].intersection(q[a]).area / from_[1].area; za, zb = from_ if first else from_[::-1]
                A[a] = safe(shapely.union, safe(shapely.difference, A[a], z), za); A[b] = safe(shapely.union, safe(shapely.difference, A[b], z), zb); done.append(p); change += 1; break
        n += change
        if not change: break
    print('steps mended', n); return dict(zip(A, eased(list(A.values()), hi=62, cut=.45, skip=T if n else None))) if n else A
def grid(g, size=48):
    """The same area cut along a grid."""
    out = []
    for p in polys(g):
        a, b, c, d = [int(math.floor(v / size)) for v in p.bounds]
        out += [p] if a == c and b == d else [q for i in range(a, c + 1) for j in range(b, d + 1) for q in polys(safe(shapely.intersection, p, box(i * size, j * size, (i + 1) * size, (j + 1) * size)))]
    return out
def parts(g, least=.004):
    """An area as polygons without holes. The cuts are seams: straight, and with the same surface on both sides."""
    out = []; st = [p for p in polys(g)]
    while st:
        p = st.pop()
        if not p.interiors:
            if p.area > least: out.append(p)
            continue
        c = Polygon(p.interiors[0]).centroid; b = p.bounds; f = box(b[0] - 1, b[1] - 1, c.x, b[3] + 1), box(c.x, b[1] - 1, b[2] + 1, b[3] + 1); h = box(b[0] - 1, b[1] - 1, b[2] + 1, c.y), box(b[0] - 1, c.y, b[2] + 1, b[3] + 1)
        cut = lambda q: LineString([(c.x, b[1]), (c.x, b[3])] if q is f else [(b[0], c.y), (b[2], c.y)]).intersection(p).length
        for q in min((f, h), key=cut): st += polys(p.intersection(q))
    return out
def unhook(G, hid, at, near=.06, limit=12):
    """Tiny zigzags left where two outlines were cut on each other: of a knot of points closer than `near`, only the one that bends the line least stays, in every area alike. Done by hand: only within a metre of the points `at`."""
    key = lambda c: (round(c[0], 3), round(c[1], 3)); T = shapely.STRtree(lines_of(hid)); gone = set(); kept = set()
    signed = lambda a, b, c: (math.degrees(math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])) + 180) % 360 - 180; bend = lambda a, b, c: abs(signed(a, b, c))
    for g in G:
        for l in lines_of(g):
            c = np.array(l.coords)[:-1]; n = len(c)
            if n < 8: continue
            d = np.hypot(*(np.roll(c, -1, 0) - c).T); i = 0
            while i < n:
                if d[i] >= near or d[i - 1] < near: i += 1; continue
                j = i
                while d[j % n] < near and j - i < 6: j += 1
                K = [tuple(c[q % n]) for q in range(i, j + 1)]; a, b = c[(i - 1) % n], c[(j + 1) % n]
                Z = [signed(c[(q - 1) % n], c[q % n], c[(q + 1) % n]) for q in range(i, j + 1)]
                if max(map(abs, Z)) > limit and min(math.dist(K[0], q) for q in at) < 1 and not any(key(k) in gone | kept or len(T.query(Point(k), 'dwithin', distance=.02)) for k in K):
                    m = min(K, key=lambda k: bend(a, k, b))
                    if bend(a, m, b) < 15: kept.add(key(m)); gone |= {key(k) for k in K if k != m}
                i = j + 1
    def ring(r):
        c = [p for p in r.coords[:-1] if key(p) not in gone]; return c if len(c) > 2 else list(r.coords)
    print('hooks taken out', len(gone)); return [only(shapely.make_valid(shapely.union_all([Polygon(ring(p.exterior), [ring(h) for h in p.interiors]).buffer(0) for p in polys(g)]))) for g in G]
