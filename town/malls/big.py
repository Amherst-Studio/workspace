"""The great lots: double rows of bays that run towards the stores, end islands, lamps, cart corrals, accessible bays by the doors, crossings, arrows, stop bars; and the planted rim round them."""
from kit import *
BAY, DEEP, SPINE, AISLE = 2.75, 5.2, .7, 7.2; MOD = 2 * DEEP + SPINE + AISLE; HB = DEEP + SPINE / 2
def runs(g, th, v, u0, u1, cx, cy, need=17.):
    """Stretches of the spine at v where a double row lies wholly inside g."""
    U = np.arange(u0, u1, .25); ok = np.ones(len(U), bool); f, r = vec(th), vec(th + 90)
    for w in (-HB - .1, -HB / 2, 0, HB / 2, HB + .1): ok &= shapely.contains_xy(g, cx + f[0] * U + r[0] * (v + w), cy + f[1] * U + r[1] * (v + w))
    d = np.flatnonzero(np.diff(np.concatenate([[0], ok.astype(np.int8), [0]]))); return [(U[a], U[b - 1]) for a, b in zip(d[::2], d[1::2]) if U[b - 1] - U[a] > need]
def big(P, name, full=.9, reserve=(), carts=True, letter='A'):
    L = LOTS[name]; g = L['g']; th = L['rows']; P.begin(name); R = P.R; c = g.centroid; cx, cy = c.x, c.y; P.area(name, 'parking'); D_ = [d for s in L['stores'] for d in DOORS if d['b'] == s and d['kind'] == 'door']
    rim = g.exterior if g.geom_type == 'Polygon' else shapely.union_all([p.exterior for p in polys(g)]); curbed = rim.difference(STB.buffer(.35)); openly = rim.intersection(STB.buffer(.35)); shut = shapely.union(shapely.union_all([LOCAL[q].poly for q in BTREE.query(g)]) , WLK.intersection(g.buffer(-.5))); ok = g.difference(shut.buffer(6.9)).difference(curbed.buffer(6.8)).difference(openly.buffer(1.1)).difference(shapely.union_all([r.buffer(6.5) for r in reserve]) if reserve else Polygon())
    shapely.prepare(ok); f, r = vec(th), vec(th + 90); q = np.array([c for p in polys(g) for c in p.exterior.coords]); U = (q[:, 0] - cx) * f[0] + (q[:, 1] - cy) * f[1]; V = (q[:, 0] - cx) * r[0] + (q[:, 1] - cy) * r[1]
    at = lambda u, v: (cx + f[0] * u + r[0] * v, cy + f[1] * u + r[1] * v); off = max(np.arange(0, MOD, .5), key=lambda o: sum(b - a for v in np.arange(V.min() + o, V.max(), MOD) for a, b in runs(ok, th, v, U.min(), U.max(), cx, cy)))
    ends = []; S = []
    for v in np.arange(V.min() + off, V.max(), MOD):
        for a, b in runs(ok, th, v, U.min(), U.max(), cx, cy): S.append((v, a, b))
    main = [d for d in D_ if any(math.dist((d['x'], d['y']), at(*e)) < 60 for v, a, b in S for e in ((a, v), (b, v)))] or D_
    T = {}                                                                          # rows that get the accessible bays: the two ends nearest to each door
    lim = max(2, round(sum(b - a for v, a, b in S) * 2 / BAY / 45 / 2.2))                  # about one bay in twenty-five
    for d in [d for d in sorted(main, key=lambda d: -d['w'])]:
        for k in sorted([(math.dist((d['x'], d['y']), at((a if e else b), v)), n, e) for n, (v, a, b) in enumerate(S) for e in (0, 1)])[:2 if d['w'] > 5 else 1]:
            if k[0] < 75 and len(T) < lim: T[k[1:]] = 1
    dist = lambda x, y: min([math.dist((x, y), (d['x'], d['y'])) - 2 * d['w'] for d in D_] or [60]); reach_ = max([dist(*at((a + b) / 2, v)) for v, a, b in S] or [1]); count = 0
    for n, (v, a, b) in enumerate(S):
        E = 2.5; k = int((b - a - 2 * E) / BAY); pad = (b - a - k * BAY) / 2; u0 = a + pad; mid = set()                 # islands at both ends, and one bay in every thirteen or so
        if k > 17: m = round(k / 13); mid = {round((i + 1) * k / (m + 1)) for i in range(m)}
        for e, u in ((1, a + pad / 2), (0, b - pad / 2)): isle(P, *at(u, v), th, 2 * HB - .3, pad - .25, e == 0 and n % 3 == 0, R.random() < .7)
        for i in mid: isle(P, *at(u0 + (i + .5) * BAY, v), th, 2 * HB - .3, BAY - .35, False, True)
        for sd in (1, -1):
            idx = lambda i: i if sd > 0 else k - 1 - i; sp = {}; skip = {idx(i) for i in mid}
            for e in (0, 1):
                if (n, e) in T:
                    w = list(range(4)) if e else list(range(k - 1, k - 5, -1))
                    if k > 9: sp.update({idx(w[0]): 'accessible', idx(w[1]): 'aisle', idx(w[2]): 'accessible'})
            if carts and k > 7:
                for j in range(max(1, k // 15)):
                    i = idx(min(k - 2, max(4, round((j + .5) * k / max(1, k // 15)) + (2 if sd > 0 else -3))))
                    if i in skip or i in sp or i - 1 in sp or i + 1 in sp: continue
                    p = at(u0 + ((i if sd > 0 else k - 1 - i) + .5) * BAY, v + sd * (SPINE / 2 + DEEP / 2)); sp[i] = 'none'
                    if not P.put('cart_corral', *p, th + 90 * sd, clear=False): sp.pop(i)
            p0, p1 = at(u0, v + sd * SPINE / 2), at(u0 + k * BAY, v + sd * SPINE / 2); p0, p1 = (p0, p1) if sd > 0 else (p1, p0); m0 = len(P.bays); P.row(*p0, *p1, k, w=BAY, l=DEEP, special=sp, skip=skip, stops=False, wear=R.uniform(.25, .55), park=.5, lot=name)
            for q in P.bays[m0:]:
                z = dist(q['x'], q['y']); p = full * max(.02, min(1, 1.18 - (z / 100) ** 1.3)); q['car'] = R.random() < (p if q['kind'] == 'car' else p * .4); count += 1
            for i, t in sp.items():
                if t == 'accessible': P.put('sign_access', *at(u0 + ((i if sd > 0 else k - 1 - i) + .5) * BAY, v + sd * .06), th - 90 * sd + 180, clear=False, tight=-.3)
        m = max(1, round(k * BAY / 27)); used = [u0 + (i + .5) * BAY for i in mid]                                       # lamps on the spine
        for i in range(m): u = u0 + round((i + .5) * k / m) * BAY; P.put('lamp_lot_twin', *at(u, v), th + 90, clear=False, tight=0)
    # the aisles: arrows, stop bars where they meet the lane before the stores
    for v, a, b in S:
        for sd in (1, -1):
            w = v + sd * (HB + AISLE / 2)
            for u in np.arange(a + 9, b - 6, 34):
                if g.contains(Point(at(u, w))): P.symbol('arrow', *at(u, w + 1.75), th, .95, wear=R.uniform(.3, .65)); sd > 0 and P.symbol('arrow', *at(u + 11, w - 1.75), th + 180, .95, wear=R.uniform(.3, .65))
            if sd > 0:
                for u, h, s in ((b + 1.4, th, 1.75), (a - 1.4, th + 180, -1.75)):
                    p = at(u, w + s)
                    if STB.distance(Point(p)) < 3.5 and g.contains(Point(p)): P.symbol('stop_bar', *p, h, 3.0, wear=.35)
    # what no bay or aisle wants becomes planted ground
    gates = [LineString([turn(x, y, h, 0, 1), turn(x, y, h, 0, -11)]).buffer(4.6) for x, y, h, w in L['doors']]; rest = g.difference(shut.buffer(4)).difference(curbed.buffer(6.6)).difference(openly.buffer(6.2)).difference(shapely.union_all([Polygon([at(a - 1.2, v - HB), at(b + 1.2, v - HB), at(b + 1.2, v + HB), at(a - 1.2, v + HB)]).buffer(6.7) for v, a, b in S] + gates + [r.buffer(1) for r in reserve]))
    L['rest'] = [q for q in polys(rest.buffer(-1.3).buffer(1.3)) if q.area > 14]
    for q in L['rest']: garden(P, q.simplify(.15))
    print(f'{name}: {len(S)} double rows, {count} bays'); L['S'] = S; return S
def isle(P, x, y, th, w, l, sign, tree):
    """End or middle island of a double row: w across, l along the row."""
    R = P.R; q = rounded(x, y, th, w, l, 1.05); what = R.choice(('mulch', 'mulch', 'grass')); P.bed(q, what)
    for s in (-1, 1):
        a, b = turn(x, y, th, s * w * .27, 0); T, k = R.choice(TREES[:5]); tree and P.beds and lone(P, T, a, b, k * R.uniform(.85, 1.1))
    for s in (-.42, -.13, .13, .42):
        if what == 'mulch' and R.random() < .55: P.shrub(R.choice(('shrub_evergreen_1', 'shrub_burning_bush_1')), *turn(x, y, th, s * w, R.uniform(-.3, .3)), None, R.uniform(.38, .55)) if False else P.items.append(['juniper', *[round(t, 3) for t in turn(x, y, th, s * w, R.uniform(-.25, .25))], round((th + 90 + R.uniform(-15, 15)) % 360, 1), .05, round(min(1, l / 1.75) * R.uniform(.8, 1.), 3), R.randrange(1 << 20), dict(lie=True, block=P.block)])
    if sign: P.put('sign_stop', *turn(x, y, th, w * .5 - .55, 0), th + 180, clear=False, tight=-.95)
def garden(P, q):
    """A wide planted island of any shape: grass with a mulched middle, trees, shrubs, boulders, a lamp."""
    R = P.R; pts = [c for c in q.exterior.coords][:-1]; P.bed(pts, 'grass'); inner = q.buffer(-1.3); n = 0; b = q.bounds
    if inner.is_empty: return
    for m in polys(q.buffer(-1.6).simplify(.2)):
        if m.area > 6: P.poly('mulch', list(m.exterior.coords)[:-1], .06, raised=True)
    c = inner.representative_point(); P.put('lamp_lot_twin', c.x, c.y, R.uniform(0, 360), clear=False, tight=-.95); P.trunk.add(c.buffer(.3), 'lamp')
    for _ in range(int(q.area * 1.5)):
        x, y = R.uniform(b[0], b[2]), R.uniform(b[1], b[3])
        if not inner.contains(Point(x, y)): continue
        if R.random() < .35: T, k = R.choice(TREES); lone(P, T, x, y, k * R.uniform(.9, 1.2)) if not any(o.distance(Point(x, y)) < 6.5 for o, _ in P.trunk.items_near(Point(x, y), 7)) else None
        elif n < q.area / 7 and not any(o.distance(Point(x, y)) < 1.2 for o, _ in P.trunk.items_near(Point(x, y), 2)): n += 1; P.trunk.add(Point(x, y).buffer(.3), 'shrub'); P.shrubs.append([(k := R.choice(('shrub_burning_bush_1', 'shrub_evergreen_1', 'shrub_bare_1', 'shrub_hydrangea_1'))), round(x, 2), round(y, 2), round(R.uniform(0, 360), 1), round(FLORA[k]['height'] * R.uniform(.5, .8), 2), R.randrange(1 << 20)])
def rim(P, name, lamps=True, hedge=.35, trees=9.5):
    """The planted strip between a lot and its drives: curb, trees, stretches of hedge or juniper, lamps that look into the lot, dirt and broken edges, grit where the snow was heaped."""
    L = LOTS[name]; P.begin(name + ' rim'); R = P.R
    for p in polys(L['g']):
        E = [l for l in merged(p.exterior.intersection(LAWN.buffer(.12))) if l.length > 1.2]; ring = shapely.geometry.polygon.orient(p, 1).exterior; heaps = 0
        for l in E:
            P.curb([c for c in l.simplify(.03).coords], .12, .15, 'concrete_curb'); t = R.uniform(2, 5); lit = -99; kindly = R.random()
            for x, y, h in along(l, 1.6, 1.4):
                o = h + 90 if not p.contains(Point(turn(x, y, h + 90, 0, .4))) else h - 90; s = l.project(Point(x, y)); q = lambda d: turn(x, y, o, 0, d)
                if lamps and s - lit > 30 and s > 4: lit = s if P.put('lamp_lot', *q(.75), o + 180, clear=False) else lit; continue
                if s > t and P.tree(*(lambda z: (z[0], *q(1.7), z[1] * R.uniform(.85, 1.2)))(TREES[(zlib.crc32(name.encode()) + int(s // 60)) % len(TREES)]), gap=trees * .75): t = s + trees; continue
                if (math.sin(s / 13 + kindly * 9) > 1 - 2 * hedge) and l.length > 12: P.shrub('shrub_hedge_1', *q(1.15), h + 90, .62) if kindly < .5 else R.random() < .5 and P.put('juniper', *q(1.1), h + 90, clear=False, turn_=10)
                elif R.random() < .09: P.put(R.choice(('snow_stake', 'snow_stake', 'grass_tuft', 'boulder', 'weeds_tall')), *q(.55), o, clear=False, turn_=20)
                if R.random() < .16: P.blot(R.choice(('gravel', 'dirt', 'asphalt_old', 'gravel')), *turn(x, y, o, 0, -.35), R.uniform(.5, 1.4), .45, h + R.uniform(-8, 8))
        C = list(p.exterior.simplify(1.2).coords)[:-1]                              # corners: grit and stakes
        for a, b, c in zip(C[-1:] + C, C, C[1:] + C[:1]):
            if heaps < 3 and STB.distance(Point(b)) > 1.5 and 60 < abs((heading(*a, *b) - heading(*b, *c) + 180) % 360 - 180) < 125 and min(math.dist(a, b), math.dist(b, c)) > 12:
                w = ((a[0] - b[0]) / math.dist(a, b) + (c[0] - b[0]) / math.dist(b, c), (a[1] - b[1]) / math.dist(a, b) + (c[1] - b[1]) / math.dist(b, c)); w_ = math.hypot(*w); u = (b[0] + w[0] / w_ * 2.4, b[1] + w[1] / w_ * 2.4); h = heading(*b, *u)
                if p.contains(Point(u)): heaps += 1; P.put('grit_heap', *u, h, clear=False, turn_=15); P.blot('gravel', *u, 2.6, .7); P.blot('dirt', *u, 3.8, .7); [P.put('snow_stake', *turn(*b, h, s, -.5), h, clear=False) for s in (-2, 0, 2)]
def ways_in(P, name):
    """Stop bar, arrows and a stop sign at each way out; the sign stands in the verge."""
    L = LOTS[name]; P.begin(name + ' ways'); R = P.R
    for x, y, h, w in L['doors']:
        P.symbol('stop_bar', *turn(x, y, h, w * .25, -.6), h, w / 2 - .5, wear=R.uniform(.25, .5)); P.symbol(R.choice(('arrow_left', 'arrow_right', 'arrow')), *turn(x, y, h, w * .25, -4.2), h, .95, wear=.4); P.symbol('arrow', *turn(x, y, h, -w * .25, -4.2), h + 180, .95, wear=.4)
        P.strip('paint_yellow', [turn(x, y, h, 0, -.8), turn(x, y, h, 0, -7.5)], .12, .0042, wear=.35); any(P.put('sign_stop', *turn(x, y, h, w / 2 + e, -d), h + 180, clear=False) for e, d in ((1.7, 1.3), (2.2, 1.6), (2.7, 1.3)))
def crossing(P, d, wide=3.2, far=26):
    """Zebra from the walk before a door over the lane to the lot; yellow hatching on the walk's side, bollards at the curb."""
    h = d['h']; l = LineString([turn(d['x'], d['y'], h, 0, .3), turn(d['x'], d['y'], h, 0, far)]); s = lines(l.intersection(STB))
    if not s: return False
    s = max(s, key=lambda q: q.length); t0, t1 = sorted((l.project(Point(s.coords[0])), l.project(Point(s.coords[-1]))))
    if t1 - t0 > 11: return False
    n = int(wide / .9)
    P.begin('crossings')
    for i in range(n + 1): u = (i - n / 2) * .9; P.strip('paint_white', [turn(d['x'], d['y'], h, u, t0 + .35), turn(d['x'], d['y'], h, u, t1 + .1)], .42, .0045, wear=P.R.uniform(.25, .5), crosswalk=True)
    for sd in (-1, 1): P.symbol('stop_bar', *turn(d['x'], d['y'], h, sd * (wide / 2 + 1.5), t0 + .3 + (t1 - t0) * (.25 if sd > 0 else .75)), h + 90 * -sd, (t1 - t0) / 2 - .5, wear=.4)
    for u in (-wide / 2 - .3, wide / 2 + .3): P.put('bollard_pipe', *turn(d['x'], d['y'], h, u, t0 + .1), h, front=True)
    P.put('tactile', *turn(d['x'], d['y'], h, 0, t0 - .1), h, clear=False); return True
