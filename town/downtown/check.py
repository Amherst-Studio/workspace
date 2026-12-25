"""Tests out/downtown.json against the map: town/geo/run.sh py ../downtown/check.py [--list]   Exit 1 when anything fails. About a minute.
FAILS on: solid things inside a building, in a street lane, within 1 m of (or in front of, unless front: true) a hand-made building or hung on one; less than 1.5 m of clear walk;
a blocked door or drive; a bay a 4.8 x 1.9 m car cannot get into from the street with every other bay taken; overlapping solids; floating or buried things; over 150,000 near
triangles in any 100 m square; a model file that is missing or over its limits. LISTS paved areas over 60 m2 and building backs over 6 m that are still empty."""
import json, sys, os, math, time
from concurrent.futures import ProcessPoolExecutor
import dt; from dt import *
T0 = time.time(); J = json.load(open(D + '/out/downtown.json')); IT = J['placements']; FL = J['flats']; BY = J['bays']; bad = {}; note = {}
def fail(k, *a): bad.setdefault(k, []).append(' '.join(str(v) for v in a))
def tag(i): return f'{i[0]} at ({i[1]:.1f}, {i[2]:.1f}) [{i[7].get("block")}]'
SOL = [(k, g) for k, i in enumerate(IT) for g in outline(i[0], i[1], i[2], i[3], i[5])]; STREE = shapely.STRtree([g for _, g in SOL]); LOW = {'wheel_stop'}
def bay_poly(b, l=None, w=None): return Polygon([turn(b['x'], b['y'], b['heading'], u * (w or b['width']) / 2, v * (l or b['length']) / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
BPOLY = [bay_poly(b) for b in BY]
def buildings():
    for k, g in SOL:
        i = IT[k]; wall = i[7].get('wall'); M = meta(i[0])
        for q in BTREE.query(g.buffer(1.0)):
            B = LOCAL[q]; d = B.poly.distance(g)
            if B.protected and d < .995: fail('too near a hand-made building', tag(i), f'{d:.2f} m from {B.id}')
            if B.poly.intersection(g).area > .02 and B.id != wall: fail('inside a building', tag(i), B.id)
        if M['hi'][2] > .25:
            for q in FTREE.query(g):
                if FRONTS[q].intersection(g).area > .03:
                    if not i[7].get('front'): fail('in front of a hand-made building', tag(i), FOWN[q].id)
                    elif M['hi'][2] > 1.7 and not i[7].get('slim'): fail('hides a hand-made front', tag(i), FOWN[q].id)
        b = g.bounds; u, v = np.meshgrid(np.arange(b[0], b[2] + .2, .2), np.arange(b[1], b[3] + .2, .2))
        if ((kind(u, v) == STREET) & shapely.contains_xy(g, u, v)).any(): fail('in a street lane', tag(i))
    for i in IT:
        w = i[7].get('wall')
        if w and BUILD[w].protected: fail('hung on a hand-made building', tag(i), w)
        if w and BUILD[w].poly.exterior.distance(Point(i[1], i[2])) > .12: fail('not on its wall', tag(i), w)
        if meta(i[0])['kind'] == 'wall' and not w: fail('wall piece without a wall', tag(i))
def overlaps():
    n = 0
    for a, (k, g) in enumerate(SOL):
        s = affinity.scale(g, .86, .86) if max(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) > 2.3 else g
        for b in STREE.query(s):
            if SOL[b][0] <= k: continue
            t = SOL[b][1]; t = affinity.scale(t, .86, .86) if max(t.bounds[2] - t.bounds[0], t.bounds[3] - t.bounds[1]) > 2.3 else t
            if s.intersection(t).area > .004: fail('solid things overlap', tag(IT[k]), 'and', tag(IT[SOL[b][0]]))
    t = shapely.STRtree(BPOLY)
    for k, g in SOL:
        if IT[k][0] in LOW: continue
        for b in t.query(g):
            if BPOLY[b].intersection(g).area > .02: fail('stands in a parking bay', tag(IT[k]))
    for a, g in enumerate(BPOLY):
        for b in t.query(g):
            if b > a and g.intersection(BPOLY[b]).area > .25: fail('bays overlap', f'({BY[a]["x"]}, {BY[a]["y"]}) and ({BY[b]["x"]}, {BY[b]["y"]}) [{BY[a]["block"]}]')
        q = BPOLY[a].buffer(-.45); b = q.bounds; u, v = np.meshgrid(np.arange(b[0], b[2], .25), np.arange(b[1], b[3], .25)); m = shapely.contains_xy(q, u, v); k = kind(u, v)[m]
        if len(k) and (~np.isin(k, (PAVED, STREET))).mean() > .06: fail('bay off the asphalt', f'({BY[a]["x"]}, {BY[a]["y"]}) [{BY[a]["block"]}] {(~np.isin(k, (PAVED, STREET))).mean():.0%}')
def seats():
    for i in IT:
        M = meta(i[0])
        if M['kind'] == 'wall': continue
        lo, hi = base(i[0], i[1], i[2], i[3], i[5]); lo -= i[4]; hi -= i[4]
        if lo < -(M['skirt'] * i[5] + .06): fail('floats', tag(i), f'{-lo:.2f} m, foot reaches {M["skirt"]:.2f}')
        if hi > (.18 if M['kind'] == 'large' else .15): fail('buried', tag(i), f'{hi:.2f} m')
def doors():
    for d in J['doors']:
        g = Polygon([turn(d['x'], d['y'], d['heading'], u, v) for u, v in ((-d['width'] / 2, .05), (d['width'] / 2, .05), (d['width'] / 2, 1.45), (-d['width'] / 2, 1.45))])
        for q in STREE.query(g):
            if SOL[q][1].intersection(g).area > .02 and IT[SOL[q][0]][0] != 'steps_metal': fail('blocks a door', tag(IT[SOL[q][0]]), f'{d["kind"]} door at ({d["x"]}, {d["y"]})')
        for g2 in BPOLY:
            if g2.distance(g) == 0 and g2.intersection(g).area > .5: fail('a bay blocks a door', f'door at ({d["x"]}, {d["y"]})')
def raster(x0, y0, x1, y1, s, shapes):
    from PIL import Image, ImageDraw
    k = 4; im = Image.new('L', (int(round((x1 - x0) / s)), int(round((y1 - y0) / s)))); dr = ImageDraw.Draw(im)
    for g in shapes: dr.polygon([((a - x0) / s - .5, (b - y0) / s - .5) for a, b in g.exterior.coords], fill=1)
    return np.asarray(im, bool)
def walks():
    s = .1; R = 6.4
    for k, g in SOL:
        c = g.centroid; x0, y0 = c.x - R, c.y - R; b = g.bounds; u, v = np.meshgrid(np.arange(b[0], b[2] + .2, .2), np.arange(b[1], b[3] + .2, .2))
        if not (kind(u, v) == WALK).any(): continue
        X, Y = np.meshgrid(x0 + (np.arange(128) + .5) * s, y0 + (np.arange(128) + .5) * s); W = kind(X, Y) == WALK; W = ND.binary_closing(np.pad(W, 8, 'edge'), iterations=2)[8:-8, 8:-8]
        near = [SOL[q][1] for q in STREE.query(box(x0, y0, x0 + 2 * R, y0 + 2 * R))]; O = raster(x0, y0, x0 + 12.8, y0 + 12.8, s, near); e = lambda m: ND.distance_transform_edt(np.pad(m, 1, 'edge'))[1:-1, 1:-1] * s > .74
        before = e(W); after = e(W & ~O); lb, nb = ND.label(before); la, na = ND.label(after); edge = np.zeros_like(W); edge[:3] = edge[-3:] = True; edge[:, :3] = edge[:, -3:] = True
        near_ = ND.binary_dilation(raster(x0, y0, x0 + 12.8, y0 + 12.8, s, [g]), iterations=9)
        for i in range(1, nb + 1):                                                                              # a real cut leaves two pieces of some size, both going on past the window
            m = lb == i
            if not (m & near_).any(): continue
            got = [j for j in np.unique(la[m & (la > 0)]) if (la == j).sum() * s * s > 3.5 and ((la == j) & edge).sum() > 12]
            whole = not got and (m & edge).sum() > 25 and len(ND.find_objects(ND.label(m & edge)[0])) > 1
            if len(got) > 1 or whole: fail('less than 1.5 m of clear walk', tag(IT[k])); break
# ---- the car
RAD, NH, S = 5.2, 32, .25; STEP = RAD * 2 * math.pi / NH; DISC = (-.4, .8, 2.0, 3.2); REAR = 1.4                  # REAR: rear axle to the middle of the car
def moves():
    out = []
    for h in range(NH):
        a = 2 * math.pi * h / NH; L = []
        for d in (1, -1):
            for t in (-1, 0, 1):
                if t == 0: dx, dy = math.sin(a) * STEP * d, -math.cos(a) * STEP * d; h2 = h
                else: b = a + t * d * 2 * math.pi / NH; dx = t * RAD * (math.cos(a) - math.cos(b)); dy = t * RAD * (math.sin(a) - math.sin(b)); h2 = (h + t * d) % NH; 
                L.append((h2, round(dx / S), round(dy / S)))
        out.append(L)
    return out
MV = np.array(moves())
def free_states(x0, y0, nx, ny, solids, cars):
    f = 2; X, Y = np.meshgrid(x0 + (np.arange(nx * f) + .5) * S / f, y0 + (np.arange(ny * f) + .5) * S / f); k = kind(X, Y); ok = np.isin(k, (STREET, PAVED)); hard = (k == BUILDING) | raster(x0, y0, x0 + nx * S, y0 + ny * S, S / f, solids + cars)
    soft = ND.binary_erosion(np.pad(~ok & ~hard, 3, 'edge'), iterations=3)[3:-3, 3:-3]                        # a bumper may hang 0.4 m over a verge
    d = ND.distance_transform_edt(~(hard | soft)) * S / f; F = np.zeros((NH, ny, nx), bool); cx = x0 + np.arange(nx) * S; cy = y0 + np.arange(ny) * S
    for h in range(NH):
        a = 2 * math.pi * h / NH; m = np.ones((ny, nx), bool)
        for o in DISC:
            i = np.round((cx + math.sin(a) * o - x0) / S * f - .5).astype(int); j = np.round((cy - math.cos(a) * o - y0) / S * f - .5).astype(int); good = (i >= 0) & (i < nx * f); gj = (j >= 0) & (j < ny * f); m &= d[np.clip(j, 0, ny * f - 1)][:, np.clip(i, 0, nx * f - 1)] > 1.08; m[:, ~good] = False; m[~gj] = False
        F[h] = m
    return F
def spread(F, seen, front, stop=None):
    NH_, ny, nx = F.shape; f = front
    while len(f[0]):
        h, j, i = f; A = []
        for m in range(6):
            h2, dx, dy = MV[h, m, 0], MV[h, m, 1], MV[h, m, 2]; i2, j2 = i + dx, j + dy; g = (i2 >= 0) & (i2 < nx) & (j2 >= 0) & (j2 < ny); h2, j2, i2 = h2[g], j2[g], i2[g]; g = F[h2, j2, i2] & ~seen[h2, j2, i2]; h2, j2, i2 = h2[g], j2[g], i2[g]; seen[h2, j2, i2] = True; A.append((h2, j2, i2))
        f = tuple(np.concatenate([a[c] for a in A]) for c in range(3)); q = np.unique(np.ravel_multi_index(f, F.shape)) if len(f[0]) else f[0]; f = np.unravel_index(q, F.shape) if len(q) else ((), (), ())
        if stop is not None and len(f[0]) and stop[f].any(): return True
    return False
def lot(group):
    P = [BPOLY[b] for b in group]; b = shapely.union_all(P).bounds; x0, y0 = math.floor(b[0] - 26), math.floor(b[1] - 26); nx, ny = int((math.ceil(b[2] + 26) - x0) / S), int((math.ceil(b[3] + 26) - y0) / S); area = box(x0, y0, x0 + nx * S, y0 + ny * S)
    sol = [SOL[q][1] for q in STREE.query(area) if IT[SOL[q][0]][0] not in LOW]; near = [k for k, g in enumerate(BPOLY) if g.intersects(area)]; car = {k: bay_poly(BY[k], 4.6, 1.82) for k in near}
    F = free_states(x0, y0, nx, ny, sol, list(car.values())); cx, cy = np.meshgrid(x0 + np.arange(nx) * S, y0 + np.arange(ny) * S); st = kind(cx, cy) == STREET; seen = F & st[None]
    # start from cars that stand wholly in the street and could drive along it
    for h in range(NH): a = 2 * math.pi * h / NH; seen[h] &= (kind(cx + math.sin(a) * 2.6, cy - math.cos(a) * 2.6) == STREET)
    spread(F, seen, np.nonzero(seen)); out = []; w = 13
    for k in group:
        b_ = BY[k]; i0, j0 = max(0, int((b_['x'] - w - x0) / S)), max(0, int((b_['y'] - w - y0) / S)); n = int(2 * w / S); n1, n2 = min(n, nx - i0), min(n, ny - j0); xx, yy = x0 + i0 * S, y0 + j0 * S; win = box(xx, yy, xx + n1 * S, yy + n2 * S)
        G_ = free_states(xx, yy, n1, n2, [g for g in sol if g.intersects(win)], [c for q, c in car.items() if q != k and c.intersects(win)]); goal = seen[:, j0:j0 + n2, i0:i0 + n1]; sn = np.zeros_like(G_)
        for flip in ((0, 180) if b_['kind'] != 'parallel' else (0,)):
            h = round((b_['heading'] + flip) % 360 / 360 * NH) % NH
            for dh in (0, 1, -1):
                for v in (-.3, 0, .25): rx, ry = turn(b_['x'], b_['y'], b_['heading'] + flip, 0, v - REAR); i, j = round((rx - xx) / S), round((ry - yy) / S); hh = (h + dh) % NH; sn[hh, j - 1:j + 2, i - 1:i + 2] |= G_[hh, j - 1:j + 2, i - 1:i + 2]
        if not sn.any(): out.append((k, 'the car does not fit')); continue
        if (sn & goal).any() or spread(G_, sn, np.nonzero(sn), goal): continue
        out.append((k, 'no way in or out'))
    return out
def bays():
    G_ = {}
    for k, b in enumerate(BY): G_.setdefault((b['block'], b['lot'], int(b['x'] // 60), int(b['y'] // 60)) if b['kind'] == 'parallel' or b['lot'] == 'street' else (b['block'], b['lot']), []).append(k)
    L = []
    for g in G_.values(): L += [g[i:i + 70] for i in range(0, len(g), 70)]
    L.sort(key=lambda g: -len(g))
    with ProcessPoolExecutor(4) as X:
        for r in X.map(lot, L):
            for k, w in r: fail('a car cannot reach a bay', f'({BY[k]["x"]}, {BY[k]["y"]}) {BY[k]["lot"]} [{BY[k]["block"]}]: {w}')
def drives():
    """Everything a van could drive to before must still be reachable, except where the thing itself stands."""
    s = .25; x0, y0, x1, y1 = CORE; X, Y = np.meshgrid(np.arange(x0 + s / 2, x1, s), np.arange(y0 + s / 2, y1, s)); k = kind(X, Y); ok = np.isin(k, (STREET, PAVED)); O = raster(x0, y0, x1, y1, s, [g for a, g in SOL if IT[a][0] not in LOW]); e = lambda m: ND.distance_transform_edt(m) * s > 1.2
    def reach(m): l, n = ND.label(e(m)); q = np.unique(l[(k == STREET) & (l > 0)]); return np.isin(l, q)
    A, B = reach(ok), reach(ok & ~O); lost = A & ~B & ~ND.binary_dilation(O, iterations=6); lost = ND.binary_opening(lost, iterations=2); l, n = ND.label(lost)
    for i, sl in enumerate(ND.find_objects(l), 1):
        a = (l[sl] == i).sum() * s * s
        if a > 14: fail('blocks a drive', f'{a:.0f} m2 around ({x0 + (sl[1].start + sl[1].stop) / 2 * s:.0f}, {y0 + (sl[0].start + sl[0].stop) / 2 * s:.0f}) can no longer be reached')
def triangles():
    worst = (0, 0, 0); X = np.array([[i[1], i[2], J['models'][i[0]]['tris'][0]] for i in IT])
    for x in range(-820, 80, 25):
        for y in range(1040, 2080, 25):
            t = X[(X[:, 0] >= x) & (X[:, 0] < x + 100) & (X[:, 1] >= y) & (X[:, 1] < y + 100), 2].sum(); worst = max(worst, (int(t), x, y))
            if t > 150000: fail('too many triangles', f'{int(t)} in the 100 m square at ({x}, {y})')
    note['most near triangles in a 100 m square'] = [f'{worst[0]} at ({worst[1]}, {worst[2]})']
def files():
    for m, v in J['models'].items():
        if m[:5] == 'game/': continue
        if not os.path.exists(D + '/../../' + v['file']): fail('model missing', m)
        lim = dict(prop=(600, 60), wall=(600, 60), large=(2500, 250)).get(v['kind'])
        if lim and m[:4] != 'kit/' and (v['tris'][0] > lim[0] or v['tris'][1] > lim[1]): fail('model over its limit', m, v['tris'])
def empty():
    r0, c0 = int((CORE[1] - Y0) * 2), int((CORE[0] - X0) * 2); r1, c1 = int((CORE[3] - Y0) * 2), int((CORE[2] - X0) * 2); k = KIND[r0:r1, c0:c1]; X, Y = np.meshgrid(CORE[0] + (np.arange(c1 - c0) + .5) / 2, CORE[1] + (np.arange(r1 - r0) + .5) / 2)
    st = np.hypot(*np.mgrid[-3:4, -3:4]) <= 3.2; lots = ND.binary_opening(k == PAVED, st) | ND.binary_opening(k == WALK, np.hypot(*np.mgrid[-5:6, -5:6]) <= 5.2); used = np.zeros_like(lots); own = [i for i in IT if i[7].get('block') not in ('wear', 'sidewalks')]
    def mark(x, y):
        a, b = int((y - CORE[1]) * 2), int((x - CORE[0]) * 2)
        if 0 <= a < used.shape[0] and 0 <= b < used.shape[1]: used[a, b] = True
    for i in own: mark(i[1], i[2])
    for i in IT:
        if i[0] in ('manhole', 'drain', 'handhole') or i[7].get('front'): mark(i[1], i[2])
    for f in FL:
        if f.get('b') in ('wear',) or f['m'] in ('joint', 'brick_joint') or f.get('curb') or f.get('b') == 'sidewalks' and not (f.get('crosswalk') or f.get('band') or f['m'].startswith('brick') or f.get('apron')): continue
        p = f['p']; [mark(p[a] + (p[a + 2] - p[a]) * t, p[a + 1] + (p[a + 3] - p[a + 1]) * t) for a in range(0, len(p) - 2, 2) for t in (0, .5, 1)]
    for b in BY: [mark(*turn(b['x'], b['y'], b['heading'], u, v)) for u in (-1, 0, 1) for v in (-2.4, -1.2, 0, 1.2, 2.4)]
    d = ND.distance_transform_edt(~used) / 2; e = lots & (d > 4.2); l, n = ND.label(e); L = []
    for i, s in enumerate(ND.find_objects(l), 1):
        a = (l[s] == i).sum() / 4
        if a > 25: L.append(f'{a:.0f} m2 around ({CORE[0] + (s[1].start + s[1].stop) / 4:.0f}, {CORE[1] + (s[0].start + s[0].stop) / 4:.0f})')          # 25 m2 more than 4.2 m from anything: a bare patch of well over 60 m2
    note['bare paved patches'] = L; pts = np.array([(i[1], i[2]) for i in own] + [(b['x'], b['y']) for b in BY] + [(d_['x'], d_['y']) for d_ in J['doors']]); L = []
    for B in LOCAL:
        if not (CORE[0] < B.x < CORE[2] and CORE[1] < B.y < CORE[3]) or B.poly.area < 45: continue
        (ax, ay), (bx, by) = B.front; L_ = math.hypot(bx - ax, by - ay); n0 = np.array([-(by - ay) / L_, (bx - ax) / L_]); mx, my = (ax + bx) / 2, (ay + by) / 2
        if B.poly.contains(Point(mx + n0[0] * .3, my + n0[1] * .3)): n0 = -n0
        ring = list(B.poly.exterior.coords); far = []
        for (ax, ay), (bx, by) in zip(ring, ring[1:]):
            q = math.hypot(bx - ax, by - ay)
            if q < 1: continue
            n1 = np.array([-(by - ay) / q, (bx - ax) / q])
            if B.poly.contains(Point((ax + bx) / 2 + n1[0] * .2, (ay + by) / 2 + n1[1] * .2)): n1 = -n1
            if n1 @ n0 < -.7:
                for t in np.arange(.5, q, 1): p = (ax + (bx - ax) * t / q + n1[0] * 1.5, ay + (by - ay) * t / q + n1[1] * 1.5); far.append(p)
        if len(far) < 6: continue
        h = np.array(far); o = [LOCAL[q].id for p in far for q in BTREE.query(Point(p)) if LOCAL[q].poly.contains(Point(p))]
        if len(o) > len(far) * .5: continue
        dd = np.sqrt(((h[:, None] - pts[None]) ** 2).sum(2)).min(1)
        if (dd < 4.5).mean() < .35: L.append(f'{B.id} at ({B.x:.0f}, {B.y:.0f}), {len(far)} m, {(dd < 4.5).mean():.0%} dressed')
    note['bare building backs'] = L
if __name__ == '__main__':
    for f in (files, buildings, overlaps, seats, doors, walks, drives, triangles, empty, bays):
        t = time.time(); f(); '--time' in sys.argv and print(f'  {f.__name__} {time.time() - t:.1f} s')
    full = '--list' in sys.argv
    print(f'{len(IT)} things ({len(SOL)} solid parts), {len(BY)} bays, {len(J["doors"])} doors, {len(FL)} flat shapes, {len(J["models"])} models')
    for k, v in note.items(): print(f'{k}: {len(v) if k.startswith("bare") else v[0]}'); k.startswith('bare') and [print('   ', a) for a in v]
    for k, v in bad.items(): print(f'FAIL {k}: {len(v)}'); [print('   ', a) for a in (v if full else v[:12])]
    print('ok' if not bad else f'{sum(map(len, bad.values()))} failures', f'({time.time() - T0:.0f} s)'); sys.exit(bool(bad))
