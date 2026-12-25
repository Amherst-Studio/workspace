"""./run.sh py engine/test_roofs.py [--shots]
40 rings (synthetic shapes and real MassGIS public roofprints of Amherst/Hadley) x 7 roof kinds.
--shots also writes six example shells to out/tmp/roofs/ for lib/preview.py."""
import sys, os, json, glob, math, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [G + '/lib', G + '/engine']
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from mesh import Mesh, save
from roofs import roof, _clean

KINDS = ['gable', 'hip', 'gambrel', 'saltbox', 'mansard', 'shed', 'flat']
SHAPES = dict(
    rect=[(0, 0), (11, 0), (11, 7.5), (0, 7.5)],
    square=[(0, 0), (8, 0), (8, 8), (0, 8)],
    ell=[(0, 0), (12, 0), (12, 6), (6, 6), (6, 11), (0, 11)],
    tee=[(0, 0), (14, 0), (14, 7), (10, 7), (10, 13), (4, 13), (4, 7), (0, 7)],
    you=[(0, 0), (16, 0), (16, 12), (11, 12), (11, 6), (5, 6), (5, 12), (0, 12)],
    zed=[(0, 0), (9, 0), (9, 5), (15, 5), (15, 11), (6, 11), (6, 6), (0, 6)],
    plus=[(4, 0), (10, 0), (10, 4), (14, 4), (14, 10), (10, 10), (10, 14), (4, 14), (4, 10), (0, 10), (0, 4), (4, 4)],
    leanto=[(0, 0), (12, 0), (12, 8), (10, 8), (10, 10.5), (2, 10.5), (2, 8), (0, 8)],
    jogs=[(0, 0), (5, 0), (5, -.4), (7, -.4), (7, 0), (13, 0), (13, 8), (8, 8), (8, 8.5), (0, 8.5)],
    stair=[(0, 0), (18, 0), (18, 4), (14, 4), (14, 7), (10, 7), (10, 10), (6, 10), (6, 13), (0, 13)],
    comb=[(0, 0), (30, 0), (30, 14), (26, 14), (26, 7), (21, 7), (21, 14), (17, 14), (17, 7), (13, 7), (13, 14), (9, 14),
          (9, 7), (4, 7), (4, 14), (0, 14)],
    busy=[(0, 0), (4, 0), (4, -2), (9, -2), (9, 0), (15, 0), (15, -1.5), (20, -1.5), (20, 3), (23, 3), (23, 8), (20, 8),
          (20, 12), (17, 12), (17, 15), (13, 15), (13, 12), (10, 12), (10, 13), (7, 13), (7, 12), (3, 12), (3, 16),
          (-2, 16), (-2, 10), (-4, 10), (-4, 6), (0, 6)],
    octagon=[(2, 0), (6, 0), (8, 2), (8, 6), (6, 8), (2, 8), (0, 6), (0, 2)],
    trapezoid=[(0, 0), (12, 0), (10, 7), (1, 8)],
    triangle=[(0, 0), (10, 0), (4, 8)],
    angled=[(0, 0), (10, 0), (16, 4), (13, 8.5), (8, 6), (0, 6)],
)


def vary(ring, i, rng):
    a = rng.uniform(0, 2 * math.pi)
    c, s = math.cos(a), math.sin(a)
    j = 0.0 if i % 3 == 0 else 0.07
    out = [(x + rng.uniform(-j, j), y + rng.uniform(-j, j)) for x, y in ring]
    return [(x * c - y * s + 3, x * s + y * c - 5) for x, y in out]


def real_rings(want):
    """Public roofprints (read only). Spread over corner counts."""
    files = sorted(glob.glob(os.path.join(G, '../../.cache/roof-scan/structures/*.geojson')))
    pool = {}
    for f in files:
        for ft in json.load(open(f))['features']:
            g = ft.get('geometry') or {}
            if g.get('type') != 'Polygon':
                continue
            P = [((lon + 72.515) * 82350, (lat - 42.39) * 111090) for lon, lat in g['coordinates'][0]]
            cx = sum(p[0] for p in P) / len(P)
            cy = sum(p[1] for p in P) / len(P)
            P = _clean([(x - cx, y - cy) for x, y in P])
            if len(P) >= 4 and Polygon(P).is_valid and 30 < Polygon(P).area < 4000:
                pool[(round(cx), round(cy))] = P
    by = sorted(pool.values(), key=lambda p: (len(p), Polygon(p).area))
    if not by:
        return []
    return [('real%d_%dc' % (i, len(p)), p) for i, p in ((i, by[int((i + .5) * len(by) / want)]) for i in range(want))]


def rings():
    rng = np.random.default_rng(7)
    out = [(n, vary(r, i, rng)) for i, (n, r) in enumerate(SHAPES.items())]
    out += [(n + '2', vary([(x * 1.3, y * .8) for x, y in SHAPES[n]], i + 1, rng))
            for i, n in enumerate(['ell', 'tee', 'you', 'zed'])]
    return out + real_rings(40 - len(out))


def walls(m, ring, z, color):
    P = _clean(ring)
    for a, b in zip(P, P[1:] + P[:1]):
        m.poly([(*a, 0), (*b, 0), (*b, z), (*a, z)], 'clapboard', color)


def raycast(T, O, D):
    """First hit of each ray: (t, facing) with facing>0 meaning a front face."""
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    N = np.cross(e1, e2)
    best = np.full(len(O), np.inf)
    face = np.zeros(len(O))
    for s in range(0, len(O), 200):
        o, d = O[s:s + 200], D[s:s + 200]
        p = np.cross(d[:, None], e2[None])
        det = (p * e1[None]).sum(2)
        inv = 1 / np.where(np.abs(det) < 1e-12, np.inf, det)
        tv = o[:, None] - a[None]
        u = (tv * p).sum(2) * inv
        q = np.cross(tv, e1[None])
        v = (d[:, None] * q).sum(2) * inv
        t = (q * e2[None]).sum(2) * inv
        hit = (np.abs(det) >= 1e-12) & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-6)
        t = np.where(hit, t, np.inf)
        dot = -(d @ N.T)
        m = t.min(1)
        # two-sided walls are two coplanar faces: a front face at the same distance wins (the back one is culled)
        front = np.where((t <= m[:, None] + 1e-4) & (dot > 0), t, np.inf)
        k = np.where(np.isfinite(front.min(1)), front.argmin(1), t.argmin(1))
        best[s:s + 200] = m
        face[s:s + 200] = dot[np.arange(len(o)), k]
    return best, face


def samples(P, n, rng):
    poly = Polygon(P).buffer(-0.04)
    x0, y0, x1, y1 = poly.bounds
    from shapely import contains_xy
    pts = rng.uniform((x0, y0), (x1, y1), (n * 6, 2))
    pts = pts[contains_xy(poly, pts[:, 0], pts[:, 1])][:n]
    return pts


def test(name, ring, kind, rng):
    bad = []
    eave = 5.4
    m = Mesh()
    r = roof(m, ring, kind, eave, 38, 0.35, 'roof_asphalt', '#4b4c52', 'clapboard', '#dcdccf')
    nroof = None
    a = m.arrays()
    T = a['pos'].reshape(-1, 3, 3).astype(float)
    nroof = len(T)
    P = _clean(ring)
    poly = Polygon(P)
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    L = np.linalg.norm(N, axis=1)
    if (L < 2e-8).mean() > .01:
        bad.append('zero area triangles')
    up = [Polygon(t[:, :2]) for t, n, l in zip(T, N, L) if l > 1e-6 and n[2] / l > 0.05]
    cover = unary_union([u.buffer(0.001, join_style=2) for u in up])
    miss = poly.difference(cover.buffer(0.02, join_style=2)).area
    if miss > 1e-3:
        bad.append('plan misses %.2f m2' % miss)
    w = Mesh()
    walls(w, ring, eave, '#dcdccf')
    T2 = np.concatenate([T, w.arrays()['pos'].reshape(-1, 3, 3).astype(float)])
    xy = samples(P, 250, rng)
    O = np.c_[xy, np.full(len(xy), 60.0)]
    t, f = raycast(T2, O, np.tile((0, 0, -1.0), (len(xy), 1)))
    down = int((~np.isfinite(t) | (f <= 0)).sum())
    if down:
        bad.append('%d holes from above' % down)
    # oblique views: rays from the upper hemisphere into the building must meet a front face first
    top = max(r['ridge_z'], eave + .1)
    n = 500
    xy = samples(P, n, rng)
    tgt = np.c_[xy, rng.uniform(eave - .5, top, len(xy))]
    az = rng.uniform(0, 2 * math.pi, len(xy))
    el = rng.uniform(0.03, 1.2, len(xy))
    d = -np.c_[np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)]
    t, f = raycast(T2, tgt - d * 120, d)
    k = np.nonzero(np.isfinite(t) & (f <= 0))[0]
    for off in ((.006, .004, .005), (-.006, -.004, -.005)):        # slits under 6 mm are far below a pixel
        if len(k):
            t2, f2 = raycast(T2, (tgt - d * 120)[k] + off, d[k])
            k = k[np.isfinite(t2) & (f2 <= 0)]
    see = len(k)
    if see:
        k = k[0]
        bad.append('%d see-through rays, e.g. at %s' % (see, (tgt - d * 120 + d * t[:, None])[k].round(2).tolist()))
    hi = T[:, :, 2].max()
    lim = dict(flat=1.0, shed=3.4, mansard=6.4, hip=6.4, gable=6.4, gambrel=6.4, saltbox=6.4)[kind]
    if not (eave + .1 < r['ridge_z'] <= eave + lim) or hi > eave + lim:
        bad.append('ridge %.2f above eave, top %.2f' % (r['ridge_z'] - eave, hi - eave))
    if poly.area < 300 and nroof >= 600:
        bad.append('%d triangles on a house' % nroof)
    return bad, nroof, r['kind_used'], poly.area


def shots():
    os.makedirs(G + '/out/tmp/roofs', exist_ok=True)
    R = dict(rings())

    def turn(r, a):
        c, s = math.cos(a), math.sin(a)
        return [(x * c - y * s, x * s + y * c) for x, y in r]
    cases = [('gable_ell', SHAPES['ell'], 'gable', 38), ('gable_tee', SHAPES['tee'], 'gable', 36),
             ('hip_you', SHAPES['you'], 'hip', 32), ('gambrel_leanto', SHAPES['leanto'], 'gambrel', 28),
             ('mansard_zed', SHAPES['zed'], 'mansard', 12), ('flat_busy', SHAPES['busy'], 'flat', 0),
             ('gable_busy', SHAPES['busy'], 'gable', 32), ('saltbox_rect', SHAPES['rect'], 'saltbox', 40)]
    real = [n for n, r in R.items() if n.startswith('real') and 60 < Polygon(r).area < 400 and len(r) >= 10]
    cases += [('gable_' + real[-1], R[real[-1]], 'gable', 36), ('hip_' + real[len(real) // 2], R[real[len(real) // 2]], 'hip', 30)]
    for name, ring, kind, pitch in cases:
        lods = []
        for lod in (0, 1):
            m = Mesh(name)
            walls(m, ring, 5.4, '#c9bd9a')
            roof(m, ring, kind, 5.4, pitch, 0.35, 'roof_asphalt', '#55555c', 'clapboard', '#c9bd9a', lod=lod)
            lods.append(m)
        save(G + '/out/tmp/roofs/%s.npz' % name, lods, dict(name=name, kind='shell', ground=0))
        print('saved', name, lods[0].tris, lods[1].tris)


if __name__ == '__main__':
    if '--shots' in sys.argv:
        shots()
        sys.exit()
    t0 = time.time()
    rng = np.random.default_rng(1)
    R = rings()
    fails, house, big, fall = [], [], [], {}
    for name, ring in R:
        for kind in KINDS:
            try:
                bad, n, used, area = test(name, ring, kind, rng)
            except Exception as ex:
                import traceback
                traceback.print_exc()
                bad, n, used, area = ['CRASH %r' % ex], 0, kind, 0
            (house if area < 300 else big).append(n)
            if used != kind:
                fall.setdefault('%s->%s' % (kind, used), []).append(name)
            if bad:
                fails.append((name, kind, bad))
    for f in fails:
        print('FAIL', *f)
    print('%d rings (%d real) x %d kinds = %d roofs, %d failed, %.1f s' %
          (len(R), sum(n.startswith('real') for n, _ in R), len(KINDS), len(R) * len(KINDS), len(fails), time.time() - t0))
    print('house triangles: median %d max %d; large: max %d' % (np.median(house), max(house), max(big or [0])))
    print('fallbacks:', fall)
    sys.exit(bool(fails))
