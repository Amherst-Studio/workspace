"""The edges: planted verges between lots and roads, sign bases, hedges, flagpoles, the retention basin and swales, wires behind the stores, the bike path, trees on the lawns, paint on the drives."""
from kit import *
MAIN_ = shapely.union_all([LineString(list(zip(r[3][::2], r[3][1::2]))).buffer(HALF[r[1]]) for r in ROADS if r[1] and len(r[3]) > 3])
def basin(P):
    P.begin('basin'); R = P.R; b = next(p for p in LAWN_ if p.contains(Point(-2855, 3907))); g = b.buffer(-5).buffer(-4).buffer(4); g = max(polys(g), key=lambda q: q.area); w = max(polys(g.buffer(-9).buffer(3)), key=lambda q: q.area)
    P.poly('mud', list(w.buffer(1.6).simplify(.3).exterior.coords)[:-1], .003); P.poly('puddle', list(w.simplify(.3).exterior.coords)[:-1], .006, pond=True)
    f = list(g.simplify(1.2).exterior.coords)
    for k, (p, q) in enumerate(zip(f, f[1:])): math.dist(p, q) > 1.6 and P.line('fence_link', *p, *q, swap={0: 'gate_link'} if k == 0 and False else None)
    for x, y, h in along(w.exterior, 1.7): R.random() < .8 and P.put('reeds', *turn(x, y, h + 90, 0, R.uniform(-1.6, 1.2)), h, turn_=60, scale=R.uniform(.8, 1.15), clear=False)
    for x, y, h in along(w.buffer(3.5).exterior, 3.4): P.put(R.choice(('grass_tuft', 'weeds_tall', 'boulder', 'grass_tuft', 'weeds_tall')), x, y, h, jit=1.4, turn_=90, clear=False)
    c = w.exterior.interpolate(4); o = heading(*w.centroid.coords[0], c.x, c.y); P.put('culvert', *turn(c.x, c.y, o, 0, 3.0), o + 180, clear=False); [P.put('boulder', *turn(c.x, c.y, o, u, 1.2 + .4 * abs(u)), o, turn_=80, clear=False, scale=.7) for u in (-1.6, -.5, .7, 1.7)]
    for x, y, h in along(b.buffer(-2.2).exterior, 11): P.tree(*R.choice((('red_maple_1', .6), ('paper_birch_1', .75), ('white_pine_1', .5))), x, y)
    for _ in range(9): P.put('goose', R.uniform(*w.bounds[::2]), R.uniform(w.bounds[3] + 2, w.bounds[3] + 9), R.uniform(0, 360), clear=False)
def drives(P):
    """Yellow middle line, stop bar and arrows where a private drive meets a public road."""
    P.begin('drive mouths'); n = 0; seen = []
    for r in ROADS:
        if r[1] or len(r[3]) < 4: continue
        c = list(zip(r[3][::2], r[3][1::2]))
        for c_ in (c, c[::-1]):
            l = LineString(c_); e = l.intersection(MAIN_)
            if e.is_empty or l.length < 16 or MAIN_.distance(Point(c_[0])) > .5: continue
            s = max(l.project(Point(q)) for g in lines(e) or [l] for q in (g.coords[0], g.coords[-1]) if l.project(Point(q)) < 22) if any(l.project(Point(q)) < 22 for g in lines(e) or [l] for q in (g.coords[0], g.coords[-1])) else 0; at = lambda t: (lambda a, b, p: (p.x, p.y, heading(a.x, a.y, b.x, b.y)))(l.interpolate(max(0, t - .5)), l.interpolate(t + .5), l.interpolate(t))
            if l.length < s + 14: continue
            x, y, h = at(s + 1.2)
            if not (CORE[0] + 6 < x < CORE[2] - 6 and CORE[1] + 6 < y < CORE[3] - 6) or any(math.dist((x, y), q) < 9 for q in seen): continue
            seen.append((x, y)); L = min(l.length - 2, s + 24); pts = [at(t) for t in np.arange(s + 1.2, L, 2)]
            for u in (-.09, .09): P.strip('paint_yellow', [turn(a, b, k, u, 0) for a, b, k in pts], .1, .0042, wear=.35)
            P.symbol('stop_bar', *turn(x, y, h + 180, 1.42, 0), h + 180, 2.4, wear=.3)
            for t, m in ((s + 6, 'arrow_left' if n % 2 else 'arrow_right'), (s + 15, 'arrow')):
                if t < L - 1: a, b, k = at(t); P.symbol(m, *turn(a, b, k + 180, 1.42, 0), k + 180, 1.0, wear=.35)
            any(P.put('sign_stop', *turn(x, y, h + 180, 2.85 + u, -v), h, clear=False) for u in (.9, 1.4, 2.) for v in (.6, 1.6, 2.6)); n += 1
    print('drive mouths', n); return seen
def signs(P, mouths):
    """Plain sign bases at the main ways in, with mums and stones at the foot."""
    P.begin('sign bases'); R = P.R; got = []
    for x, y in sorted(mouths, key=lambda q: min(math.dist(q, k) for k in ((-2690, 3404), (-2960, 3780), (-3140, 3700), (-2975, 3850), (-2950, 3430), (-3330, 3830)))):
        if len(got) > 7 or any(math.dist((x, y), q) < 70 for q in got): continue
        for h in range(0, 360, 20):
            p = turn(x, y, h, 0, 9)
            if on_lawn(Point(p).buffer(2.4)) and MAIN_.distance(Point(p)) > 2:
                m = min((LineString(list(zip(r[3][::2], r[3][1::2]))) for r in ROADS if r[1] and len(r[3]) > 3), key=lambda l: l.distance(Point(p))); s = m.project(Point(p)); a, b = m.interpolate(max(0, s - 2)), m.interpolate(s + 2); o = heading(a.x, a.y, b.x, b.y)
                if P.put('pylon_blank', *p, o, clear=False):
                    got.append((x, y)); [P.put(q, *turn(*p, o, u, v), o + t, clear=False) for q, u, v, t in (('mums', -.9, 1.1, 0), ('mums', .9, 1.1, 0), ('mums', 0, -1.1, 180), ('juniper', -2.8, 0, 90), ('juniper', 2.8, 0, 90), ('boulder', -2.2, 1.4, 30))]; break
    print('sign bases', len(got))
def lawns(P):
    """Trees in loose rows along the roads and in clumps on the wide lawns, shrubs along the fronts of small buildings, tufts and stones where nobody mows."""
    P.begin('lawns'); R = P.R; near = shapely.union_all([L['g'] for L in LOTS.values()]).buffer(45)
    for q in LAWN_:
        if q.area < 60: continue
        z = q.buffer(-2.6)
        for m in polys(z):
            if m.area < 4: continue
            pick = R.sample([t for t in TREES if t[0] != 'red_oak_1'], 2)
            for x, y, h in along(m.exterior, 10.5, R.uniform(0, 8)):
                if near.contains(Point(x, y)) and R.random() < .72: P.tree(*(lambda t: (t[0], x + R.uniform(-1, 1), y + R.uniform(-1, 1), t[1] * R.uniform(.85, 1.25)))(R.choice(pick)), gap=6.5)
        for m in polys(q.buffer(-12)):                                          # a wide lawn or field: clumps, more pines and oaks away from the stores
            b = m.bounds
            for _ in range(int(m.area / 520)):
                x, y = R.uniform(b[0], b[2]), R.uniform(b[1], b[3])
                if not m.contains(Point(x, y)): continue
                for _ in range(R.choice((1, 2, 3, 5))): P.tree(*(lambda t: (t[0], x + R.gauss(0, 6), y + R.gauss(0, 6), t[1] * R.uniform(.9, 1.4)))(R.choice([('white_pine_1', .7), ('red_oak_1', .6), ('red_maple_1', .75), ('hemlock_1', .7), ('sugar_maple_1', .6), ('paper_birch_1', .8)])), gap=5)
                for _ in range(3): P.put(R.choice(('grass_tuft', 'weeds_tall', 'boulder', 'grass_tuft')), x + R.gauss(0, 5), y + R.gauss(0, 5), R.uniform(0, 360), clear=False, scale=R.uniform(.7, 1.1))
    from fill import side_walls, Along
    for B in LOCAL:                                                             # foundation planting
        if not near.contains(Point(B.x, B.y)): continue
        for w in side_walls(B, 3):
            A = Along(P, B, w); S = R.sample(('shrub_evergreen_1', 'shrub_rhododendron_1', 'shrub_hydrangea_1', 'shrub_burning_bush_1', 'shrub_bare_1'), 2)
            for t in np.arange(.9, w[5] - .5, 1.7):
                if int(kind(*A.at(t, 1.6 if B.protected else 1.0))) == OPEN and R.random() < .75: P.shrub(R.choice(S), *A.at(t + R.uniform(-.2, .2), 1.62 if B.protected else .95), None, R.uniform(.35, .48) if B.protected else R.uniform(.5, .8))
def flags(P):
    P.begin('flagpoles')
    for i in (901412, 901026, 901435, 901621, 901591, 901746):
        B = B_(i); (ax, ay), (bx, by) = B.front; c = Point((ax + bx) / 2, (ay + by) / 2)
        for d in range(4, 26, 2):
            if any(on_lawn(Point(p := turn(c.x, c.y, h, 0, d)).buffer(1.2)) and P.put('flagpole', *p, h, clear=False) for h in range(0, 360, 30)): break
def wires(P):
    """A pole line along the outer side of the service lanes."""
    P.begin('pole line')
    for i, w in (('Mountain Farms service yard', 5.5), ('Hampshire Mall service yard', 7)):
        g = LOTS[i]['g']; s = [r for r in ROADS if not r[1] and len(r[3]) > 3 and LineString(list(zip(r[3][::2], r[3][1::2]))).distance(g) < 4]; m = shapely.line_merge(shapely.union_all([LineString(list(zip(r[3][::2], r[3][1::2]))) for r in s])); B = B_(FARMS if 'Farms' in i else MALL); last = None
        for l in sorted(lines(m), key=lambda l: -l.length)[:1]:
            for x, y, h in along(l, 34, 6):
                a, b = turn(x, y, h + 90, 0, w), turn(x, y, h - 90, 0, w); p = a if B.poly.distance(Point(a)) > B.poly.distance(Point(b)) else b
                q = next((r for e in (0, 2, -2, 4, -4, 7, -7) if on_lawn(Point(c := turn(*p, h, 0, e)).buffer(.5)) and (r := P.pole(*c, h, clear=False))), None); P.span(last, q); last = q
def path(P):
    P.begin('bike path'); R = P.R; l = LineString([(-2991, 4083.4), (-2591, 3961.2)]); P.strip('paint_yellow', list(l.coords), .1, .0042, wear=.45, dash=[3, 9])
    for k, (x, y, h) in enumerate(along(l, 38, 14)): P.put(('bench_walk', 'sign_way', 'picnic_table', 'bench_slab', 'bin_twin')[k % 5], *turn(x, y, h + 90, 0, 2.9), h - 90, clear=False)
    for x, y, h in along(l, 6.5, 3): s = R.choice((-1, 1)); P.put(R.choice(('grass_tuft', 'weeds_tall', 'boulder', 'grass_tuft')), *turn(x, y, h + 90 * s, 0, R.uniform(2.4, 4)), h, turn_=90, clear=False, scale=R.uniform(.7, 1.1))
    for x, y, h in along(l, 13, 6):
        for s in (-1, 1): R.random() < .75 and P.tree(*(lambda t: (t[0], *turn(x, y, h + 90 * s, 0, R.uniform(4.5, 8)), t[1]))(R.choice([('red_maple_1', .8), ('red_oak_1', .6), ('paper_birch_1', .8), ('sugar_maple_1', .6)])))
    for x, y in ((-2988, 4082.5), (-2594, 3962)): P.put('bollard_pipe', x, y, 0, clear=False)
def run(P):
    basin(P); m = drives(P); signs(P, m); flags(P); wires(P); path(P); lawns(P)
