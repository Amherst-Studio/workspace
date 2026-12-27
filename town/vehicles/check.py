"""Tests every vehicle in out/: triangle budgets, normals, facing, pivots, metadata, wheels on the ground, size against the real kind.   town/geo/run.sh py ../vehicles/check.py [name ...]"""
import sys, os, glob, json
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
BUDGET = dict(bicycle=(9000, 1500, 200), motorcycle=(18000, 3000, 300), scooter=(18000, 3000, 300), car=(45000, 6000, 600), bus=(45000, 7000, 900), truck=(45000, 7000, 900))
NEED = 'kind wheels axles steering seats handholds footpoints door_side passengers lamps plate exhaust collision crumple parts slots colors ages claim'.split()
def vehicle(path):
    z = np.load(path, allow_pickle=False); m = json.loads(str(z['meta'])); bad = []; F = bad.append; N = list(m['parts']); L = []
    for k in NEED:
        if k not in m: F('metadata missing: ' + k)
    if bad: return bad
    for i, b in enumerate(BUDGET[m['kind']]):
        P, n = z[f'pos{i}'].reshape(-1, 3, 3), z[f'nrm{i}'].reshape(-1, 3, 3); L.append((P, z[f'part{i}'][::3]))
        if len(P) > b: F(f'level {i}: {len(P)} triangles, limit {b}')
        if not np.isfinite(P).all() or not np.isfinite(n).all(): F(f'level {i}: broken numbers')
        if abs(np.linalg.norm(n, axis=2) - 1).max() > .01: F(f'level {i}: {int((abs(np.linalg.norm(n, axis=2) - 1) > .01).sum())} normals not of length 1')
        if z[f'age{i}'].shape != (len(P) * 3, 2): F(f'level {i}: dirt and rust missing')
        g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.linalg.norm(g, axis=1) / 2; ok = a > 1e-9; w = (g[ok] / (2 * a[ok])[:, None] * n[ok].mean(1)).sum(1)
        if (w < .2).sum(): F(f'level {i}: {int((w < .2).sum())} faces whose normals point the other way')
        if (~ok).sum() > len(P) * .002: F(f'level {i}: {int((~ok).sum())} triangles without area')
        if P[:, :, 2].min() < -.012: F(f'level {i}: reaches {P[:, :, 2].min():.3f} m into the ground')
    P0, w0 = L[0]
    for w in m['wheels']:
        k = N.index(w['part']); c = np.array(w['centre']); p = m['parts'][w['part']]
        if np.abs(np.array(p['pivot']) - c).max() > .002: F(w['part'] + ': pivot is not the centre of the wheel')
        for i, (P, q) in enumerate(L):
            t = P[q == k].reshape(-1, 3)
            if not len(t): F(f'{w["part"]}: missing in level {i}'); continue
            low = t[:, 2].min(); r = np.hypot(t[:, 1] - c[1], t[:, 2] - c[2]).max(); e = (.006, .02, .05)[i]
            if abs(low) > e: F(f'{w["part"]}, level {i}: lowest point {low * 1000:.0f} mm from the ground')
            if abs(r - w['radius']) > e: F(f'{w["part"]}, level {i}: radius {r:.3f}, metadata {w["radius"]}')
        t, nn = P0[w0 == k], z['nrm0'].reshape(-1, 3, 3)[w0 == k]; far = np.hypot(t[:, :, 1] - c[1], t[:, :, 2] - c[2]).mean(1) > w['radius'] - .008; o = t[far].mean(1) - c; o[:, 0] = 0; o /= np.linalg.norm(o, axis=1)[:, None]; s = (o * nn[far].mean(1)).sum(1)
        if len(s) and (s < 0).mean() > .02: F(w['part'] + ': the tread faces inwards')
    for n, p in m['parts'].items():
        k = N.index(n)
        if not (w0 == k).any(): F(f'part {n} has no shape'); continue
        if n == 'body': continue
        if p['parent'] not in N: F(f'part {n}: parent {p["parent"]} unknown')
        t = P0[w0 == k].reshape(-1, 3); d = np.maximum(np.maximum(t.min(0) - p['pivot'], p['pivot'] - t.max(0)), 0)
        if np.linalg.norm(d) > .08: F(f'part {n}: pivot {np.linalg.norm(d):.2f} m outside the part')
        if p['kind'] in ('turn', 'slide') and (not p['lim'] or p['lim'][0] >= p['lim'][1]): F(f'part {n}: no limits')
        if abs(np.linalg.norm(p['axis']) - 1) > .001: F(f'part {n}: axis is not of length 1')
    lo, hi = np.array(m['lo']) - .06, np.array(m['hi']) + .06; inside = lambda q: (np.array(q) >= lo).all() and (np.array(q) <= hi).all()
    for k in ('seats', 'handholds', 'footpoints', 'lamps'):
        for e in m[k]:
            if not inside(e['point']): F(f'{k}: {e.get("name", e.get("kind"))} lies outside the vehicle')
            if e.get('part', 'body') not in N: F(f'{k}: part {e["part"]} unknown')
    W = {w['part'] for w in m['wheels']}
    if 'body' in W or len(W) != len(m['wheels']): F('two wheels share a part')
    if m['steering'].get('part') in (None, 'body'): F('steering is not a part of its own')
    d_ = [s['name'] for s in m['seats'] if s.get('driver')]; hold = lambda k: {h['name'].split('_')[-1] for h in m[k] if h.get('seat', 'rider') in d_ + ['rider', 'driver']}
    for k in ('handholds', 'footpoints'):
        if hold(k) != {'left', 'right'}: F(f'{k}: the driver needs a left and a right one')
    if any(h.get('part') != m['steering']['part'] for h in m['handholds'] if h.get('seat', 'rider') in d_ + ['rider', 'driver']): F('the driver does not hold the steering part')
    for q in m.get('doors', []):
        if q['part'] not in N or q['part'] == 'body': F(f'door {q["part"]} is not a part of its own')
    sp = D + '/specs.json'; e = json.load(open(sp)).get('vehicles', {}).get(m['name'], {}).get('shape', {}) if os.path.exists(sp) else {}
    if e.get('triangles') != m['tris'] or e.get('seat_points') != m['seats'] or any(e.get(k) != m[k] for k in ('parts', 'handholds', 'footpoints')): F('specs.json does not match the model')
    if not any(s.get('driver') for s in m['seats']): F('nobody can drive it')
    if not 1 <= len(m['collision']) <= 6: F('collision boxes: 1 to 6')
    e_ = .32 if m['kind'] in ('bus', 'truck') else .21                                                                        # mirrors stick out
    B = m['collision']; lo_, hi_ = np.min([b['lo'] for b in B], 0), np.max([b['hi'] for b in B], 0)
    if (lo_ < lo - .02).any() or (hi_ > hi + .02).any(): F('a collision box sticks out')
    if (lo_[:2] > np.array(m['lo'][:2]) + [e_, .21]).any() or (hi_[:2] < np.array(m['hi'][:2]) - [e_, .21]).any(): F('the collision boxes leave an end open')
    size = dict(width=m['size'][0], length=m['size'][1], height=m['size'][2], wheelbase=abs(m['axles'][0][1] - m['axles'][-1][1]))
    for k, r in m['claim'].items():
        if k in size and not r[0] <= size[k] <= r[1]: F(f'{k} {size[k]:.2f} m, the real kind has {r[0]} to {r[1]}')
    if m['kind'] in ('car', 'bus', 'truck') and abs(P0[:, :, 0].min() + P0[:, :, 0].max()) > .02: F('not in the middle of its axles from side to side')
    for i in (1, 2):
        d = np.abs(np.concatenate([L[i][0].reshape(-1, 3).min(0) - P0.reshape(-1, 3).min(0), L[i][0].reshape(-1, 3).max(0) - P0.reshape(-1, 3).max(0)])).max()
        if d > (.05, .12)[i - 1] * (1 if m['kind'] in ('bicycle', 'motorcycle', 'scooter') else 1.5): F(f'level {i}: outline differs by {d:.2f} m')
    return bad
if __name__ == '__main__':
    Q = [f'{D}/out/{a}.npz' for a in sys.argv[1:]] or sorted(glob.glob(D + '/out/*.npz')); n = 0
    for q in Q: b = vehicle(q); n += bool(b); print('FAIL' if b else 'ok  ', os.path.basename(q)[:-4], *['\n     | ' + x for x in b])
    print(len(Q), 'vehicles,', n, 'failed'); sys.exit(n > 0)
