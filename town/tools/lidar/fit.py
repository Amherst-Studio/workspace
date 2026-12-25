"""Fit roofs inside record footprints from the extracted returns."""
import json, math, os, sys, time, zlib
os.environ.update(OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import contains_xy
from common import *

# ---------------------------------------------------------------- tiles
_nodes = _e = None
def node_index():
    global _nodes, _e, _keys, _nb
    if _nodes is None:
        _e = ept()
        _nodes = json.load(open(W + '/nodes.json'))
        _keys = [k for k in sorted(_nodes) if int(k.split('-')[0]) >= 7]
        b = np.array([node_box(_e, k) for k in _keys])
        _nb = np.column_stack([b[:, 0], b[:, 1], b[:, 0] + b[:, 3], b[:, 1] + b[:, 3]])
    return _keys, _nb

def nodes_for(boxes):
    keys, nb = node_index()
    hit = np.zeros(len(keys), bool)
    for x0, y0, x1, y1 in boxes:
        hit |= (nb[:, 0] <= x1) & (nb[:, 2] >= x0) & (nb[:, 1] <= y1) & (nb[:, 3] >= y0)
    return [k for k, h in zip(keys, hit) if h]


class Cloud:
    """All extracted points of the nodes over a set of buildings, bucketed on a 16 m grid."""
    def __init__(s, buildings, sub='extract'):
        arrs = [np.load(f'{EXT}/{sub}/{k}.npy') for k in nodes_for([bbox3857(b) for b in buildings])]
        a = np.concatenate(arrs)
        cell = np.floor(a['x'] / 16).astype(np.int64) * 100000 + np.floor(a['s'] / 16).astype(np.int64)
        order = np.argsort(cell, kind='stable')
        s.a, s.cell = a[order], cell[order]

    def around(s, x0, s0, x1, s1):
        out = []
        for i in range(math.floor(x0 / 16), math.floor(x1 / 16) + 1):
            lo = np.searchsorted(s.cell, i * 100000 + math.floor(s0 / 16))
            hi = np.searchsorted(s.cell, i * 100000 + math.floor(s1 / 16), side='right')
            out.append(s.a[lo:hi])
        a = np.concatenate(out)
        return a[(a['x'] >= x0) & (a['x'] <= x1) & (a['s'] >= s0) & (a['s'] <= s1)]


# ---------------------------------------------------------------- geometry
def theta_of(P):
    s = c = 0.0
    for a, b in zip(P, np.roll(P, -1, 0)):
        L = math.dist(a, b)
        t = 4 * math.atan2(b[1] - a[1], b[0] - a[0])
        s += L * L * math.sin(t); c += L * L * math.cos(t)
    return math.atan2(s, c) / 4


def intervals(v):
    out = []
    for p in sorted(v):
        if not out or p - out[-1][-1] > .7:
            out.append([p])
        else:
            out[-1].append(p)
    g = [float(np.mean(q)) for q in out]
    g[0], g[-1] = float(min(v)), float(max(v))
    return np.array(g)


def decompose(poly, most=7):
    """Broad non-overlapping rectangles (x0,y0,x1,y1) over a footprint in its principal frame."""
    x, y = map(intervals, poly.exterior.coords.xy)
    if len(x) > 40 or len(y) > 40:
        x0, y0, x1, y1 = poly.bounds
        x, y = np.linspace(x0, x1, 30), np.linspace(y0, y1, 30)
    cx, cy = np.meshgrid((x[1:] + x[:-1]) / 2, (y[1:] + y[:-1]) / 2)
    occ = contains_xy(poly, cx, cy)
    out = []
    for _ in range(most):
        # largest rectangle of occupied cells, slivers penalised
        S = np.zeros((occ.shape[0] + 1, occ.shape[1] + 1), int)
        S[1:, 1:] = occ.cumsum(0).cumsum(1)
        ny, nx = occ.shape
        l, r = np.triu_indices(nx + 1, 1)
        t, b = np.triu_indices(ny + 1, 1)
        L, R = l[None, :], r[None, :]; T, Bt = t[:, None], b[:, None]
        cnt = S[Bt, R] - S[T, R] - S[Bt, L] + S[T, L]
        full = cnt == (Bt - T) * (R - L)
        if not full.any():
            break
        w, d = x[R] - x[L], y[Bt] - y[T]
        score = np.where(full, w * d * np.minimum(1, np.minimum(w, d) / 4), -1)
        j, i = np.unravel_index(score.argmax(), score.shape)
        if score[j, i] < 2:
            break
        occ[t[j]:b[j], l[i]:r[i]] = False
        out.append((float(x[l[i]]), float(y[t[j]]), float(x[r[i]]), float(y[b[j]])))
    return out


# ---------------------------------------------------------------- models
def solve(B, h):
    """IRLS robust least squares for many candidate bases at once. B (c,n,k) -> coef (c,k), cost (c,)"""
    c, n, k = B.shape
    w = np.ones((c, n))
    ridge = np.eye(k) * 1e-6
    for it in range(6):
        Bw = (B * w[:, :, None]).transpose(0, 2, 1)
        coef = np.linalg.solve(Bw @ B + ridge, (Bw @ h)[..., None])
        res = h[None, :] - (B @ coef)[..., 0]
        coef = coef[..., 0]
        a = np.abs(res)
        cut = [1.5, .9, .6, .45, .35, .35][it]
        # points above the roof are canopy or chimneys: count them less than points below
        w = np.where(a < cut, 1 / np.maximum(a, .12), 0.0) * np.where(res > .25, .5, 1.0) + 1e-4
    return coef, np.minimum(a, .6).mean(1)


def fit_rect(rect, x, y, h, large=False):
    """Best roof model for the returns over one rectangle (principal frame)."""
    x0, y0, x1, y1 = rect
    best = None

    def keep(score, m):
        nonlocal best
        if best is None or score < best[0]:
            best = (score, m)

    if len(h) > 500:
        pick = np.linspace(0, len(h) - 1, 500).astype(int)
        x, y, h = x[pick], y[pick], h[pick]
    n = len(h)
    if n < 10:
        return None
    one = np.ones((1, n))
    coef, cost = solve(one[..., None], h)
    keep(cost[0], dict(kind='flat', axis=0 if x1 - x0 >= y1 - y0 else 1, eave=coef[0, 0], ridge=coef[0, 0], pitch=0.0))
    for axis in (0, 1):
        t, s = (y, x) if axis == 0 else (x, y)
        t0, t1 = (y0, y1) if axis == 0 else (x0, x1)
        s0, s1 = (x0, x1) if axis == 0 else (y0, y1)
        Wd, L = t1 - t0, s1 - s0
        if Wd > (30 if large else 17):
            continue
        c = (t0 + t1) / 2
        half = Wd / 2
        # shed
        B = np.stack([one[0], t - c], 1)[None]
        coef, cost = solve(B, h)
        a, p = coef[0]
        if .09 <= abs(p) <= .9:
            keep(cost[0] * 1.06 + .004, dict(kind='shed', axis=axis, eave=a - abs(p) * half, ridge=a + abs(p) * half,
                                             pitch=abs(p), up=1 if p > 0 else -1))
        # gable
        mids = c + np.linspace(-.12, .12, 9) * Wd
        d = np.abs(t[None, :] - mids[:, None])
        B = np.stack([np.broadcast_to(one, d.shape), -d], 2)
        coef, cost = solve(B, h)
        cost = cost + .05 * np.abs(mids - c) / Wd
        ok = (coef[:, 1] > .1) & (coef[:, 1] < 1.9)
        if ok.any():
            i = np.where(ok, cost, 9).argmin()
            peak, p = coef[i]
            reach = max(mids[i] - t0, t1 - mids[i])
            keep(cost[i], dict(kind='gable', axis=axis, eave=peak - p * reach, ridge=peak, pitch=p, mid=mids[i]))
        # two different slopes (saltbox)
        mids = c + np.array([-.3, -.24, -.18, -.12, .12, .18, .24, .3]) * Wd
        a_ = np.maximum(0, mids[:, None] - t[None, :]); b_ = np.maximum(0, t[None, :] - mids[:, None])
        B = np.stack([np.broadcast_to(one, a_.shape), -a_, -b_], 2)
        coef, cost = solve(B, h)
        low = np.minimum(coef[:, 0] - coef[:, 1] * (mids - t0), coef[:, 0] - coef[:, 2] * (t1 - mids))
        high = np.maximum(coef[:, 0] - coef[:, 1] * (mids - t0), coef[:, 0] - coef[:, 2] * (t1 - mids))
        ok = (coef[:, 1] > .2) & (coef[:, 1] < 1.9) & (coef[:, 2] > .2) & (coef[:, 2] < 1.9) & (high - low > .7)
        if ok.any() and Wd >= 5:
            i = np.where(ok, cost, 9).argmin()
            peak = coef[i, 0]
            front_hi = mids[i] < c
            slope = coef[i, 1] if front_hi else coef[i, 2]     # the short steep side
            keep(cost[i] * 1.2 + .006, dict(kind='saltbox', axis=axis, eave=float(low[i]), ridge=peak, pitch=slope,
                                           mid=mids[i], frac=float(min(mids[i] - t0, t1 - mids[i]) / Wd),
                                           back=1 if front_hi else -1))
        # gambrel
        if Wd >= 5:
            cands = []
            for off in (-.04, 0, .04):
                m = c + off * Wd
                d = np.abs(t - m)
                for bf in (.18, .28, .4, .52):
                    brk = half * (1 - bf)
                    cands.append((m, bf, brk, np.stack([one[0], -np.minimum(d, brk), -np.maximum(0, d - brk)], 1)))
            coef, cost = solve(np.stack([q[3] for q in cands]), h)
            ok = (coef[:, 1] > .1) & (coef[:, 1] < .85) & (coef[:, 2] > .95) & (coef[:, 2] < 2.8)
            if ok.any():
                i = np.where(ok, cost, 9).argmin()
                m, bf, brk, _ = cands[i]
                peak, up, lo = coef[i]
                keep(cost[i] * 1.25 + .006, dict(kind='gambrel', axis=axis, eave=peak - up * brk - lo * (half - brk), ridge=peak,
                                                 pitch=up, mid=m, lower=lo, upper=up, brk=half - brk))
        # hip (ridge along the longer side)
        if L >= Wd * .98:
            d = np.minimum(half - np.abs(t - c), L / 2 - np.abs(s - (s0 + s1) / 2))
            B = np.stack([one[0], d], 1)[None]
            coef, cost = solve(B, h)
            eave, p = coef[0]
            if .1 < p < 1.6:
                keep(cost[0] * 1.04, dict(kind='hip', axis=axis, eave=eave, ridge=eave + p * half, pitch=p))
    score, m = best
    if m['kind'] in ('gable', 'hip', 'shed') and m['pitch'] < .11:
        m.update(kind='flat', eave=(m['eave'] + m['ridge']) / 2, ridge=(m['eave'] + m['ridge']) / 2, pitch=0.0)
    m = {k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in m.items()}
    m['cost'] = float(score)
    return m


def height_at(m, rect, x, y):
    x0, y0, x1, y1 = rect
    t = y if m['axis'] == 0 else x
    s = x if m['axis'] == 0 else y
    t0, t1 = (y0, y1) if m['axis'] == 0 else (x0, x1)
    s0, s1 = (x0, x1) if m['axis'] == 0 else (y0, y1)
    c, half = (t0 + t1) / 2, (t1 - t0) / 2
    k = m['kind']
    if k == 'flat':
        return np.full(len(x), m['ridge'])
    if k == 'shed':
        return (m['eave'] + m['ridge']) / 2 + m['up'] * m['pitch'] * (t - c)
    if k == 'gable':
        return m['ridge'] - m['pitch'] * np.abs(t - m['mid'])
    if k == 'saltbox':
        return _salt(m, t, t0, t1)
    if k == 'gambrel':
        d = np.abs(t - m['mid'])
        brk = half - m['brk']
        return m['ridge'] - m['upper'] * np.minimum(d, brk) - m['lower'] * np.maximum(0, d - brk)
    d = np.minimum(half - np.abs(t - c), (s1 - s0) / 2 - np.abs(s - (s0 + s1) / 2))
    return m['eave'] + m['pitch'] * d


def _salt(m, t, t0, t1):
    mid = m['mid']
    d_lo, d_hi = mid - t0, t1 - mid
    lo_is_short = d_lo <= d_hi
    ps = m['pitch']
    if lo_is_short:
        plong = (m['ridge'] - m['eave']) / d_hi
        return m['ridge'] - ps * np.maximum(0, mid - t) - plong * np.maximum(0, t - mid)
    plong = (m['ridge'] - m['eave']) / d_lo
    return m['ridge'] - plong * np.maximum(0, mid - t) - ps * np.maximum(0, t - mid)


def best_shift(poly, x, y):
    """Footprints and the scan disagree by up to about a metre: slide the outline onto the high returns."""
    if len(x) < 30:
        return 0.0, 0.0
    if len(x) > 1500:
        pick = np.linspace(0, len(x) - 1, 1500).astype(int)
        x, y = x[pick], y[pick]
    grow = poly.buffer(1.4, join_style=2)
    best = (-1e9, 0.0, 0.0)
    steps = (-1.2, -.8, -.4, 0, .4, .8, 1.2)
    for dx in steps:
        for dy in steps:
            inside = contains_xy(poly, x - dx, y - dy)
            ring = contains_xy(grow, x - dx, y - dy) & ~inside
            score = inside.sum() - .8 * ring.sum() - 2 * (abs(dx) + abs(dy))
            if score > best[0]:
                best = (score, dx, dy)
    return best[1], best[2]


def extras(parts_m, x, y, h, rects):
    """Chimney and dormers: compact groups standing above the fitted roof."""
    chimney, dormers = None, []
    m, rect = parts_m[0], rects[0]
    if m['kind'] in ('flat', 'shed') or m['pitch'] < .35:
        return None, []
    x0, y0, x1, y1 = rect
    inn = (x > x0 + .5) & (x < x1 - .5) & (y > y0 + .5) & (y < y1 - .5)
    z = height_at(m, rect, x, y)
    r = h - z
    up = inn & (r > .45) & (r < 2.6)
    pts = np.column_stack([x[up], y[up], h[up], r[up]])
    used = np.zeros(len(pts), bool)
    groups = []
    for i in range(len(pts)):
        if used[i]:
            continue
        g = [i]; used[i] = True
        k = 0
        while k < len(g):
            d = np.hypot(*(pts[:, :2] - pts[g[k], :2]).T)
            for q in np.nonzero((d < .75) & ~used)[0]:
                used[q] = True; g.append(int(q))
            k += 1
        groups.append(pts[g])
    for g in sorted(groups, key=len, reverse=True):
        du, dv = np.ptp(g[:, 0]), np.ptp(g[:, 1])
        along, across = (du, dv) if m['axis'] == 0 else (dv, du)
        cx, cy = g[:, 0].mean(), g[:, 1].mean()
        across_pos = cy if m['axis'] == 0 else cx
        off = abs(across_pos - m.get('mid', across_pos))
        if 2 <= len(g) <= 14 and max(du, dv) < 1.3 and g[:, 2].max() > m['ridge'] + .25 and g[:, 2].max() < m['ridge'] + 2.0 \
                and off < 1.6 and chimney is None:
            chimney = [round(float(cx), 2), round(float(cy), 2), round(float(g[:, 2].max()), 2)]
        elif len(g) >= 12 and 1.2 <= along <= 4.0 and across >= .7 and off > .8 and g[:, 2].max() < m['ridge'] + .2 \
                and m['pitch'] >= .6 and np.std(g[:, 2]) < .5 and len(dormers) < 4:
            dormers.append([round(float(cx), 2), round(float(cy), 2)])
    return chimney, dormers


# ---------------------------------------------------------------- one building
def fit_building(b, cloud):
    """-> (record or None, reason)"""
    ox, oy = b['origin']
    ring = np.array(b['ring'], float)
    poly0 = Polygon(ring).buffer(0)
    if poly0.geom_type != 'Polygon':
        poly0 = max(poly0.geoms, key=lambda g: g.area)
    bx0, by0, bx1, by1 = poly0.bounds
    a = cloud.around(ox + bx0 - 7, oy - by1 - 7, ox + bx1 + 7, oy - by0 + 7)
    if len(a) < 30:
        return None, 'no returns'
    u, v, z = (a['x'] - ox).astype(float), (oy - a['s']).astype(float), a['z'].astype(float)
    cls, last = a['c'], a['last'] == 1
    holes = [Polygon(h) for h in b.get('holes') or [] if len(h) > 2]
    footp = poly0.difference(unary_union(holes)) if holes else poly0
    near = contains_xy(poly0.buffer(6, join_style=2), u, v) & ~contains_xy(poly0.buffer(1.0, join_style=2), u, v)
    g = near & (cls == 2)
    if g.sum() < 8:
        return None, 'no ground'
    ground = float(np.median(z[g]))
    h = z - ground
    large = b['kind'] == 'large'
    hmax = 45 if large else 17
    roofish = last & (cls == 1) & (h > 1.8) & (h < hmax)
    if roofish.sum() < 30:
        return None, 'nothing above ground'
    dx, dy = best_shift(poly0, u[roofish], v[roofish])
    u, v = u - dx, v - dy
    P = np.array(poly0.exterior.coords)[:-1]
    th = theta_of(P)
    co, si = math.cos(th), math.sin(th)
    rot = np.array([[co, si], [-si, co]])            # world -> principal
    poly = Polygon(P @ rot.T)
    pts = np.column_stack([u, v]) @ rot.T
    x, y = pts[:, 0], pts[:, 1]
    inner = poly.buffer(-.3, join_style=2)
    if inner.is_empty or inner.area < 8:
        inner = poly
    in_h = np.ones(len(x), bool)
    for hole in holes:
        in_h &= ~contains_xy(hole, u, v)
    inside = contains_xy(inner, x, y) & in_h
    roof = inside & roofish
    n_in = int(roof.sum())
    if n_in < 30:
        return None, 'few roof returns'
    cover = n_in / max(1, int((inside & last).sum()))
    if cover < .4:
        return None, 'footprint mostly without roof returns'
    rng = np.random.default_rng(zlib.crc32(b['id'].encode()))
    train = rng.random(len(x)) >= .2

    rects = decompose(poly, 8 if large else 6)
    if not rects:
        return None, 'odd outline'

    def sel(rect, margin=.2):
        q = roof & train & (x > rect[0] + margin) & (x < rect[2] - margin) & (y > rect[1] + margin) & (y < rect[3] - margin)
        return x[q], y[q], h[q]

    fitted, frects = [], []
    queue = [(r, 0) for r in rects]
    while queue:
        r, depth = queue.pop(0)
        area = (r[2] - r[0]) * (r[3] - r[1])
        if area < (10 if not fitted else 9):
            continue
        xs, ys, hs = sel(r)
        m = fit_rect(r, xs, ys, hs, large)
        # one roof does not explain this rectangle: look for two sections
        if depth < (3 if large else 1) and area > 45 and (m is None or m['cost'] > .13):
            trial = None
            for d in (0, 1):
                span = r[d + 2] - r[d]
                if span < 6.5:
                    continue
                for f in (.25, .33, .4, .5, .6, .67, .75):
                    cut = r[d] + span * f
                    if min(cut - r[d], r[d + 2] - cut) < 2.8:
                        continue
                    A, B = list(r), list(r)
                    A[d + 2] = B[d] = cut
                    two, cost, wsum = [], 0, 0
                    for part in (A, B):
                        q = sel(part)
                        mm = fit_rect(part, *q, large)
                        if mm is None:
                            break
                        two.append(tuple(part)); cost += mm['cost'] * len(q[2]); wsum += len(q[2])
                    if len(two) == 2 and (trial is None or cost / wsum < trial[0]):
                        trial = (cost / wsum, two)
            if trial and (m is None or trial[0] < m['cost'] * .7):
                two = sorted(trial[1], key=lambda p: -(p[2] - p[0]) * (p[3] - p[1]))
                queue = [(p, depth + 1) for p in two] + queue if not fitted else queue + [(p, depth + 1) for p in two]
                continue
        if m is None:
            continue
        fitted.append(m); frects.append(r)
    if not fitted:
        return None, 'no fit'
    # ---- join rectangles that one roof explains (two halves of a gable, a wing that carries on) ----
    merged = True
    while merged and len(fitted) > 1:
        merged = False
        for i in range(len(fitted)):
            for j in range(i + 1, len(fitted)):
                A, C = frects[i], frects[j]
                if min(A[2], C[2]) - max(A[0], C[0]) < -.3 or min(A[3], C[3]) - max(A[1], C[1]) < -.3:
                    continue
                U = (min(A[0], C[0]), min(A[1], C[1]), max(A[2], C[2]), max(A[3], C[3]))
                have = poly.intersection(box(*A)).area + poly.intersection(box(*C)).area
                whole = poly.intersection(box(*U)).area
                if have < .85 * whole or whole < .8 * (U[2] - U[0]) * (U[3] - U[1]):
                    continue
                qi, qj, qu = sel(A), sel(C), sel(U)
                m = fit_rect(U, *qu, large)
                ni, nj = len(qi[2]), len(qj[2])
                if m is None or not ni + nj:
                    continue
                apart = (fitted[i]['cost'] * ni + fitted[j]['cost'] * nj) / (ni + nj)
                if m['cost'] <= max(.085, apart * 1.2):
                    fitted[i], frects[i] = m, U
                    del fitted[j], frects[j]
                    merged = True
                    break
            if merged:
                break
    order = sorted(range(len(fitted)), key=lambda i: -(frects[i][2] - frects[i][0]) * (frects[i][3] - frects[i][1]))
    fitted, frects = [fitted[i] for i in order], [frects[i] for i in order]

    # ---- held out points ----
    part_out, all_res = [], []
    for m, r in zip(fitted, frects):
        q = roof & ~train & (x > r[0] + .1) & (x < r[2] - .1) & (y > r[1] + .1) & (y < r[3] - .1)
        res = np.abs(height_at(m, r, x[q], y[q]) - h[q])
        xs, ys, hs = sel(r)
        tr = np.abs(height_at(m, r, xs, ys) - hs)
        all_res.append(res)
        med = float(np.median(res)) if len(res) >= 5 else (float(np.median(tr)) * 1.2 if len(tr) else 9.0)
        inl = float((tr < .35).mean()) if len(tr) else 0.0
        part_out.append((med, inl, len(hs)))
    res = np.concatenate(all_res)
    if len(res) < 6:
        return None, 'too few held-out points'
    med = float(np.median(res))
    main_med, main_inl, main_n = part_out[0]

    limit = (.3, .55) if large else (.25, .6)
    def good(i):
        m, (md, inl, n) = fitted[i], part_out[i]
        return n >= 12 and md <= limit[0] and inl >= limit[1] and 2.0 <= m['ridge'] <= hmax and m['eave'] >= 1.6

    if not good(0):
        why = 'implausible height' if not (2.0 <= fitted[0]['ridge'] <= hmax and fitted[0]['eave'] >= 1.6) else \
              'poor fit (trees or complex roof)'
        return None, why
    if med > limit[0] + .05:
        return None, 'poor fit (trees or complex roof)'

    chimney, dormers = extras(fitted, x[inside & (h > 2)], y[inside & (h > 2)], h[inside & (h > 2)], frects)

    back = np.array([[co, -si], [si, co]])           # principal -> world
    def world(px, py):
        q = back @ np.array([px, py])
        return [round(float(q[0]), 2), round(float(q[1]), 2)]
    def vec(px, py):
        q = back @ np.array([px, py], float)
        return [round(float(q[0]), 4), round(float(q[1]), 4)]

    out = []
    for i, (m, r) in enumerate(zip(fitted, frects)):
        if not good(i):
            continue
        piece = poly.intersection(box(*r))
        if piece.geom_type != 'Polygon':
            piece = max(piece.geoms, key=lambda g: g.area) if hasattr(piece, 'geoms') else box(*r)
        d = dict(kind=m['kind'], axis=vec(1, 0) if m['axis'] == 0 else vec(0, 1),
                 eave=round(m['eave'], 2), ridge=round(m['ridge'], 2),
                 pitch=round(math.degrees(math.atan(m['pitch'])), 1),
                 ring=[world(px, py) for px, py in list(piece.exterior.coords)[:-1]],
                 area=round(piece.area, 1), err=round(part_out[i][0], 3), points=part_out[i][2])
        cross = (0, 1) if m['axis'] == 0 else (1, 0)
        if m['kind'] == 'shed':
            d['high'] = vec(cross[0] * m['up'], cross[1] * m['up'])
        if m['kind'] == 'saltbox':
            d['frac'] = round(m['frac'], 3)
            d['back'] = vec(cross[0] * m['back'], cross[1] * m['back'])
        if m['kind'] == 'gambrel':
            d['lower'] = round(math.degrees(math.atan(m['lower'])), 1)
            d['upper'] = round(math.degrees(math.atan(m['upper'])), 1)
            d['break'] = round(m['brk'], 2)
        out.append(d)
    cov_area = sum(p['area'] for p in out) / max(1, poly.area)
    conf = max(0.0, min(1.0, (1 - main_med / .5) * .4 + main_inl * .4 + min(1, cov_area) * .2))
    p0 = out[0]
    rec = dict(ground=round(ground, 2), eave=p0['eave'], ridge=p0['ridge'], pitch=p0['pitch'], axis=p0['axis'], kind=p0['kind'],
               parts=out, dormers=[world(*d) for d in dormers],
               chimney=None if chimney is None else world(chimney[0], chimney[1]) + [chimney[2]],
               points=n_in, median_error=round(med, 3), confidence=round(conf, 2), shift=[round(dx, 1), round(dy, 1)])
    return rec, None
