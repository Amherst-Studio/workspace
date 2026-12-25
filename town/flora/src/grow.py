"""Grow the trees and write out/<species>_<n>/lod0..2.glb + manifest.
usage: geo/run.sh py flora/src/grow.py OUTDIR [species ...]"""
import sys, json, math, os, struct
import numpy as np
from scipy.spatial import cKDTree

OUT = sys.argv[1]
ATLAS = json.load(open(f'{OUT}/textures/atlas.json'))
UP = np.array([0, 1.0, 0])

# linear albedo targets for autumn leaves
GREEN = (.085, .175, .030); OLIVE = (.20, .23, .030); LIME = (.30, .33, .040)
YELLOW = (.62, .40, .025); GOLD = (.55, .27, .015); ORANGE = (.56, .13, .010)
RED = (.36, .030, .012); CRIMSON = (.20, .016, .018); SCARLET = (.50, .045, .010)
BROWN = (.17, .070, .022); RUSSET = (.25, .065, .018); TAN = (.36, .20, .060)


def nz(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def rot(v, axis, ang):
    axis = nz(axis)
    return v * math.cos(ang) + np.cross(axis, v) * math.sin(ang) + axis * np.dot(axis, v) * (1 - math.cos(ang))


# ---------------------------------------------------------------- skeleton
class Skel:
    def __init__(s):
        s.p = []; s.par = []; s.order = []

    def add(s, p, par, order):
        s.p.append(np.array(p, float)); s.par.append(par); s.order.append(order)
        return len(s.p) - 1

    def path(s, start, pts, order):
        ids = []
        for q in pts:
            start = s.add(q, start, order); ids.append(start)
        return ids


def limb_points(rng, p0, direction, length, lift, crook, step=.45, droop=0.0):
    """a limb that turns towards (lift>0) or away from the sky as it extends."""
    pts = []; p = np.array(p0, float); d = nz(np.array(direction, float))
    n = max(2, int(length / step))
    for i in range(n):
        t = (i + 1) / n
        d = nz(d + UP * (lift - droop * t * t) / n * 2 + rng.normal(0, crook, 3))
        p = p + d * (length / n)
        pts.append(p.copy())
    return pts


def colonize(sk, rng, attr, tropism, D=.42, kill=.55, influence=6.0, iters=110, jitter=.08):
    P = np.array(sk.p)
    alive = np.ones(len(attr), bool)
    kids = [0] * len(sk.p)
    for i in range(1, len(sk.p)):
        if sk.par[i] >= 0: kids[sk.par[i]] += 1
    usable = np.array([o >= 0 for o in sk.order])   # order -1: bare bole, never sprouts
    made = set()
    for it in range(iters):
        if not alive.any(): break
        ids = np.nonzero(usable[:len(sk.p)])[0]
        tree = cKDTree(P[ids])
        A = attr[alive]
        dist, k = tree.query(A, distance_upper_bound=influence)
        ok = np.isfinite(dist)
        if not ok.any(): break
        near = ids[k[ok]]
        dirs = nz(A[ok] - P[near])
        acc = {}
        for n, d in zip(near, dirs):
            acc[n] = acc.get(n, 0) + d
        new = []
        for n, d in acc.items():
            if kids[n] >= 4: continue
            d = nz(nz(d) + tropism + rng.normal(0, jitter, 3))
            q = P[n] + d * D
            key = (int(n), tuple(np.round(q / (D * .35)).astype(int)))
            if key in made: continue
            made.add(key); new.append((q, n))
        if not new: break
        for q, n in new:
            sk.add(q, int(n), sk.order[n] + (kids[n] > 0))
            kids[n] += 1; kids.append(0)
        P = np.array(sk.p); usable = np.append(usable, np.ones(len(new), bool))
        t2 = cKDTree(np.array([q for q, _ in new]))
        d2, _ = t2.query(attr)
        alive &= d2 > kill


def envelope(spec, rng):
    """returns R(height fraction in crown, azimuth) with lobes so that the outline is irregular."""
    ph = rng.uniform(0, 6.28, 6)
    prof = np.array(spec['profile'], float)

    def R(f, a):
        r = np.interp(f, np.linspace(0, 1, len(prof)), prof)
        lobe = (1 + .15 * np.sin(2 * a + ph[0] + 3 * f) + .12 * np.sin(3 * a + ph[1] - 5 * f) + .08 * np.sin(5 * a + ph[2] + 9 * f))
        return r * lobe
    return R


def broadleaf(spec, rng):
    sk = Skel()
    H = spec['height'] * rng.uniform(.95, 1.05)
    cb = spec['crown_base'] * H
    R = envelope(spec, rng)
    crownR = spec['radius']
    stems = []
    nst = spec.get('stems', 1)
    az0 = rng.uniform(0, 6.28)
    root = sk.add((0, -.25, 0), -1, -1)
    trunks = []
    for s in range(nst):
        a = az0 + s * 6.283 / nst + rng.uniform(-.3, .3)
        out = np.array([math.cos(a), 0, math.sin(a)])
        lean = spec.get('lean', .02) * rng.uniform(.6, 1.4)
        lx = rng.normal(0, .12); lz = rng.normal(0, .12); ph = rng.uniform(0, 6.28)
        top = H * spec['leader'] * (rng.uniform(.82, 1.0) if nst > 1 and s else 1)
        pts = []
        base = out * (.17 if nst > 1 else 0)
        ys = [-.1, .08, .25, .55, 1.0]
        while ys[-1] < top:
            ys.append(ys[-1] + .5)
        for y in ys:
            t = max(y, 0) / H
            off = out * lean * H * (t ** (.8 if nst > 1 else 1.6))
            wob = np.array([math.sin(t * 7 + ph) - math.sin(ph), 0, math.cos(t * 9 + ph) - math.cos(ph)]) * spec.get('wobble', .12)
            pts.append(base * min(1, max(y, 0) * 2) + off + wob * min(1, t * 2) + np.array([lx * t, y, lz * t]))
        ids = []
        prev = root
        for q in pts:
            prev = sk.add(q, prev, 0 if q[1] >= cb * .85 else -1); ids.append(prev)
        trunks.append((ids, out))
    axis_of = lambda y, ids: sk.p[min(ids, key=lambda i: abs(sk.p[i][1] - y))]
    # scaffold limbs
    K = spec['limbs']
    az = rng.uniform(0, 6.28)
    for i in range(K):
        ids, out = trunks[i % len(trunks)]
        f = (i + rng.uniform(0, .7)) / K
        y = cb + (H * spec['limb_top'] - cb) * f ** spec.get('fork_bias', 1.0)
        start = min(ids, key=lambda j: abs(sk.p[j][1] - y))
        az += 2.39996 + rng.uniform(-.35, .35)
        d = np.array([math.cos(az), 0, math.sin(az)])
        if len(trunks) > 1 and np.dot(d, out) < -.2:
            d = nz(d + out * 1.3)
        pitch = math.radians(spec['pitch'][0] + (spec['pitch'][1] - spec['pitch'][0]) * f + rng.uniform(-9, 9))
        d = d * math.sin(pitch) + UP * math.cos(pitch)
        fr = np.clip((sk.p[start][1] - cb) / (H - cb) + .25, 0, 1)
        L = crownR * R(fr, az) * spec['limb_len'] * rng.uniform(.8, 1.15) / max(.55, math.sin(pitch))
        L = min(L, (H - sk.p[start][1]) / max(.3, math.cos(pitch)) * .85)
        sk.path(start, limb_points(rng, sk.p[start], d, L, spec['lift'], spec['crook'], droop=spec.get('droop', 0)), 1)
    # foliage clumps: mostly in a thick shell, spaced so that sky shows between them
    centres = []
    want = spec['clumps']; spacing = spec['spacing']
    tries = 0
    while len(centres) < want and tries < want * 60:
        tries += 1
        f = rng.random()
        a = rng.uniform(0, 6.283)
        u = rng.random()
        rr = (.62 + .38 * rng.random()) if u < .72 else rng.uniform(.12, .65)
        axis = np.mean([axis_of(cb + f * (H - cb), ids) for ids, _ in trunks], 0)
        r = crownR * R(f, a) * rr
        c = np.array([axis[0] * .6 + math.cos(a) * r, cb + f * (H - cb) * .96 + rng.uniform(-.3, .3), axis[2] * .6 + math.sin(a) * r])
        if centres and np.min(np.linalg.norm(np.array(centres) - c, axis=1)) < spacing * (1 - .3 * (tries > want * 30)):
            continue
        centres.append(c)
    centres = np.array(centres)
    cr = spec['clump_r']
    size = rng.uniform(.65, 1.3, len(centres))
    attr = []
    for c, sz in zip(centres, size):
        m = int(spec.get('attr', 13) * sz ** 2) + 3
        v = nz(rng.normal(0, 1, (m, 3))) * (rng.random((m, 1)) ** .45) * cr * sz
        v[:, 1] *= spec.get('flat', .65)
        attr.append(c + v)
    attr = np.concatenate(attr)
    trop = np.array([0, spec['tropism'], 0])
    colonize(sk, rng, attr, trop, D=spec.get('D', .45), kill=spec.get('D', .45) * 1.25, jitter=spec.get('jitter', .09))
    return sk, H, centres


def conifer(spec, rng):
    sk = Skel()
    H = spec['height'] * rng.uniform(.95, 1.05)
    cb = spec['crown_base'] * H
    R = envelope(spec, rng)
    lx, lz = rng.normal(0, .15, 2); ph = rng.uniform(0, 6.28)

    def axis(y):
        t = max(y, 0) / H
        return np.array([lx * t + .06 * (math.sin(t * 8 + ph) - math.sin(ph)), y, lz * t + .06 * (math.cos(t * 7 + ph) - math.cos(ph))])

    ys = [-.25, -.05, .12, .35, .7, 1.1]
    y = 1.6
    while y < H - .2:
        ys.append(y); y += spec.get('trunk_step', .9)
    ys.append(H)
    whorls = []
    y = cb
    while y < H - .7:
        whorls.append(y)
        y += spec['whorl'] * rng.uniform(.75, 1.3) * (1 - .35 * (y - cb) / (H - cb))
    ys = sorted(set([round(v, 3) for v in ys] + [round(v, 3) for v in whorls]))
    ids = []
    prev = -1
    for v in ys:
        prev = sk.add(axis(v), prev, 0); ids.append(prev)
    tips = []        # (node, direction, clump centre, weight)
    centres = []
    az = rng.uniform(0, 6.28)
    for w, y in enumerate(whorls):
        f = (y - cb) / (H - cb)
        start = ids[int(np.argmin([abs(sk.p[i][1] - y) for i in ids]))]
        nb = rng.integers(spec['per'][0], spec['per'][1] + 1)
        for b in range(nb):
            az += 6.283 / nb + rng.uniform(-.45, .45)
            L = spec['radius'] * R(f, az) * rng.uniform(.62, 1.18)
            if rng.random() < spec.get('gap', .08): L *= .45
            L = max(L, .35)
            pitch = math.radians(np.interp(f, [0, .5, 1], spec['pitch']) + rng.uniform(-9, 9))
            d = np.array([math.cos(az) * math.sin(pitch), math.cos(pitch), math.sin(az) * math.sin(pitch)])
            droop = spec.get('droop', 0) * (1 - f)
            pts = limb_points(rng, sk.p[start], d, L, spec['lift'], .035, step=max(.35, L / 7), droop=droop)
            limb = sk.path(start, pts, 1)
            centre = np.mean(pts[len(pts) // 2:], axis=0)
            c = len(centres); centres.append(centre)
            n = len(limb)
            tips.append((limb[-1], nz(pts[-1] - pts[-2]), c, 1.0))
            side = 1
            for j in range(n):
                t = (j + 1) / n
                if t < spec['bare'] or j == n - 1: continue
                base = sk.p[limb[j]]
                fwd = nz(sk.p[limb[j]] - (sk.p[limb[j - 1]] if j else sk.p[start]))
                lat = nz(np.cross(fwd, UP))
                for side in (-1, 1):
                    if rng.random() > spec.get('side_p', .8): continue
                    sl = L * .36 * (1.1 - t) + rng.uniform(.15, .5)
                    dd = nz(fwd * .55 + lat * side * .85 + UP * rng.normal(.05, .18))
                    sp = limb_points(rng, base, dd, sl, spec['lift'] * .6, .05, step=max(.3, sl / 2), droop=droop)
                    tw = sk.path(limb[j], sp, 2)
                    tips.append((tw[-1], nz(sp[-1] - (sp[-2] if len(sp) > 1 else base)), c, .8))
                    if len(tw) > 1:
                        tips.append((tw[0], nz(dd + lat * side * .5), c, .5))
                tips.append((limb[j], nz(fwd + lat * rng.uniform(-.7, .7) + UP * rng.uniform(-.1, .5)), c, .7))
    # the leading shoot
    top = len(centres); centres.append(sk.p[ids[-1]] - UP * .4)
    for k in range(spec.get('leader_cards', 9)):
        i = ids[-1 - (k % 3)]
        a = k * 2.4
        tips.append((i, nz(np.array([math.cos(a) * .5, 1.0 if k < 3 else .45, math.sin(a) * .5])), top, .6))
    return sk, H, np.array(centres), tips


# ---------------------------------------------------------------- radii, chains
def analyse(sk, spec, H):
    P = np.array(sk.p); par = np.array(sk.par); n = len(P)
    kids = [[] for _ in range(n)]
    for i in range(1, n):
        kids[par[i]].append(i)
    load = np.zeros(n)
    for i in range(n - 1, -1, -1):
        if not kids[i]: load[i] = 1
        if par[i] >= 0: load[par[i]] += load[i]
    rt = spec.get('tip_r', .007)
    cum = np.zeros(n)
    for i in range(1, n):
        cum[i] = cum[par[i]] + np.linalg.norm(P[i] - P[par[i]])
    base_r = spec['dbh'] / 2
    bh = int(np.argmin(np.where((np.arange(n) > 0), np.abs(P[:, 1] - 1.3) + (np.array(sk.order) > 0) * 100, 1e9)))
    if spec.get('conifer'):
        # taper with height for the bole, pipe model on the limbs
        r = np.zeros(n)
        for i in range(n):
            if sk.order[i] == 0:
                r[i] = max(.012, base_r * (max(H - P[i, 1], 0) / (H - 1.3)) ** .8)
        for i in range(n):
            if sk.order[i] > 0:
                r[i] = min(r[par[i]] * .6, rt + .0075 * load[i] ** .62) if sk.order[par[i]] == 0 else min(r[par[i]], rt + .0075 * load[i] ** .62)
    else:
        r = rt + (base_r - rt) * (load / load[bh]) ** (1 / spec.get('pipe', 2.15))
        # a bole keeps tapering below the first fork
        for i in range(1, n):
            if P[i, 1] < 1.3 and sk.order[i] <= 0:
                r[i] = max(r[i], base_r * (1 + .12 * (1.3 - max(P[i, 1], 0)) / 1.3))
        for i in range(1, n):
            if par[i] > 0 and r[i] > r[par[i]]: r[i] = r[par[i]]
    # smooth the zigzag left by colonisation, more for thin wood
    Q = P.copy()
    fixed = np.array(sk.order) < 0
    for _ in range(spec.get('smooth', 2)):
        N = Q.copy()
        for i in range(1, n):
            if fixed[i] or not kids[i]: continue
            j = max(kids[i], key=lambda k: load[k])
            N[i] = Q[i] * .5 + (Q[par[i]] + Q[j]) * .25
        Q = N
    sk.p = list(Q)
    chains = []       # [nodes], first node is the shared junction
    stack = [(0, None, -1)]
    while stack:
        start, junction, parent = stack.pop()
        chain = ([junction] if junction is not None else []) + [start]
        ci = len(chains); chains.append(None)
        i = start
        while kids[i]:
            j = max(kids[i], key=lambda k: (load[k], -k))
            for k in kids[i]:
                if k != j: stack.append((k, i, ci))
            chain.append(j); i = j
        chains[ci] = (chain, parent)
    return Q, par, kids, load, r, cum, chains


def simplify(pts, radii, tol):
    keep = [0, len(pts) - 1]

    def rec(a, b):
        if b - a < 2: return
        ab = pts[b] - pts[a]
        t = np.clip((pts[a + 1:b] - pts[a]) @ ab / (ab @ ab + 1e-12), 0, 1)
        d = np.linalg.norm(pts[a + 1:b] - (pts[a] + t[:, None] * ab), axis=1)
        dr = np.abs(radii[a + 1:b] - (radii[a] + (radii[b] - radii[a]) * t)) * 2.0
        err = d / tol + dr / tol
        k = int(np.argmax(err))
        if err[k] > 1:
            m = a + 1 + k
            keep.append(m); rec(a, m); rec(m, b)
    rec(0, len(pts) - 1)
    return sorted(set(keep))


def sides_for(r, lod):
    s = 10 if r > .16 else 8 if r > .09 else 6 if r > .045 else 4 if r > .016 else 3
    if lod == 1: s = 7 if r > .16 else 5 if r > .08 else 4 if r > .035 else 3
    if lod == 2: s = 5 if r > .12 else 3
    return s


def chain_plan(ch, P, r, par, lod, H, bole):
    pts = P[ch]; rad = r[ch].copy()
    if len(ch) > 1 and ch[0] != 0:
        # the junction point belongs to the parent: give the branch its own radius plus a collar
        rad[0] = min(r[ch[0]] * .9, r[ch[1]] * 1.45)
    tol = {0: max(.035, rad[0] * .35), 1: max(.16, rad[0] * .8), 2: max(.55, rad[0] * 2)}[lod]
    keep = simplify(pts, rad, tol)
    if bole and lod < 2:
        low = [i for i in range(len(ch)) if pts[i, 1] < .7]
        keep = sorted(set(keep + low))
    k = keep
    pts, rad = pts[k], rad[k]
    if len(ch) > 1 and ch[0] != 0:
        # collar ring a little way out from the junction
        a, b = pts[0], pts[1]
        L = np.linalg.norm(b - a)
        d = min(L * .4, r[ch[0]] * 1.25)
        if lod == 0 and L > d * 1.6 and rad[0] > .02:
            pts = np.insert(pts, 1, a + (b - a) / L * d, axis=0)
            rad = np.insert(rad, 1, r[ch[1]] * 1.08)
    s = sides_for(float(rad[min(1, len(rad) - 1)]), lod)
    return pts, rad, s


class Mesh:
    KEYS = ('pos', 'nrm', 'tan', 'uv', 'wind', 'flut', 'aux', 'col')

    def __init__(s):
        for k in s.KEYS: setattr(s, k, [])
        s.idx = []; s.n = 0

    def add(s, idx, **kw):
        for k in s.KEYS: getattr(s, k).append(np.asarray(kw[k], np.float32))
        s.idx.append(np.asarray(idx, np.uint32).reshape(-1, 3) + s.n)
        s.n += len(kw['pos'])

    def done(s):
        for k in s.KEYS: setattr(s, k, np.concatenate(getattr(s, k)))
        s.idx = np.concatenate(s.idx)
        return s

    @property
    def tris(s):
        return len(s.idx)


def tube(mesh, pts, rad, sides, H, trunkness, sway, phase, ph, bole):
    n = len(pts)
    d = np.zeros_like(pts)
    d[1:] += nz(pts[1:] - pts[:-1]); d[:-1] += nz(pts[1:] - pts[:-1])
    d = nz(d)
    ref = np.array([0, 0, 1.0]) if abs(d[0][2]) < .9 else np.array([1.0, 0, 0])
    a1 = nz(np.cross(d[0], ref))
    reps = max(1, int(round(2 * math.pi * rad[min(1, n - 1)] / .9)))
    ang = np.linspace(0, 2 * math.pi, sides + 1)
    V = [0.0]
    for i in range(1, n):
        V.append(V[-1] + np.linalg.norm(pts[i] - pts[i - 1]))
    pos = []; nrm = []; tan = []; uv = []
    for i in range(n):
        a1 = nz(a1 - d[i] * np.dot(a1, d[i]))
        a2 = np.cross(d[i], a1)
        nr = np.cos(ang)[:, None] * a1 + np.sin(ang)[:, None] * a2
        w = np.full(sides + 1, rad[i])
        foot = max(0.0, min(1.0, 1 - pts[i][1] / .65)) if bole else 0.0
        if foot > 0:
            lobes = .5 + .5 * np.sin(ang * 4 + ph) * .6 + .5 * np.sin(ang * 7 - ph) * .4
            lobes[-1] = lobes[0]
            w = w * (1 + foot ** 1.8 * (.25 + .75 * lobes))
        pos.append(pts[i] + nr * w[:, None])
        nrm.append(nr)
        t = -np.sin(ang)[:, None] * a1 + np.cos(ang)[:, None] * a2
        tan.append(np.c_[t, np.ones(sides + 1)])
        uv.append(np.c_[ang / (2 * math.pi) * reps, -V[i] * np.ones(sides + 1) / 1.0])
    pos = np.concatenate(pos); m = len(pos)
    idx = []
    for i in range(n - 1):
        for k in range(sides):
            a = i * (sides + 1) + k; b = a + sides + 1
            idx += [(a, a + 1, b + 1), (a, b + 1, b)]
    wind = np.c_[np.clip(pos[:, 1] / H, 0, 1) ** 2, np.repeat(sway, sides + 1)]
    mesh.add(idx, pos=pos, nrm=np.concatenate(nrm), tan=np.concatenate(tan), uv=np.concatenate(uv), wind=wind,
             flut=np.c_[np.full(m, phase), np.zeros(m)], aux=np.c_[np.ones(m), np.zeros(m)], col=np.ones((m, 4)))


# ---------------------------------------------------------------- foliage
def sites_broad(sk, rng, spec, P, par, kids, load, centres, count):
    n = len(P)
    depth = np.full(n, 99)
    for i in range(n - 1, 0, -1):
        if not kids[i]: depth[i] = 0
        if par[i] >= 0: depth[par[i]] = min(depth[par[i]], depth[i] + 1)
    order = np.array(sk.order)
    cand = np.nonzero((order > 0) & ((depth <= 2) | (load <= 3)))[0]
    w = np.where(depth[cand] == 0, 3.0, np.where(depth[cand] == 1, 1.5, .8))
    tree = cKDTree(centres)
    _, clump = tree.query(P[cand])
    reps = w / w.sum() * count
    out = []
    for i, c, m in zip(cand, clump, reps):
        m = int(m) + (rng.random() < m - int(m))
        d = nz(P[i] - P[par[i]])
        for k in range(m):
            out.append((int(i), d, int(c), 1.0))
    rng.shuffle(out)
    return out[:count]


def make_cards(sites, rng, spec, P, centres, H, limb_sway):
    """one record per card: base, spine, normal, size, clump, tile, colour."""
    pal = spec['palette']
    cols = np.array([p[0] for p in pal]); wt = np.array([p[1] for p in pal], float); wt /= wt.sum()
    C = len(centres)
    mid = centres.mean(0)
    # clump colour: neighbours tend to turn together
    seed = rng.choice(len(pal), 7, p=wt)
    seedp = centres[rng.integers(C, size=7)]
    ccol = np.array([seed[np.argmin(np.linalg.norm(seedp - c, axis=1))] if rng.random() < .85 else rng.choice(len(pal), p=wt) for c in centres])
    cards = []
    tiles = spec['tiles']
    for node, d, c, weight in sites:
        base = P[node].copy()
        out = base - centres[c]
        radial = base - mid; radial[1] = 0
        radial = nz(radial)
        if spec.get('conifer'):
            spine = nz(d + rng.normal(0, .18, 3) - UP * spec.get('card_droop', .05))
            nrm = UP + radial * .25 + rng.normal(0, spec.get('card_tilt', .45), 3)
        else:
            spine = nz(d * .7 + nz(out) * .55 + radial * .25 + UP * spec.get('card_up', .1) + rng.normal(0, .55, 3))
            nrm = radial * .8 + UP * .6 + rng.normal(0, .4, 3)
        nrm = nz(nrm - spine * np.dot(nrm, spine))
        size = spec['card'] * rng.uniform(.75, 1.22) * (.7 + .3 * min(weight, 1))
        k = ccol[c] if rng.random() < .8 else rng.choice(len(pal), p=wt)
        colour = cols[k] * rng.uniform(.9, 1.1) * (1 + rng.normal(0, .035, 3))
        base = base - spine * size * .10 + rng.normal(0, size * .08, 3)
        cards.append(dict(base=base, spine=spine, nrm=nrm, size=size, c=c, tile=tiles[rng.integers(len(tiles))],
                          col=np.clip(colour, 0, 1), phase=rng.random(), sway=float(limb_sway[node]), flip=rng.random() < .5,
                          key=rng.random()))
    return cards


def occlusion(cards):
    """leaf area per voxel, then march towards the sky and outwards."""
    pts = []; a = []
    for c in cards:
        for u in (.3, .65):
            pts.append(c['base'] + c['spine'] * c['size'] * u); a.append(c['size'] ** 2 * .16)
    pts = np.array(pts); a = np.array(a)
    cell = .6
    lo = pts.min(0) - 2 * cell
    dim = ((pts.max(0) - lo) / cell).astype(int) + 4
    g = np.zeros(dim)
    np.add.at(g, tuple(((pts - lo) / cell).astype(int).T), a / cell ** 3)
    dirs = [(np.array([0, 1.0, 0]), 2.2)] + [(nz(np.array([math.cos(t), .45, math.sin(t)])), 1.0) for t in np.linspace(0, 6.28, 7)[:-1]]

    def ao(p):
        total = np.zeros(len(p)); W = 0
        for d, w in dirs:
            acc = np.zeros(len(p))
            for s in np.arange(.45, 6.0, cell):
                q = ((p + d * s - lo) / cell).astype(int)
                ok = ((q >= 0) & (q < dim)).all(1)
                v = np.zeros(len(p)); v[ok] = g[tuple(q[ok].T)]
                acc += v * cell
            total += w * np.exp(-acc * .75); W += w
        return np.clip(.18 + 1.1 * total / W, .18, 1)
    return ao


def add_cards(mesh, cards, spec, H, crown, centres, scale, lod, ao, mean_lin, atlas):
    C0, Cr = crown
    for c in cards:
        t = ATLAS[atlas][c['tile']]
        cx, cy = t['cell']
        rows = t['rows']                      # bottom, middle, top: (v up, u left, u right)
        S = c['size'] * scale
        spine, nrm = c['spine'], c['nrm']
        side = nz(np.cross(spine, nrm))
        v0 = rows[0][0]
        use = rows if lod < 2 else [rows[0], rows[2]]
        if lod == 2:
            use = [(rows[0][0], min(rows[0][1], rows[1][1]), max(rows[0][2], rows[1][2])),
                   (rows[2][0], min(rows[2][1], rows[1][1]), max(rows[2][2], rows[1][2]))]
        pos = []; uv = []; flut = []
        for j, (tv, ul, ur) in enumerate(use):
            h = (tv - v0) / max(rows[2][0] - v0, 1e-3)
            bend = (0, .2, .04)[j] if len(use) == 3 else 0
            for u in (ul, ur):
                x = (u - .5) * (-1 if c['flip'] else 1)
                p = c['base'] + spine * ((tv - v0) * S) + side * (x * S) + nrm * (bend * S)
                pos.append(p); uv.append(((cx + u) / 4, (cy + 1 - tv) / 4)); flut.append(h)
        pos = np.array(pos)
        idx = []
        for j in range(len(use) - 1):
            a = 2 * j
            q = [(a, a + 1, a + 3), (a, a + 3, a + 2)]
            if c['flip']: q = [(x, z, y) for x, y, z in q]
            idx += q
        cn = nz((pos - C0) / (Cr ** 2))
        kn = nz(pos - centres[c['c']])
        face = nrm if np.dot(nrm, cn.mean(0)) > 0 else -nrm
        N = nz(cn * .62 + kn * .4 + UP * .4 + face * .08)
        T = side * (-1 if c['flip'] else 1)
        T = nz(T - N * (N @ T)[:, None])
        # sign so that bitangent = cross(N,T)*w runs towards the top of the tile
        w = np.where((np.cross(N, T) @ spine) > 0, 1.0, -1.0)
        occ = ao(pos)
        col = np.clip(c['col'] / mean_lin, 0, 1) if not spec.get('conifer') else np.clip(c['col'], 0, 1)
        m = len(pos)
        mesh.add(idx, pos=pos, nrm=N, tan=np.c_[T, w], uv=np.array(uv), wind=np.c_[np.clip(pos[:, 1] / H, 0, 1) ** 2, np.full(m, c['sway'])],
                 flut=np.c_[np.full(m, c['phase']), np.array(flut)], aux=np.c_[occ, np.ones(m)], col=np.c_[np.tile(col, (m, 1)), np.ones(m)])


# ---------------------------------------------------------------- glb
def write_glb(path, prims):
    """prims: list of (mesh, material dict)."""
    bins = bytearray(); views = []; accs = []; mats = []; images = []; textures = []; gp = []

    def img(uri):
        for i, x in enumerate(images):
            if x['uri'] == uri: return i
        images.append({'uri': uri}); textures.append({'source': len(images) - 1, 'sampler': 0})
        return len(images) - 1

    def acc(a, typ, ctype, target, minmax=False):
        while len(bins) % 4: bins.append(0)
        off = len(bins); b = a.tobytes(); bins.extend(b)
        views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(b), 'target': target})
        d = {'bufferView': len(views) - 1, 'componentType': ctype, 'count': len(a) if a.ndim > 1 else a.size, 'type': typ}
        if minmax:
            d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        accs.append(d)
        return len(accs) - 1

    for mesh, mat in prims:
        f = lambda a: a.astype(np.float32)
        at = {'POSITION': acc(f(mesh.pos), 'VEC3', 5126, 34962, True), 'NORMAL': acc(f(nz(mesh.nrm)), 'VEC3', 5126, 34962),
              'TANGENT': acc(f(mesh.tan), 'VEC4', 5126, 34962), 'TEXCOORD_0': acc(f(mesh.uv), 'VEC2', 5126, 34962),
              'TEXCOORD_1': acc(f(mesh.wind), 'VEC2', 5126, 34962), 'TEXCOORD_2': acc(f(mesh.flut), 'VEC2', 5126, 34962),
              'TEXCOORD_3': acc(f(mesh.aux), 'VEC2', 5126, 34962), 'COLOR_0': acc(f(mesh.col), 'VEC4', 5126, 34962)}
        ind = acc(mesh.idx.reshape(-1).astype(np.uint16 if mesh.n < 65535 else np.uint32), 'SCALAR', 5123 if mesh.n < 65535 else 5125, 34963)
        m = {'name': mat['name'], 'pbrMetallicRoughness': {'baseColorTexture': {'index': img(mat['albedo'])}, 'metallicFactor': 0, 'roughnessFactor': mat['rough']},
             'normalTexture': {'index': img(mat['normal'])}}
        if mat.get('cut'):
            m['alphaMode'] = 'MASK'; m['alphaCutoff'] = .5; m['doubleSided'] = True
        mats.append(m)
        gp.append({'attributes': at, 'indices': ind, 'material': len(mats) - 1})
    g = {'asset': {'version': '2.0', 'generator': 'amherst-flora'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
         'nodes': [{'mesh': 0, 'name': os.path.basename(path)[:-4]}], 'meshes': [{'primitives': gp}], 'materials': mats,
         'images': images, 'textures': textures, 'samplers': [{}], 'accessors': accs, 'bufferViews': views,
         'buffers': [{'byteLength': len(bins)}]}
    js = json.dumps(g, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    bins += b'\0' * (-len(bins) % 4)
    with open(path, 'wb') as fh:
        fh.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bins)))
        fh.write(struct.pack('<II', len(js), 0x4E4F534A)); fh.write(js)
        fh.write(struct.pack('<II', len(bins), 0x004E4942)); fh.write(bytes(bins))


# ---------------------------------------------------------------- one tree
def build(name, spec, seed, index):
    rng = np.random.default_rng(seed)
    conif = spec.get('conifer', False)
    atlas = 'conifer' if conif else 'broadleaf'
    if conif:
        sk, H, centres, tips = conifer(spec, rng)
    else:
        sk, H, centres = broadleaf(spec, rng)
    P, par, kids, load, r, cum, chains = analyse(sk, spec, H)
    n = len(P)
    order = np.array(sk.order)
    sway = np.zeros(n)
    for i in range(1, n):
        if order[i] > 0:
            sway[i] = min(1, sway[par[i]] + np.linalg.norm(P[i] - P[par[i]]) / spec.get('sway_len', 6.0))
    ncards = spec['cards']
    if conif:
        w = np.array([t[3] for t in tips]); w = w / w.sum()
        pick = rng.choice(len(tips), ncards, p=w, replace=len(tips) < ncards)
        sites = [tips[i] for i in pick]
    else:
        sites = sites_broad(sk, rng, spec, P, par, kids, load, centres, ncards)
    cards = make_cards(sites, rng, spec, P, centres, H, sway)
    pts = np.array([c['base'] + c['spine'] * c['size'] * .5 for c in cards])
    C0 = (np.percentile(pts, 2, 0) + np.percentile(pts, 98, 0)) / 2
    Cr = np.maximum((np.percentile(pts, 98, 0) - np.percentile(pts, 2, 0)) / 2, 1.0)
    ao = occlusion(cards)
    mean_lin = np.mean([ATLAS[atlas][t]['mean_linear'] for t in spec['tiles']], 0) if not conif else 1.0
    bark = spec['bark']
    mats = [dict(name=f'bark_{bark}', albedo=f'../textures/bark_{bark}_albedo.png', normal=f'../textures/bark_{bark}_normal.png', rough=.9),
            dict(name=f'leaf_{atlas}', albedo=f'../textures/{atlas}_albedo.png', normal=f'../textures/{atlas}_normal.png', rough=.6, cut=True)]
    d = f'{OUT}/{name}_{index}'
    os.makedirs(d, exist_ok=True)
    # chains ranked by thickness times length; a chain only goes in after its parent
    size = [r[ch[min(1, len(ch) - 1)]] * (1 + .25 * min(cum[ch[-1]] - cum[ch[0]], 8)) for ch, _ in chains]
    size[0] = 1e9
    rank = sorted(range(len(chains)), key=lambda i: -size[i])
    ph = rng.uniform(0, 6.28)
    limbphase = rng.random(len(chains))
    tris = []; bounds = None
    plan_wood = {0: spec.get('wood0', 4700), 1: spec.get('wood1', 1100), 2: spec.get('wood2', 170)}
    plan_cards = {0: ncards, 1: spec.get('cards1', 700), 2: spec.get('cards2', 390)}
    cap = {0: 12000, 1: 4000, 2: 1000}
    keys = np.array([c['key'] for c in cards])
    # spread the far-level picks evenly through the crown
    cell = np.floor(pts / 1.3).astype(int)
    seen = {}
    rankc = np.zeros(len(cards))
    for i in np.argsort(keys):
        k = tuple(cell[i]); seen[k] = seen.get(k, 0) + 1; rankc[i] = seen[k] + keys[i] * .9
    pickorder = np.argsort(rankc)
    for lod in (0, 1, 2):
        wood = Mesh(); used = {}; uswy = {}
        spent = 0
        twig_room = 900 if lod == 0 else 0
        for ci in rank:
            ch, parent = chains[ci]
            if len(ch) < 2 or (parent >= 0 and parent not in used): continue
            bole = ch[0] == 0
            pp, rr, s = chain_plan(ch, P, r, par, lod, H, bole)
            cost = 2 * s * (len(pp) - 1)
            if ci and spent + cost > plan_wood[lod] - twig_room: continue
            spent += cost; used[ci] = pp
            sw = np.interp(np.linspace(0, 1, len(pp)), np.linspace(0, 1, len(ch)), sway[ch])
            uswy[ci] = sw
            tube(wood, pp, rr, s, H, 1, sw, limbphase[ci], ph, bole)
        nc = min(plan_cards[lod], len(cards))
        if lod == 0:
            # hang every spray from drawn wood
            wp = []; ws = []
            for ci, pp in used.items():
                for j, (a, b) in enumerate(zip(pp[:-1], pp[1:])):
                    k = max(2, int(np.linalg.norm(b - a) / .12) + 1)
                    t = np.linspace(0, 1, k)
                    wp.append(a + (b - a) * t[:, None]); ws.append(uswy[ci][j] + (uswy[ci][j + 1] - uswy[ci][j]) * t)
            wp = np.concatenate(wp); ws = np.concatenate(ws)
            tree = cKDTree(wp)
            moved = []
            for c in cards:
                dist, j = tree.query(c['base'])
                moved.append(dist)
                if dist > .48:
                    c['base'] = wp[j] + (c['base'] - wp[j]) * (.48 / dist)
            # no bare limb ends: move a spray from the most crowded spot to each one
            ends = [pp[-1] for k, pp in used.items() if k]
            bases = np.array([c['base'] for c in cards])
            ct = cKDTree(bases)
            donors = list(np.argsort(ct.query(bases, 4)[0][:, 1:].mean(1)))
            taken = set()
            for e in ends:
                near = ct.query_ball_point(e, .6)
                if near:
                    taken.update(near); continue
                while donors and donors[0] in taken: donors.pop(0)
                j = donors.pop(0); taken.add(j)
                cards[j]['base'] = e - cards[j]['spine'] * min(.3, cards[j]['size'] * .2)
                rankc[j] = keys[j] * 2
            pickorder = np.argsort(rankc)
            # thin twigs carry the sprays that still hang clear of the wood
            far, j = tree.query(np.array([c['base'] for c in cards]))
            for i, c in enumerate(cards):
                c['sway'] = float(ws[j[i]])
            left = plan_wood[0] - spent
            for i in sorted(pickorder[:nc], key=lambda i: -far[i]):
                if far[i] < .28 or left < 6: break
                c = cards[i]
                a, b = wp[j[i]], c['base'] + c['spine'] * c['size'] * .15
                tube(wood, np.array([a, b]), np.array([.016, .006]), 3, H, 1, np.full(2, c['sway']), c['phase'], 0, False)
                left -= 6
            gap = float(np.percentile(far[pickorder[:nc]], 90))
        wood.done()
        wood.aux[:, 0] = .35 + .65 * ao(wood.pos.astype(float))
        leaves = Mesh()
        nc = min(nc, (cap[lod] - wood.tris) // (4 if lod < 2 else 2))
        chosen = [dict(cards[i]) for i in pickorder[:nc]]
        scale = 1.0 if lod == 0 else math.sqrt(len(cards) / nc) * (.93 if lod == 1 else .88)
        if scale > 1:
            for c in chosen:
                # grow about the middle of the spray so the outline stays put
                c['base'] = c['base'] - c['spine'] * c['size'] * (scale - 1) * .42
        add_cards(leaves, chosen, spec, H, (C0, Cr), centres, scale, lod, ao, mean_lin, atlas)
        leaves.done()
        low = leaves.pos[:, 1].min()
        if low < .25:
            leaves.pos[:, 1] = np.where(leaves.pos[:, 1] < .25, .25 - (.25 - leaves.pos[:, 1]) * .1, leaves.pos[:, 1])
        write_glb(f'{d}/lod{lod}.glb', [(wood, mats[0]), (leaves, mats[1])])
        tris.append({'total': wood.tris + leaves.tris, 'bark': wood.tris, 'leaves': leaves.tris, 'cards': len(chosen)})
        if lod == 0:
            allp = np.concatenate([wood.pos, leaves.pos])
            bounds = {'min': [round(float(v), 3) for v in allp.min(0)], 'max': [round(float(v), 3) for v in allp.max(0)]}
            crown_r = float(np.percentile(np.hypot(leaves.pos[:, 0], leaves.pos[:, 2]), 97))
            trunk = [i for i in range(1, n) if order[i] <= 0 and abs(P[i, 1] - 1.3) < .6]
            dbh_r = float(r[min(trunk, key=lambda i: abs(P[i, 1] - 1.3))]) if trunk else spec['dbh'] / 2
    info = {'name': f'{name}_{index}', 'species': spec['species'], 'form': spec['form'], 'height': bounds['max'][1],
            'crown_radius': round(crown_r, 2), 'trunk_radius_1p3': round(dbh_r, 3), 'stems': spec.get('stems', 1),
            'triangles': tris, 'bounds': bounds, 'bark': f'bark_{bark}', 'leaf_atlas': atlas, 'seed': seed,
            'atlas_tiles': spec['tiles'], 'lod_distances_m': [0, 25, 60, 140]}
    json.dump(info, open(f'{d}/tree.json', 'w'), indent=1)
    print(f"{name}_{index}: H {info['height']:.1f} R {crown_r:.1f} dbh_r {dbh_r:.2f} nodes {n} " +
          ' '.join(f"L{i} {t['total']} (bark {t['bark']}, {t['cards']} cards)" for i, t in enumerate(tris)) + f' foot-gap90 {gap:.2f}')


def main():
    from species import SPECIES
    want = sys.argv[2:] or list(SPECIES)
    for name in want:
        spec, seeds = SPECIES[name]
        for i, s in enumerate(seeds, 1):
            build(name, spec, s, i)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
