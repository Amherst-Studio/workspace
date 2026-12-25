"""Where the door, the steps, the porch and the garage of every house really are in the game: the game's own house
builder (town/geo/engine/compile.py, seeded per record) is run and asked. -> data/homes.json.gz
   town/geo/run.sh py ../streets/homes.py            about 12 minutes, four processes; --missing: only the ones still without a door
The builder needs the height of the ground and the pavement, from files that are not in this repository. Stand-ins:
the 5 m scan (data/ground.npz) for the height, the road lines of the map for the pavement. So the steps of a few homes can turn another way in the game."""
import gzip, json, math, os, sys, types
from concurrent.futures import ProcessPoolExecutor
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); G = os.path.dirname(D) + '/geo'
HALF = [2.85, 4.3, 5, 5.9, 7]
class Scan:
    """Ground height from the 5 m scan."""
    def __init__(s):
        z = np.load(D + '/data/ground.npz'); s.x0, s.y0, s.step = float(z['x0']), float(z['y0']), float(z['step']); s.h = np.cumsum(np.cumsum(z['d'].astype(np.int64), axis=0), axis=1).astype(np.int32) * float(z['unit'])
    def __call__(s, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); u = np.clip((x - s.x0) / s.step, 0, s.h.shape[1] - 1.001); v = np.clip((y - s.y0) / s.step, 0, s.h.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; h = s.h
        return (h[j, i] * (1 - a) + h[j, i + 1] * a) * (1 - b) + (h[j + 1, i] * (1 - a) + h[j + 1, i + 1] * a) * b
def engine():
    """compile.py with the two stand-ins, and ears on where it puts doors and garages."""
    import shapely
    scan = Scan(); t = types.ModuleType('terrain'); t.height = lambda x, y: float(scan(x, y))
    def datum(o, ring):
        P = [(o[0] + x, o[1] - y) for x, y in ring]; P += [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(P, P[1:] + P[:1])]; h = scan(*np.array(P).T); return min(h.mean() + (h.max() - h.mean()) * .6, h.min() + 1.35)
    def around(o, ring): z = datum(o, ring); return lambda x, y: float(scan(o[0] + float(x), o[1] - float(y))) - z
    t.datum, t.around = datum, around; sys.modules['terrain'] = t
    m = json.load(open(os.path.dirname(os.path.dirname(G)) + '/src/map.json')); R = [shapely.LineString(np.reshape(r[2], (-1, 2))) for r in m['roads'] if r[1] > 0]; W = np.array([HALF[r[1]] for r in m['roads'] if r[1] > 0]); T = shapely.STRtree(R)
    p = types.ModuleType('pavement'); p.FAR = 2.1
    def over(o, ring, step=.25):
        q = shapely.LinearRing([(o[0] + x, o[1] - y) for x, y in ring]); i = T.query(q, 'dwithin', 9.5); return min([2.1] + [float(R[k].distance(q)) - W[k] for k in i])
    p.over = over; p.clearance = lambda x, y: min([2.1] + [float(R[k].distance(shapely.Point(x, y))) - W[k] for k in T.query(shapely.Point(x, y), 'dwithin', 9.5)]); sys.modules['pavement'] = p
    sys.path[:0] = [G + '/lib', G + '/engine']; import compile as C
    heard = {}; pg, pp = C.plan_garage, C.porch_geometry
    def garage(*a): s = pg(*a); heard['garage'] = [q for q in s if q.get('garage')]; return s
    def porch(m_, pieces, b, D_, masses, house, seg, at, lod, *k):
        r = pp(m_, pieces, b, D_, masses, house, seg, at, lod, *k)
        if not lod:
            heard['site'] = b.site; heard['n'] = b.front_n
            heard.update(door=None if seg is None else (seg['p0'] + (seg['p1'] - seg['p0']) * at, seg['n']), porch=[list(map(tuple, q)) for q in b.porches], decks=[list(map(tuple, q)) for q in k[-1]])
            P_ = D_.get('porch') or {}
            if not b.porches and P_.get('add') and seg is not None: w, dep = P_['add']; w = min(w, seg['L']); d = (seg['p1'] - seg['p0']) / seg['L']; c = seg['p0'] + d * min(max(at * seg['L'], w / 2), seg['L'] - w / 2); n = seg['n']; q = C.fit_outdoor(b, [tuple(c + d * w / 2 + n * dep), tuple(c - d * w / 2 + n * dep), tuple(c - d * w / 2), tuple(c + d * w / 2)], house); heard['porch'] += [q] if q else []
            if D_.get('canopy') == 'entry_portico' and seg is not None and not heard['porch']: heard['porch'].append(C.box_ring(heard['door'][0], seg['n'], 4.9, 1.96))
        return r
    C.plan_garage, C.porch_geometry = garage, porch; return C, heard, datum
def one(recs, shells=None):
    C, heard, datum = engine(); out = {}
    for r in recs:
        heard.clear(); ox, oy = r['origin']; pt = lambda q: [round(ox + float(q[0]), 2), round(oy - float(q[1]), 2)]; hd = lambda n: round(math.degrees(math.atan2(float(n[0]), float(n[1]))) % 360, 1)
        try: near, far, meta = C.compile_record(r)
        except Exception as e: out[r['id']] = dict(error=repr(e)[:80]); continue
        v = dict(style=meta['style'])
        if heard.get('door'): v['door'] = pt(heard['door'][0]) + [hd(heard['door'][1])]
        if heard.get('garage'): v['garage'] = [pt((s['p0'] + s['p1']) / 2) + [hd(s['n']), round(float(s['L']), 2)] for s in heard['garage']]
        n_ = lambda y: (math.sin(y), -math.cos(y)); D0 = [(p[1], p[2], p[3], n_(p[4]), p[0]) for p in meta['pieces'] if p[0][:5] == 'door_' or p[0] in ('entry_glass', 'entry_canopy', 'storefront_door')]; G0 = [(p[1], p[2], n_(p[4]), 5. if 'two' in p[0] else 2.8) for p in meta['pieces'] if p[0][:7] == 'garage_']
        if 'door' not in v and D0:                                                                                     # styles that draw their own entrances: from the pieces they put
            fn = heard.get('n', (0, -1)); lowest = min(d[2] for d in D0); D0 = [d for d in D0 if d[2] < lowest + 1.3]; D0.sort(key=lambda d: (-round(d[3][0] * fn[0] + d[3][1] * fn[1], 1), d[4] == 'door_patio')); f = [d for d in D0 if d[3][0] * fn[0] + d[3][1] * fn[1] > .7 and d[4] != 'door_patio'] or D0[:1]
            f.sort(key=lambda d: d[0] * -fn[1] + d[1] * fn[0]); a = f[len(f) // 2]; v['door'] = pt(a) + [hd(a[3])]; o = [pt(d) + [hd(d[3])] for d in f if d is not a]; v.update(doors=o) if o else None
        if 'garage' not in v and G0: v['garage'] = [pt(g) + [hd(g[2]), g[3]] for g in G0[:3]]
        st = [np.array(p.exterior.coords[:-1]) for p in (heard['site'].taken if 'site' in heard else [])]
        if st: v['steps'] = [[c for q in p for c in pt(q)] for p in st]
        for k in ('porch', 'decks'):
            if heard.get(k): v[k] = [[c for q in p for c in pt(q)] for p in heard[k] if len(p) > 2]
        out[r['id']] = v
        if shells: os.makedirs(shells, exist_ok=True); C.save(f'{shells}/{r["id"]}.npz', [near, far], dict(meta, z=float(datum(r['origin'], r['ring']))))
    return out
def records(): return [r for r in json.load(open(G + '/records/buildings.json')) if not r['protected'] and r['kind'] != 'outbuilding']
if __name__ == '__main__':
    R = records(); old = {}; n = 0; out = {}
    if sys.argv[1:] == ['--missing']: old = json.load(gzip.open(D + '/data/homes.json.gz')); R = [r for r in R if 'door' not in old.get(r['id'], {})]
    elif sys.argv[1:]: n = int(sys.argv[1]); R = R[::max(1, len(R) // n)]
    with ProcessPoolExecutor(4) as X:
        for v in X.map(one, [R[i::64] for i in range(64)]): out.update(v)
    print(len(out), 'buildings; without a door', sum('door' not in v for v in out.values()), 'with a garage', sum('garage' in v for v in out.values()), 'failed', sum('error' in v for v in out.values()), [v for v in out.values() if 'error' in v][:3])
    out = {**old, **out}
    if not n:
        with gzip.GzipFile(D + '/data/homes.json.gz', 'wb', 9, mtime=0) as f: f.write(json.dumps(dict(sorted(out.items())), separators=(',', ':')).encode())
