"""Tests what lies in out/ for the lake, from the saved files alone:   town/geo/run.sh py ../lake/check.py      Exit 1 when anything fails. About a minute.
FAILS on: a road that does not hang together with the join to the old map, a step or a kink in a road or in the ground, ground that differs from the old map at the rim of the strip, a house in the water, on a road or over another,
a wall or post that ends in the air, a dock that starts in the water or ends on dry ground, floating or buried things, things and trees in houses, roads or water, models or houses over their triangle limits, over 120,000 near
triangles in a 100 m square (trees not counted), house records with a name, a number or an owner, old map files that were changed. LISTS what is not proven."""
import json, math, os, subprocess, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../geo/lib']
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import lk, places as pl
from mesh import load
ROOT = D + '/../..'; OUT = D + '/out'; J = lambda n: json.load(open(f'{OUT}/{n}.json')); L, LAND, REC, HO, COV = J('lake'), J('land'), {r['id']: r for r in J('buildings')}, {h['id']: h for h in J('houses')}, J('cover'); LEVEL = LAND['level']; q2 = lambda p: np.reshape(p, (-1, 2)); poly = lambda p: Polygon(q2(p)) if not isinstance(p, dict) else Polygon(q2(p['o']), [q2(h) for h in p['holes']]); g = lambda x, y: float(lk.height(x, y))
LAKE = unary_union([poly(p) for p in LAND['lake']]); STRIP = unary_union([box(i * 144, j * 144, i * 144 + 144, j * 144 + 144) for i, j in LAND['strip']]); ROADS = [(r[0], LineString(q2(r[3])), 6.2, True) for r in LAND['roads']] + [(r['name'], LineString(q2(r['p'])), r['w'], False) for r in LAND['lanes']]; bad, note = {}, {}
def fail(k, *a): bad.setdefault(k, []).append(' '.join(str(v) for v in a))
def roads():
    RIM = unary_union([q.exterior for q in getattr(STRIP, 'geoms', [STRIP])])
    ls = [r[1] for r in ROADS]; n = len(ls); up = list(range(n)); jn = LAND['joins'][0]; start = min(range(n), key=lambda i: ls[i].distance(Point(jn['x'], jn['y']))); gap = ls[start].distance(Point(jn['x'], jn['y'])); gap < .5 or fail('no road at the join to the old map', f'{gap:.1f} m')
    seen = {start}; todo = [start]
    while todo: i = todo.pop(); new = {j for j in range(n) if j not in seen and ls[i].distance(ls[j]) < 1.}; seen |= new; todo += new
    [fail('a road cut off from the rest', ROADS[i][0], f'{ls[i].length:.0f} m', [round(v) for v in ls[i].coords[0]]) for i in range(n) if i not in seen]; note['roads that hang together with the join'] = [f'{len(seen)} of {n}, {sum(ls[i].length for i in seen) / 1000:.1f} km']; steep = 0
    for name, l, w, main in ROADS:
        t = np.arange(0, l.length, 1.); p = np.array([l.interpolate(v).coords[0] for v in t]); m = np.array([STRIP.contains(Point(*q)) for q in p]); z = lk.height(p[:, 0], p[:, 1]); s = np.diff(z); ok = m[1:] & m[:-1]; far_ = np.array([RIM.distance(Point(*q)) for q in p]) > 14; ok &= far_[1:] & far_[:-1]       # the last metres before the rim lie behind the barrier
        if not ok.any(): continue
        steep = max(steep, np.abs(s[ok]).max() if name in ('Wendell Road', 'Locks Pond Road', 'Lakeview Road') and main else 0); way = name in ('Wendell Road', 'Locks Pond Road', 'Lakeview Road') and main; lim = .17 if way else .28 if main else .42
        for i in np.flatnonzero(ok & (np.abs(s) > lim))[:2]: fail('a road too steep', name, f'{s[i] * 100:.0f} % at ({p[i][0]:.0f}, {p[i][1]:.0f})')
        if main and len(s) > 8: b = np.abs(s[4:] - s[:-4]); [fail('a kink in a road', name, f'{b[i] * 100:.0f} % in 4 m at ({p[i][0]:.0f}, {p[i][1]:.0f})') for i in np.flatnonzero((b > (.085 if way else .25)) & ok[4:] & ok[:-4])[:2]]
    for name, l, w, main in ROADS:
        for q in (l.coords[0], l.coords[-1]):
            if RIM.distance(Point(q)) < 1.5 and q[1] < -9300 and l.length > 16 and not any(p[0] == 'sign_closed' and math.dist(p[1:3], q) < 20 for p in L['placements']): fail('an open road end at the rim', name, q)
    note['steepest place of the drive to the lake'] = [f'{steep * 100:.1f} %']
def ground():
    d = np.load(OUT + '/land.npz'); H, N, O = d['height'] * .01, d['natural'] * .01, d['old'] * .01; X, Y = float(d['x0']) + 3 * np.arange(H.shape[1]), float(d['y0']) + 3 * np.arange(H.shape[0]); XX, YY = np.meshgrid(X, Y); ins = np.zeros(H.shape, bool); a, b = (XX // 144).astype(int), (YY // 144).astype(int); K = {tuple(k) for k in LAND['strip']}; ins = np.vectorize(lambda i, j: (i, j) in K)(a, b)
    for ax in (0, 1):
        s = np.abs(np.diff(H, axis=ax)); n = np.abs(np.diff(N, axis=ax)); m = ins[1:] & ins[:-1] if ax == 0 else ins[:, 1:] & ins[:, :-1]; w = np.argwhere(m & (s > 4) & (s > n + .8))
        for j, i in w[:4]: fail('a step in the ground', f'{s[j, i]:.1f} m in 3 m at ({X[i]:.0f}, {Y[j]:.0f})')
    F = np.load(OUT + '/far.npz'); fh = F['height'] + F['top']; e = []                                                  # the rim runs straight between the 24 m vertices of the far ground
    for i, j in K:
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) in K or (j + dj) * 144 > -9400: continue
            for k in range(49):
                x, y = (i * 144 + (144 if di > 0 else 0), j * 144 + 3 * k) if di else (i * 144 + 3 * k, j * 144 + (144 if dj > 0 else 0)); u, v = (x - float(F['x0'])) / 24, (y - float(F['y0'])) / 24; a, b = min(int(u), fh.shape[1] - 2), min(int(v), fh.shape[0] - 2); u -= a; v -= b; f = (fh[b, a] * (1 - u) + fh[b, a + 1] * u) * (1 - v) + (fh[b + 1, a] * (1 - u) + fh[b + 1, a + 1] * u) * v; e.append((abs(g(x, y) - f), x, y))
    w = max(e); w[0] > .06 and fail('a crack between the strip and the far ground', f'{w[0]:.2f} m at ({w[1]}, {w[2]})', sum(q[0] > .06 for q in e)); note['rim of the strip against the far ground'] = [f'{w[0]:.3f} m at most, {len(e)} points']
    s = np.flatnonzero(Y == -9300); s.size and note.__setitem__('at y -9300 against the old ground', [f'{np.abs(H[s[0]] - O[s[0]])[ins[s[0]]].max():.3f} m at most'])
    measured = bool(d['measured']); measured or note.setdefault('NOT PROVEN', []).append('the join to the map at y -9300 (and the road at y -8400): the heights of the old map are not in the repository; edge/edge.npz is awaited')
def houses():
    ROAD = unary_union([l.buffer(w / 2) for n, l, w, main in ROADS]); B = []; worst = (0, '')
    for n, x, y, h, turn in L['houses']:
        m, Q = load(f'{OUT}/houses/{n}.npz'); P = np.asarray(Q[0]['pos'], float); T = P.reshape(-1, 3, 3); r = math.radians(turn); c, s = math.cos(r), math.sin(r); px, py = x + P[:, 0] * c + P[:, 1] * s, y - (P[:, 1] * c - P[:, 0] * s); tn = [len(q['pos']) // 3 for q in Q[:2]]
        if n in ('dam', 'culvert'): continue
        R = REC[n]['ring'] if n in REC else m['ring']; b = Polygon([(x + u * c + v * s, y - (v * c - u * s)) for u, v in R]).buffer(0); f = Polygon(q2(HO[n]['foot'])).buffer(0) if n in HO and HO[n].get('foot') else None; B.append((n, b)); worst = max(worst, (tn[0], n)); tn[1] > 600 and fail('a house over its far limit', n, tn[1])
        if b.intersection(LAKE).area > .05: fail('a house in the water', n)
        if b.intersection(ROAD).area > .05: fail('a house on a road', n)
        if not STRIP.contains(b): fail('a house outside the strip', n)
        k = np.array(shapely.segmentize(b, 1.).exterior.coords); gz = lk.height(k[:, 0], k[:, 1])                   # the walls reach the ground all round
        lo = P[:, 2] + h; near = [(lo[np.hypot(px - a, py - e) < 1.6].min(initial=99), z, a, e) for (a, e), z in zip(k, gz)]; w = max(((v - z, a, e) for v, z, a, e in near if v < 90), default=(0, 0, 0)); w[0] > .12 and fail('a wall ends in the air', n, f'{w[0]:.2f} m at ({w[1]:.0f}, {w[2]:.0f})')
        if (gz - h).max() > 3.4: fail('a house buried', n, f'{(gz - h).max():.1f} m')
    t = shapely.STRtree([b for _, b in B]); [fail('two houses in one place', n, B[j][0]) for i, (n, b) in enumerate(B) for j in t.query(b) if j > i and b.intersection(B[j][1]).area > .3]; note['houses'] = [f'{len(B)}, the largest {worst[0]} near triangles ({worst[1]}) without its windows and doors']; return ROAD, B
def docks():
    for d in L['docks']:
        p = q2(d['p']); l = LineString(p); a, b = g(*p[0]) - LEVEL, LEVEL - g(*p[1]); w = l.intersection(LAKE.buffer(.5)).length
        if a < -.12: fail('a dock that does not reach the land', d['kind'], [round(float(v)) for v in p[0]], f'water {-a:.2f} m deep at its foot')
        if b < .3: fail('a dock that does not reach the water', d['kind'], [round(float(v)) for v in p[1]], f'{b:.2f} m')
        if w < 4.5: fail('a dock on land', d['kind'], [round(float(v)) for v in p[0]], round(w, 2))
        for t in np.arange(2, l.length, 1): q = l.interpolate(t); g(q.x, q.y) > LEVEL + d['deck'] and fail('a dock runs into the ground', d['kind'], f'({q.x:.0f}, {q.y:.0f})')
    e = [LEVEL - g(*q2(d['p'])[1]) for d in L['docks']]; note['docks'] = [f"{len(e)}, water at their ends {min(e):.2f} to {max(e):.2f} m, middle one {np.median(e):.2f} m"]
    for b in L['boats']: z = LEVEL - g(b['x'], b['y']); z < .3 and fail('a boat aground', b['x'], b['y'], f'{z:.2f} m')
WET = {'reeds', 'boulder', 'rope_floats', 'raft_swim', 'buoy_moor', 'lift_boat', 'bank_stone', 'dock_wood', 'dock_wood_end', 'dock_alu', 'dock_gang', 'boat/dock_straight', 'boat/dock_end', 'boat/dock_bench', 'pole_mooring'}
def things(ROAD, B):
    BT = shapely.STRtree([b for _, b in B]); M = L['models']; RT = shapely.STRtree([p for p in getattr(ROAD, 'geoms', [ROAD])]); on_dock = shapely.STRtree([LineString(q2(d['p'])).buffer(1.7) for d in L['docks']]); seen = {}
    for n, x, y, h, z, sc, sd, f in L['placements']:
        m = M[n]; q = Point(x, y); s = m['size']; gz = g(x, y); wet = LAKE.contains(q)
        if not STRIP.contains(q): fail('outside the strip', n, x, y)
        if n not in WET and wet and gz < LEVEL - .1 and not len(on_dock.query(q, 'intersects')): fail('a thing in the water', n, x, y, f.get('block'))
        S = m.get('solid') or []
        for a, b, c, d in S:
            dx, dy = math.sin(math.radians(h)), -math.cos(math.radians(h)); r = Polygon([(x + (u * dy - v * dx) * sc, y + (-u * dx - v * dy) * sc) for u, v in ((a, c), (b, c), (b, d), (a, d))])
            for k in BT.query(r, 'intersects'): B[k][1].intersection(r).area > .03 and f.get('block') != 'friend' and fail('a thing in a house', n, x, y, B[k][0])
            if any(RT.geometries[k].intersection(r).area > .03 for k in RT.query(r, 'intersects')) and n not in ('sign_closed', 'boulder'): fail('a thing on a road', n, x, y, f.get('block'))
            if n not in WET and not f.get('lie') and abs(z) < .01 and max(b - a, d - c) * sc < 6:
                c4 = [g(*p) for p in list(r.exterior.coords)[:4]]; up = gz - min(c4); up > m.get('skirt', .05) * sc + .34 and fail('a corner in the air', n, x, y, f'{up:.2f} m')
    for n, x, y, a, h, sd in L['trees'] + L['shrubs']:
        q = Point(x, y); r = .4 if 'shrub' not in n else .1
        if len([k for k in BT.query(q.buffer(r), 'intersects')]): fail('a tree or shrub in a house', n, x, y)
        if len(RT.query(q, 'intersects')): fail('a tree or shrub on a road', n, x, y)
        if LEVEL - g(x, y) > .05 and LAKE.buffer(-.5).contains(q): fail('a tree or shrub in the water', n, x, y)
    T = np.load(OUT + '/cover.npz')['trees']; P = shapely.points(T[:, 1], T[:, 2]); hide = [Polygon(q2(p)) for p in L['clear']]; keep = ~np.any([shapely.contains(p, P) for p in hide], axis=0)
    for k, i in zip(*BT.query(P, 'dwithin', 1.2)) if len(P) else []: keep[k] and fail('a wild tree in a house', *np.round(T[k][1:3], 1), B[i][0])
    for k, i in zip(*RT.query(P, 'intersects')): keep[k] and fail('a wild tree on a road', *np.round(T[k][1:3], 1))
    w = shapely.contains(LAKE.buffer(-.5), P); w.any() and fail('wild trees in the lake', int(w.sum())); note['wild trees'] = [f'{len(T)}, {int((~keep).sum())} of them cleared for the stretch']
def triangles():
    M = L['models']; F = {}; X = []
    for n, v in M.items():
        if n[:5] == 'game/' or not v.get('file'): continue
        if not os.path.exists(f"{ROOT}/{v['file']}"): fail('model missing', n); continue
        if n[:4] == 'kit/': v['tris'] = [len(q['pos']) // 3 for q in load(f"{ROOT}/{v['file']}")[1]][:2]
        if n[:5] == 'boat/': d = np.load(f"{ROOT}/{v['file']}"); p = v.get('part'); k = [q['name'] for q in json.loads(str(d['meta']))['parts']]; v['tris'] = [int((d['part%d' % i] == k.index(p)).sum() if p else len(d['pos%d' % i])) // 3 for i in (0, 1)]; continue
        lim = dict(prop=(600, 60), wall=(600, 60), large=(2500, 250)).get(v.get('kind'), (2500, 250)); own = 'town/lake/' in v['file']; own and (v['tris'][0] > lim[0] or v['tris'][1] > lim[1]) and fail('model over its limit', n, v['tris'])
    X = [[p[1], p[2], (M[p[0]]['tris'] or [0])[0]] for p in L['placements']] + [[b['x'], b['y'], M['boat/boat']['tris'][1]] for b in L['boats']]; fl = {}
    for n, x, y, *_ in L['shrubs']: fl[n] = fl.get(n) or json.load(open(f'{D}/../flora/out3/{n}/tree.json'))['triangles'][1]['total']; X.append([x, y, fl[n]])
    kit = {}; big = []
    for n, x, y, h, t in L['houses']:
        m, Q = load(f'{OUT}/houses/{n}.npz'); k = len(Q[0]['pos']) // 3
        for p in m.get('pieces') or []: kit[p[0]] = kit.get(p[0]) or len(load(f'{D}/../geo/out/kit/{p[0]}.npz')[1][0]['pos']) // 3; k += kit[p[0]]
        k > 12000 and fail('a house over its limit', n, k); X.append([x, y, k]); big.append(k)
    X = np.array(X); worst = (0, 0, 0); x0, y0 = X[:, 0].min(), X[:, 1].min(); H = {}
    for ox in range(4):
        for oy in range(4):
            k = np.c_[(X[:, 0] - x0 + ox * 25) // 100, (X[:, 1] - y0 + oy * 25) // 100].astype(int); u, i = np.unique(k, axis=0, return_inverse=True); s = np.bincount(i.ravel(), X[:, 2]); j = s.argmax(); worst = max(worst, (int(s[j]), int(x0 + u[j][0] * 100 - ox * 25), int(y0 + u[j][1] * 100 - oy * 25))); [fail('too many triangles', f'{int(v)} in the 100 m square at ({int(x0 + q[0] * 100 - ox * 25)}, {int(y0 + q[1] * 100 - oy * 25)})') for q, v in zip(u, s) if v > 120000]
    note['most near triangles in a 100 m square, trees not counted'] = [f'{worst[0]} at ({worst[1]}, {worst[2]})']; note['houses with windows and doors'] = [f'middle one {int(np.median(big))}, largest {max(big)} near triangles']
def privacy():
    for i, r in REC.items():
        for k in ('name', 'year', 'use', 'street_name', 'address', 'owner', 'number'):
            if r.get(k) and not (k in ('name', 'use') and i in ('lw-91', 'lw-94', 'lw-95', 'lw-99')): fail('a house record that says too much', i, k, r[k])
def old():
    r = subprocess.run(['git', 'diff', '--name-status', 'origin/main...HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n'); r += subprocess.run(['git', 'status', '--porcelain'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n')
    ch = [l for l in r if l.strip() and l.split()[-1].startswith('town/') and not l.split()[-1].startswith(('town/lake/', 'town/review/lake')) and l.split()[0] not in ('A', '??')]; [fail('an old file was changed', l) for l in ch if any(k in l for k in ('town/map', 'town/geo', 'town/campus', 'town/downtown'))]
if __name__ == '__main__':
    roads(); ground(); R_, B_ = houses(); docks(); things(R_, B_); triangles(); privacy(); old()
    for k, v in note.items(): print(f'{k}: ' + '; '.join(v))
    for k, v in bad.items(): print(f'FAIL {k}: {len(v)}'); [print('    ', s) for s in v[:int(sys.argv[1]) if len(sys.argv) > 1 else 6]]
    print('all good' if not bad else f'{sum(map(len, bad.values()))} faults'); sys.exit(bool(bad))
