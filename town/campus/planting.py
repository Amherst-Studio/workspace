"""Parts two to four: planting, lamps, benches and the rest. One set of rules, a character per part of campus, and places composed by hand."""
from paving import *
from collections import Counter
# ---- the parts of campus: (name, outline, character). The first outline that holds a point counts.
def poly(*p): return Polygon(p)
PARTS = [
 ('pond', poly((-1046, -72), (-850, -92), (-800, 90), (-790, 168), (-905, 186), (-975, 178), (-1003, 176), (-1030, 60))),
 ('honors', poly((-1398, 178), (-1262, 122), (-1238, 150), (-1172, 210), (-1166, 330), (-1290, 372), (-1352, 372))),
 ('isenberg', poly((-1012, 226), (-905, 200), (-760, 196), (-690, 290), (-690, 440), (-740, 460), (-1010, 460), (-1030, 330))),
 ('arts', poly((-1012, 176), (-790, 168), (-760, 196), (-905, 215), (-1012, 226))),
 ('library', poly((-1240, -62), (-1046, -72), (-1030, 60), (-1003, 176), (-1030, 330), (-1166, 330), (-1172, 210), (-1238, 100), (-1215, 0))),
 ('woods', WOOD),
 ('quad', poly((-1210, -330), (-1060, -470), (-960, -420), (-900, -330), (-850, -92), (-1046, -72), (-1240, -62), (-1130, -160), (-1215, -230))),
 ('works', poly((-1500, -560), (-1040, -560), (-1060, -470), (-1210, -330), (-1215, -230), (-1130, -160), (-1240, -62), (-1330, 0), (-1500, 0))),
 ('north', poly((-1040, -560), (-690, -560), (-706, -420), (-700, -330), (-668, -275), (-690, -150), (-850, -92), (-900, -330), (-960, -420), (-1060, -470))),
 ('hill', poly((-850, -92), (-690, -150), (-560, -165), (-560, 460), (-690, 440), (-690, 290), (-760, 196), (-790, 168), (-800, 90))),
 ('west', box(-1500, 0, -1170, 460))]
KEY = dict(
 # rows: trees along main walks; groves: palettes that grow together; lamp; bench; shrubs along walls: list of mixes
 pond=dict(rows=['elm_1'], groves=[('elm_1', 'red_oak_1'), ('sugar_maple_1', 'sugar_maple_2'), ('red_maple_1', 'paper_birch_1'), ('white_pine_1', 'red_oak_1')], lamp='lamp_path', bench='bench_slab', beds=['rhodo'], dense=.2, old=1.1),
 library=dict(rows=['red_maple_1', 'elm_1'], groves=[('sugar_maple_2', 'red_oak_1'), ('elm_1', 'elm_1'), ('white_pine_1', 'hemlock_1')], lamp='lamp_disc', bench='bench_walk', beds=['formal', 'grass', 'yew'], dense=.24, old=1.0),
 arts=dict(rows=['paper_birch_1'], groves=[('paper_birch_1', 'paper_birch_1')], lamp='lamp_disc', bench='bench_slab', beds=['grass'], dense=.25, old=.85),
 isenberg=dict(rows=['red_maple_1', 'paper_birch_1'], groves=[('red_maple_1', 'red_maple_1'), ('paper_birch_1', 'paper_birch_1'), ('elm_1', 'sugar_maple_1')], lamp='lamp_disc', bench='bench_walk', beds=['grass', 'formal', 'mums'], dense=.25, old=.88),
 honors=dict(rows=['paper_birch_1', 'red_maple_1'], groves=[('paper_birch_1', 'paper_birch_1'), ('red_maple_1', 'sugar_maple_1'), ('hemlock_1', 'paper_birch_1')], lamp='lamp_disc', bench='bench_walk', beds=['court', 'hydrangea', 'grass'], dense=.3, old=.68),
 quad=dict(rows=['sugar_maple_2', 'red_oak_1'], groves=[('red_oak_1', 'sugar_maple_2'), ('elm_1', 'sugar_maple_1'), ('white_pine_1', 'white_pine_1')], lamp='lamp_path', bench='bench_walk', beds=['yew', 'burning', 'hedge'], dense=.27, old=1.05),
 works=dict(rows=['red_maple_1'], groves=[('red_maple_1', 'red_oak_1'), ('white_pine_1', 'hemlock_1')], lamp='lamp_disc', bench='bench_walk', beds=['plain', 'yew'], dense=.2, old=.9),
 north=dict(rows=['sugar_maple_1', 'red_maple_1'], groves=[('sugar_maple_1', 'red_oak_1'), ('hemlock_1', 'white_pine_1'), ('red_maple_1', 'paper_birch_1')], lamp='lamp_path', bench='bench_walk', beds=['rhodo', 'burning', 'yew'], dense=.32, old=1.0),
 woods=dict(rows=[], groves=[('red_oak_1', 'sugar_maple_2'), ('white_pine_1', 'hemlock_1'), ('red_oak_1', 'paper_birch_1')], lamp=None, bench=None, beds=['rhodo'], dense=.95, old=1.05),
 hill=dict(rows=['sugar_maple_1', 'red_oak_1'], groves=[('sugar_maple_1', 'red_oak_1'), ('white_pine_1', 'hemlock_1'), ('elm_1', 'red_maple_1')], lamp='lamp_path', bench='bench_walk', beds=['rhodo', 'hydrangea', 'yew'], dense=.34, old=1.0),
 west=dict(rows=['red_maple_1', 'elm_1'], groves=[('red_maple_1', 'red_oak_1'), ('white_pine_1', 'white_pine_1')], lamp='lamp_disc', bench='bench_walk', beds=['plain', 'yew', 'grass'], dense=.25, old=.9))
def part(x, y):
    p = Point(x, y)
    for n, g in PARTS:
        if g.contains(p): return n
    return min(PARTS, key=lambda q: q[1].distance(p))[0]
OPENLAWN = [('the pond lawn, east side', poly((-893, -20), (-860, -20), (-836, 80), (-880, 92))), ('the pond lawn, west side', poly((-1022, 0), (-1000, -5), (-1010, 60), (-1022, 70))), ('the Haigis lawn', poly((-912, 330), (-893, 330), (-874, 392), (-900, 400))), ('the recreation field', poly((-1222, 340), (-1140, 316), (-1132, 420), (-1190, 440))), ('the playing fields west of the avenue', poly((-1500, 285), (-1412, 285), (-1378, 460), (-1500, 460)))]
LIGHT = dict(works=26, woods=0, west=24)                                                                              # metres between lamps where it is not 20
def clean(g, r=.35): return g.buffer(-r).buffer(r)
def chainline(c): return LineString([N.p[n] for n in c])
def edge(c): return N.e.get((c[0], c[1])) or N.e.get((c[1], c[0]))
def at(l, k):
    q = l.interpolate(k); a, b = l.interpolate(max(0, k - .8)), l.interpolate(min(l.length, k + .8)); return q.x, q.y, heading(a.x, a.y, b.x, b.y)
# ---- entrances
def entrances(P):
    """At a main door: bins and a rack beside it, a sign where the walk leaves, bollards where a drive comes close, pots or shrubs either side."""
    P.begin('entrances'); seen = {}
    for d in sorted(N.doors, key=lambda d: (-d['main'], d['b'], -d['w'])):
        if not d['main']: continue
        k = seen.get(d['b'], 0); seen[d['b']] = k + 1; x, y, h, w = d['x'], d['y'], d['h'], d['w']; pt = part(x, y); B = BUILD.get(d['b'])
        if pt == 'woods' or B is None or B.poly.area < 140: continue
        side = 1 if P.R.random() < .5 else -1
        for s in (side, -side):                                                                                       # bin, 2 m out, beside the pad
            if any(P.put('bin_twin', *turn(x, y, h, s * (w / 2 + 1.5 + u), v), h, onwalk=True) for v in (2.3, 3.2, 1.4) for u in (0, .8, 1.8)): break
        if k < 3:
            m = 'rack_hoops'; ok = False
            for s in (-side, side):
                for u in (3.6, 5.2, 7.5, 10):
                    for v in (2.6, 3.8, 5.4):
                        c = turn(x, y, h, s * (w / 2 + u), v); g = Polygon([turn(*c, h, a, b) for a, b in ((-2.0, -1.2), (2.0, -1.2), (2.0, 1.3), (-2.0, 1.3))])
                        if NR['foot'].area(g) < .8 and P.put(m, *c, h): ok = True; P.shape('concrete', g.difference(FOOT.intersection(g.buffer(3))), .028); P.zone.add(g, 'a bicycle rack'); n = P.R.choice((0, 1, 2, 3, 4)) if pt != 'honors' else P.R.randint(2, 5); [P.put('bicycle', *turn(*c, h, (i - 2) * .7 + .18, P.R.uniform(-.1, .1)), h + 90 + P.R.uniform(-5, 5), clear=False, free=True) for i in P.R.sample(range(5), n)]; break
                    if ok: break
                if ok: break
        if k == 0 and B.poly.area > 350:
            for s in (side, -side):
                if any(P.put('sign_hall', *turn(x, y, h, s * (w / 2 + 2.4 + u), v), h) for v in (6.5, 8.5, 4.6) for u in (0, 1.6, 3.4)): break
        if NR['car'].dist(Point(turn(x, y, h, 0, 3))) < 5:
            q = turn(x, y, h, 0, max(1.6, B.poly.distance(CAR.intersection(Point(x, y).buffer(12))) - .8)); [P.put('bollard_pipe', *turn(*q, h, i * 1.95, 0), h, onwalk=True, clear=False) for i in (-1.5, -.5, .5, 1.5)]
        if k < 2 and pt in ('library', 'isenberg', 'arts', 'honors') and not B.protected: [P.put('game/planter', *turn(x, y, h, s * (w / 2 + .75), .9), h, onwalk=True, clear=False) for s in (-1, 1)]
# ---- lamps
def walls(P):
    """Low granite walls on the uphill side of a walk where the lawn rises more than half a metre within two metres."""
    P.begin('walls'); n = 0; L = 2.0
    for c in N.chains():
        e = N.e.get((c[0], c[1])) or N.e.get((c[1], c[0])); l = LineString([N.p[v] for v in c])
        if e['cls'] == 'trail' or l.length < 9: continue
        for s_ in (-1, 1):
            run = []
            for i in range(int(l.length / L)):
                a, b = l.interpolate(i * L), l.interpolate((i + 1) * L); h = heading(a.x, a.y, b.x, b.y); m = ((a.x + b.x) / 2, (a.y + b.y) / 2); w = WIDE[e['cls']] / 2
                p, q = turn(*m, h + 90 * s_, 0, w + .45), turn(*m, h + 90 * s_, 0, w + 2.4); up = ground(*q) - ground(*p); along = abs(ground(b.x, b.y) - ground(a.x, a.y))
                if .5 < up < 1.6 and along < .22: run.append((p, h + 90 * s_ + 180))
                else:
                    if len(run) >= 3: n += sum(bool(P.put('wall_low', *p_, h_, 0, tight=-.1)) for p_, h_ in run)
                    run = []
            if len(run) >= 3: n += sum(bool(P.put('wall_low', *p_, h_, 0, tight=-.1)) for p_, h_ in run)
    print('low walls', n)
def lamps(P):
    """Walks: a lamp every 20 m or so on one side, always the same side of a walk, one at each meeting of large walks."""
    P.begin('lamps'); done = Grid(); A = N.adj(); n = 0
    def ok(x, y, gap): return not any(q.distance(Point(x, y)) < gap for q, _ in done.near(Point(x, y), gap))
    def lamp(m, x, y, h, gap):
        nonlocal n
        if not ok(x, y, gap) or not P.put(m, x, y, h): return False
        done.add(Point(x, y)); n += 1; return True
    for c in sorted(N.chains(), key=lambda c: (-WIDE[edge(c)['cls']], -chainline(c).length)):
        l = chainline(c); e = edge(c); w = WIDE[e['cls']]
        if l.length < 9 or e['cls'] == 'trail': continue
        x, y, h = at(l, l.length / 2); pt = part(x, y); m = KEY[pt]['lamp']; step = LIGHT.get(pt, 20)
        if not m or not step: continue
        k = max(1, round(l.length / step)); side = 1 if zlib.crc32(repr(c).encode()) % 2 else -1
        for i in range(k):
            v = (i + .5) * l.length / k
            for dv, s in ((0, side), (1.4, side), (-1.4, side), (3, side), (-3, side), (0, -side), (2, -side), (-2, -side)):
                x, y, h = at(l, min(l.length - 1, max(1, v + dv)))
                if lamp(m, *turn(x, y, h, s * (w / 2 + .55), 0), h - 90 * s, 11.5): break
    for p in P.lots:                                                                                                  # lots: tall lamps on the edge, looking in
        r = p.exterior; k = max(2, round(r.length / 38))
        for i in range(k):
            for dv in (0, 2, -2, 4, -4, 7):
                q = r.interpolate((i * r.length / k + dv) % r.length); a = r.interpolate((i * r.length / k + dv + .5) % r.length); h = heading(q.x, q.y, a.x, a.y) + 90; h = h if p.contains(Point(turn(q.x, q.y, h, 0, 1))) else h + 180
                if lamp('lamp_lot', *turn(q.x, q.y, h, 0, -.8), h, 17): break
    print('lamps', n)
# ---- rows of trees along the main walks and streets
def rows(P):
    P.begin('rows'); n = 0
    for c in sorted(N.chains(), key=lambda c: (-WIDE[edge(c)['cls']], -chainline(c).length)):
        l = chainline(c); e = edge(c); w = WIDE[e['cls']]; x, y, h = at(l, l.length / 2); pt = part(x, y); K = KEY[pt]
        if w < 2.9 or l.length < 24 or not K['rows'] or pt == 'pond' and e['mat'] == 'asphalt': continue
        t = K['rows'][zlib.crc32(repr(c).encode()) % len(K['rows'])]; step = 8.5 if t != 'paper_birch_1' else 6.2; k = int((l.length - 6) / step); both_ = w > 4 or l.length > 60; out = 2.3 if w > 4 else 2.0
        for s in ((1, -1) if both_ else (1 if zlib.crc32(repr(c).encode()) % 3 else -1,)):
            miss = 0
            for i in range(k + 1):
                v = 3 + (l.length - 6) * i / max(1, k); x, y, h = at(l, v); r = P.R.random()
                if r < .07: continue                                                                                   # one that died and was not replaced yet
                young = r > .92; s_ = P.R.uniform(.9, 1.06) * K['old'] if not young else P.R.uniform(.42, .5); ok = P.tree(t, *turn(x, y, h, s * (w / 2 + out + P.R.uniform(-.12, .12)), P.R.uniform(-.3, .3)), s_, force_gap=min(5.6, step * .8), walk=1.1); n += ok
                if ok and young and max(abs(ground(P.trees[-1][1] + a, P.trees[-1][2] + b) - ground(*P.trees[-1][1:3])) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) < .13: P.items.append(['stakes', *P.trees[-1][1:3], round(h % 360, 1), 0, 1.0, 1, dict(block='rows')])
    print('trees in rows', n)
def noise2(seed, scale):
    R = np.random.default_rng(seed); a = R.random((64, 64)); return lambda x, y: float(ND.map_coordinates(a, [[(y - Y0) / scale % 60], [(x - X0) / scale % 60]], order=3)[0])
CL, SP, OLD = noise2(5, 27.), noise2(6, 46.), noise2(7, 33.)
def groves(P):
    """Trees on the lawns stand in groups that share a kind and an age, with clearings between: a slow noise says where the groups are, a slower one of which kind."""
    P.begin('groves'); g = unary_union([o for _, o in OPENLAWN]); R = P.R; pts = []; n = 0; op = np.argwhere(ND.binary_erosion(~raster(unary_union([CAR, FOOT, BUILT, POND]).buffer(1.2)), iterations=1)); R.shuffle(op := op.tolist()) if False else None
    rng = np.random.default_rng(8); rng.shuffle(op)
    for j, i in op[:240000]:
        x, y = X0 + (i + rng.random()) / 2, Y0 + (j + rng.random()) / 2; pt = part(x, y) if rng.random() < .25 else None
        if not pt: continue
        K = KEY[pt]; c = CL(x, y)
        if c < {'woods': .3}.get(pt, .7 - K['dense'] * .42) or g.contains(Point(x, y)): continue
        a, b = K['groves'][int(SP(x, y) * 2.6 * len(K['groves'])) % len(K['groves'])]; t = a if rng.random() < .78 else b; age = min(1.15, max(.45, K['old'] * (.78 + .42 * OLD(x, y)) * rng.uniform(.88, 1.1))); age = age if rng.random() > .08 else age * .55
        n += P.tree(t, x, y, age, walk=1.6)
    print('trees in groups', n)
# ---- beds along the walls
MIX = {  # back row, middle, front, edge: (name, step, scale) ; None = mulch
 'formal': [('shrub_hedge_1', 2.0, .8), None, ('cover_low', 1.25, 1.)], 'yew': [('shrub_evergreen_1', 1.55, 1.1), None, ('cover_low', 1.9, .95)], 'hedge': [('shrub_hedge_1', 2.0, 1.), None, None],
 'rhodo': [('shrub_rhododendron_1', 2.0, .85), None, ('cover_low', 1.7, 1.)], 'grass': [('grass_tuft', 1.05, 1.1), ('grass_tuft', 1.25, .85), ('cover_low', 2.1, .9)], 'hydrangea': [('shrub_hydrangea_1', 1.35, 1.05), None, ('cover_low', 1.6, .9)],
 'burning': [('shrub_burning_bush_1', 2.3, .75), None, ('shrub_evergreen_1', 2.1, .7)], 'court': [('shrub_evergreen_1', 1.7, .95), ('grass_tuft', 1.5, .8), ('mums', 2.4, 1.)], 'mums': [('shrub_evergreen_1', 1.6, .9), None, ('mums', 1.7, 1.)], 'plain': [('shrub_evergreen_1', 2.0, 1.), None, None]}
def beds(P):
    """A planted strip along the walls that look onto grass, broken at doors and drives, with one planting a side and accents at its ends."""
    P.begin('beds'); P.beds = []; cut = unary_union([CAR.buffer(.5), FOOT.buffer(.12), POND.buffer(2)]); zn = unary_union([z for z, _ in P.zone.items]); area = 0; st = Near(cut); zt = Near(zn)
    for B in ALL:
        pt = part(B.x, B.y); K = KEY[pt]
        if B.poly.area < 140 or not AREA.contains(B.poly.centroid): continue
        ring = B.poly.simplify(.35).exterior; C = list(ring.coords); C = C if ring.is_ccw else C[::-1]; L = K['beds']; start = zlib.crc32(B.id.encode()); others = unary_union([ALL[i].poly for i in BTREE.query(B.poly.buffer(9)) if ALL[i] is not B]); i = 0
        for (ax, ay), (bx, by) in zip(C, C[1:]):
            q = math.dist((ax, ay), (bx, by))
            if q < 5: continue
            h = heading(ax, ay, bx, by) + 90; h = h if not B.poly.contains(Point(turn((ax + bx) / 2, (ay + by) / 2, h, 0, .4))) else h + 180; deep = 2.1 if q > 12 else 1.7; off = 1.25 if B.protected else .0; i += 1; mix = L[(start + i // 3) % len(L)]
            if B.protected: deep = 1.6; mix = 'low'
            sg = 1 if math.dist(turn(ax, ay, h, 1, 0), (bx, by)) < q else -1; F = lambda u, v: turn(ax, ay, h, sg * u, v); g = Polygon([F(.25, off), F(q - .25, off), F(q - .25, off + deep), F(.25, off + deep)]).difference(others.buffer(.4)).difference(B.poly.buffer(.0))
            thin = 1 + min(1., max(0., (P.load((ax + bx) / 2, (ay + by) / 2) - 50000) / 55000)) * .9
            for t in (st, zt): g = g.difference(unary_union([t.p[k] for k in t.t.query(g)]))
            if B.protected and any(f.intersects(g) for f in FRONTS): g = g.difference(unary_union(FRONTS))
            b = g.bounds
            if g.is_empty: continue
            X_, Y_ = np.arange(b[0], b[2] + .25, .25), np.arange(b[1], b[3] + .25, .25); blk = [box(x - .22, y - .22, x + .22, y + .22) for x in X_ for y in Y_ if MODEL[min(MODEL.shape[0] - 1, int((y - Y0) * R4)), min(MODEL.shape[1] - 1, int((x - X0) * R4))]]
            if blk: g = g.difference(unary_union(blk).buffer(.25))
            for p in parts(g.buffer(-.45).buffer(.45, quad_segs=5)):
                if p.area < 3.2: continue
                P.beds.append(p); area += p.area; P.shape('mulch', p, .04, raised=True, bed=True); wall = B.poly.exterior.buffer(.3); p = p.simplify(.12); lim = unary_union([wall, FOOT.intersection(p.buffer(1)).buffer(.16)])
                for v in parts(merged(LineString(p.exterior.coords).difference(lim)), 'LineString'):
                    if v.length > .6: P.curb(list(v.simplify(.03).coords), .075, .07, 'concrete_curb')
                if mix == 'low': rows_ = [(('cover_low', 1.3, 1.), off + .8)]
                else: a, m, f = MIX[mix]; rows_ = [(a, .95), (m, 1.45), (f, deep - .45)]
                for r_, v in rows_:
                    if not r_: continue
                    n_, step, k = r_; step = step if n_ == 'shrub_hedge_1' else step * thin; k_ = max(1, int((q - 1.4) / step)); line = [(.7 + (q - 1.4) * (j + .5) / k_, v) for j in range(k_)]
                    for j, (u, v) in enumerate(line):
                        x, y = F(u + (P.R.uniform(-.12, .12) if n_ != 'shrub_hedge_1' else 0), v + (P.R.uniform(-.1, .1) if n_ != 'shrub_hedge_1' else 0)); c = Point(x, y)
                        if not p.contains(c) or p.exterior.distance(c) < .3: continue
                        if n_[:5] == 'shrub':
                            if P.R.random() < .05 and n_ != 'shrub_hedge_1': continue
                            P.shrub(n_, x, y, h + 180 * (j % 2) if n_ == 'shrub_hedge_1' else None, k * (P.R.uniform(.88, 1.1) if n_ != 'shrub_hedge_1' else 1))
                        else: P.put(n_, x, y, P.R.uniform(0, 360) if n_ != 'mums' else h + P.R.uniform(-8, 8), .03, round(k * P.R.uniform(.88, 1.1), 2), clear=False)
                if p.area > 9 and mix not in ('low', 'formal', 'hedge') and q > 9:                                    # an accent at one end
                    for u in ((1.2, q - 1.2) if P.R.random() < .4 else (P.R.choice((1.2, q - 1.2)),)): x, y = F(u, deep * .5); p.contains(Point(x, y)) and P.shrub('shrub_burning_bush_1' if mix in ('yew', 'plain', 'rhodo') else 'shrub_hydrangea_1', x, y, None, P.R.uniform(.7, .9))
    print('beds', len(P.beds), round(area), 'm2')
# ---- seats, bins, phones, boards along the walks
def seats(P):
    P.begin('seats'); A = N.adj(); ch = sorted(N.chains(), key=lambda c: (-WIDE[edge(c)['cls']], -chainline(c).length)); far = lambda G_, x, y, d: not any(q.distance(Point(x, y)) < d for q, _ in G_.near(Point(x, y), d)); bench, phone, board, way, bins = Grid(), Grid(), Grid(), Grid(), Grid(); c_ = Counter()
    for i in P.items:
        if i[0] == 'bin_twin': bins.add(Point(i[1], i[2]))
    for c in ch:
        l = chainline(c); e = edge(c); w = WIDE[e['cls']]; x, y, h = at(l, l.length / 2); pt = part(x, y); b = KEY[pt]['bench']
        if not b or l.length < 14 or e['cls'] == 'trail': continue
        for i in range(max(1, int(l.length / (24 if w > 2.5 else 36)))):
            v = (i + P.R.uniform(.3, .7)) * l.length / max(1, int(l.length / (24 if w > 2.5 else 36))); x, y, h = at(l, v)
            sides = [1, -1]
            if pt == 'pond' and POND.distance(Point(x, y)) < 40: sides = [1 if POND.distance(Point(turn(x, y, h, 3, 0))) > POND.distance(Point(turn(x, y, h, -3, 0))) else -1]                 # looks at the water
            for s in sides:
                q = turn(x, y, h, s * (w / 2 + .75), 0)
                if not far(bench, *q, 15): break
                g = Polygon([turn(*q, h, s * a, b_) for a, b_ in ((-.8, -1.3), (.55, -1.3), (.55, 1.3), (-.8, 1.3))])
                if P.put(b, *q, h - 90 * s):
                    bench.add(Point(q)); c_[b] += 1; P.shape('concrete' if pt != 'pond' else 'gravel', g.difference(FOOT.intersection(g.buffer(3))), .028); P.zone.add(g, 'a bench')
                    if P.R.random() < .45 and far(bins, *q, 28): r = turn(*q, h, 0, 1.75); P.put('game/litter_bin' if pt in ('pond', 'quad', 'hill', 'north') else 'bin_twin', *r, h - 90 * s) and bins.add(Point(r))
                    break
    for n, nb in A.items():                                                                                           # where walks meet
        x, y = N.p[n]
        if len(nb) < 3 or part(x, y) == 'woods': continue
        big = sum(WIDE.get((N.e.get((n, v)) or N.e.get((v, n)) or {}).get('cls'), 2) > 2.5 for v in nb); hs = sorted(heading(x, y, *N.p[v]) for v in nb); gaps = sorted(((b - a) % 360, (a + ((b - a) % 360) / 2) % 360) for a, b in zip(hs, hs[1:] + hs[:1]))[::-1]
        for m, G_, d, need in (('blue_phone', phone, 105, 2), ('notice_board', board, 150, 3), ('sign_way', way, 120, 3)):
            if big < need or not far(G_, x, y, d): continue
            for _, a in gaps:
                if any(P.put(m, *turn(x, y, a, u, r), a + 180) and (G_.add(Point(x, y)) or True) for r in (3.4, 4.2, 5.2, 6.4) for u in (0, 1.2, -1.2)): c_[m] += 1; break
    print(dict(c_))
# ---- utilities
def utilities(P):
    """Hydrants and drains at the drives, manholes on the walks, transformer boxes behind hedges, dumpster yards at the back of the large halls."""
    P.begin('utilities'); hyd, dr, mh = Grid(), Grid(), Grid(); far = lambda G_, x, y, d: not any(q.distance(Point(x, y)) < d for q, _ in G_.near(Point(x, y), d)); c_ = Counter()
    for c in parts(CAR.buffer(.4).buffer(-.4)):
        for r in (c.exterior, *c.interiors):
            k = int(r.length / 6)
            for i in range(k):
                q = r.interpolate(i * 6 + 2); a = r.interpolate(i * 6 + 2.5); h = heading(q.x, q.y, a.x, a.y) + 90; h = h if CAR.distance(Point(turn(q.x, q.y, h, 0, 1))) > 0 else h + 180
                if part(q.x, q.y) == 'woods': continue
                if far(hyd, q.x, q.y, 95) and P.put('game/hydrant', *turn(q.x, q.y, h, 0, .75), h + 180): hyd.add(q); c_['hydrant'] += 1
                if far(dr, q.x, q.y, 42) and P.put('drain', *turn(q.x, q.y, h, 0, -.5), h, .004, oncar=True, clear=False): dr.add(q); c_['drain'] += 1
    for c in N.chains():
        l = chainline(c)
        if WIDE[edge(c)['cls']] < 2.5 or l.length < 12: continue
        for v in np.arange(8, l.length - 3, 31):
            x, y, h = at(l, v); m = P.R.choice(('manhole', 'manhole', 'handhole', 'valve_box'))
            if far(mh, x, y, 26) and P.put(m, *turn(x, y, h, P.R.uniform(-.6, .6), 0), h, .032, clear=False): mh.add(Point(x, y))
    for B in sorted(ALL, key=lambda b: -b.poly.area):
        if B.poly.area < 700 or B.protected or not AREA.contains(B.poly.centroid): continue
        ds = [Point(d['x'], d['y']) for d in N.doors if d['b'] == B.id and d['main']]; ring = B.poly.exterior; best = []
        for v in np.arange(1, ring.length, 2.5):
            q = ring.interpolate(v); (x, y), h = B.wall(q.x, q.y); dc = NR['car'].dist(Point(x, y)); dm = min([d.distance(q) for d in ds] or [40]); best.append((min(dm, 45) - abs(min(dc, 40) - 7) * 1.2, x, y, h))
        best.sort(reverse=True); done = 0; kind = 'food' if 'din' in (B.use + B.name).lower() else 'hall'
        for _, x, y, h in best[:46]:
            c = turn(x, y, h, 0, 3.1)
            g = Polygon([turn(*c, h, a, b) for a, b in ((-2.0, -1.9), (2.0, -1.9), (2.0, 1.9), (-2.0, 1.9))])
            if NR['foot'].area(g) > .1 or NR['car'].area(g) > .1 or P.solid.hit(g): continue
            if P.put('transformer_pad', *c, h):
                c_['transformer'] += 1; P.shape('gravel', g, .02); P.zone.add(g, 'a transformer')
                for pts in ([turn(*c, h, -2.6, -1.6), turn(*c, h, -2.6, 2.4)], [turn(*c, h, 2.6, 2.4), turn(*c, h, 2.6, -1.6)], [turn(*c, h, -3.0, 2.6), turn(*c, h, 3.0, 2.6)]): P.hedge(pts, .95)
                break
        for _, x, y, h in best[:60]:                                                                                   # dumpsters: a pad with a slat fence on three sides, open to the drive
            if NR['car'].dist(Point(turn(x, y, h, 0, 4))) > 9 or B.poly.area < 1100: continue
            c = turn(x, y, h, 0, 2.6); n_ = 2 if B.poly.area < 3000 else 3; W_ = n_ * 1.25 + .5; g = Polygon([turn(*c, h, a, b) for a, b in ((-W_, -2.1), (W_, -2.1), (W_, 2.0), (-W_, 2.0))])
            if P.solid.hit(g) or P.zone.hit(g) or NR['foot'].area(g) > .1 or NR['lane'].area(g) > .1 or model_at(g) or any(ALL[i].poly.distance(g) < .3 for i in BTREE.query(g.buffer(.3))): continue
            k = sum(P.put(('dumpster', 'dumpster_open', 'dumpster_small')[(i + int(B.poly.area)) % 3], *turn(*c, h, (i - (n_ - 1) / 2) * 2.45, -.4), h + P.R.uniform(-3, 3), .03, oncar=True) for i in range(n_))
            if k: P.shape('concrete', g, .03); [P.put('fence_slat', *turn(*c, h, s * (W_ + .05), v), h + 90, scale=.84, oncar=True, tight=-.12) for s in (-1, 1) for v in (-1.0, 1.05)]; P.blot('stain_rust', *turn(*c, h, .5, 1.2), .5, h=.034); P.zone.add(g, 'a dumpster yard'); c_['dumpster yard'] += 1; break
        if part(B.x, B.y) in ('works', 'quad', 'north', 'west') and B.poly.area > 1500:                              # plant beside the laboratories
            for m in ((('tank_gas', 3.4), ('hvac_pad', 1.6)) if int(B.poly.area) % 3 else (('hvac_pad', 1.6), ('condensers', 1.4))):
                for _, x, y, h in best[:70:3]:
                    c = turn(x, y, h, 0, m[1])
                    if P.put(m[0], *c, h): c_[m[0]] += 1; break
    print(dict(c_))
# ---- composed by hand
def pond(P):
    """Reeds in clumps at the edge, geese, boulders, lawn chairs in twos and threes that look at the water."""
    P.begin('pond'); r = POND.exterior; n = int(r.length / 1.5); R = P.R
    for i in range(n):
        q = r.interpolate(i * 1.5); a = r.interpolate((i * 1.5 + .5) % r.length); h = heading(q.x, q.y, a.x, a.y) + 90; h = h if not POND.contains(Point(turn(q.x, q.y, h, 0, .6))) else h + 180
        if CL(q.x * 2.1, q.y * 2.1) > .5: P.put('reeds', *turn(q.x, q.y, h, R.uniform(-.3, .3), R.uniform(.28, .6)), h + R.uniform(-14, 14), 0, round(R.uniform(.7, 1.05), 2), clear=False)
        elif R.random() < .16: P.put('boulder', *turn(q.x, q.y, h, 0, R.uniform(.75, 1.4)), R.uniform(0, 360), -.06, round(R.uniform(.5, 1.1), 2))
    for x, y in ((-899, 30), (-893, 62), (-1002, 28), (-897, 120), (-984, 132)):
        k = R.randint(4, 9); w = R.uniform(0, 360)
        for i in range(k): P.put('goose', x + R.gauss(0, 2.6), y + R.gauss(0, 2.2), w + R.uniform(-70, 70), 0, round(R.uniform(.88, 1.06), 2))
    for x, y in ((-884, 16), (-880, 76), (-1008, 12), (-1012, 96), (-872, 46)):
        q = shapely.ops.nearest_points(POND, Point(x, y))[0]; h = heading(x, y, q.x, q.y); c = R.choice(('#a23a2e', '#e8e4d8', '#3d6a86', '#d3a02f'))
        for i in range(R.randint(2, 4)): P.put('chair_adirondack', *turn(x, y, h, (i - 1) * 1.15 + R.uniform(-.1, .1), R.uniform(-.25, .25)), h + (i - 1) * -9 + R.uniform(-6, 6), accent=c)
def library_garden(P):
    """The paved garden south of the library: four squares of ground cover and small trees, benches on the cross walk."""
    P.begin('library garden'); c = LIBRARY.centroid; m = LIBRARY.exterior.coords; h = heading(*m[0], *m[1])
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = turn(c.x, c.y, h, a * 7.2, b * 7.2); g = Polygon([turn(x, y, h, u * 4.4, v * 4.4) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            if BUILT.distance(g) < 1.05: g = g.buffer(-.7, join_style=2)
            P.shape('mulch', g, .05, raised=True, bed=True); P.curb(list(g.exterior.coords), .16, .2, 'granite'); r = g.buffer(-.7).bounds
            for u in np.arange(-3.4, 3.5, 1.35):
                for v in np.arange(-3.4, 3.5, 1.35): q = turn(x, y, h, u + P.R.uniform(-.15, .15), v + P.R.uniform(-.15, .15)); g.buffer(-.6).contains(Point(q)) and P.put('cover_low', *q, P.R.uniform(0, 360), .04, onwalk=True, clear=False)
            P.tree('paper_birch_1' if a * b > 0 else 'red_maple_1', *turn(x, y, h, 0, 0), .62, wall=3.1, onwalk=True, ring=False)
    for s in (0, 90, 180, 270): [P.put('bench_slab', *turn(c.x, c.y, h + s, u, 2.35), h + s + 180, onwalk=True, clear=False) for u in (5.2, 9.0)]
def fac(P):
    """The grid of young trees in square pits on the plaza of the arts centre, and its lawn bed."""
    P.begin('arts plaza')
    for x, y in PITS:
        P.put('tree_grate', x, y, 343, .033, clear=False); P.tree('red_maple_1' if len(P.trees) % 7 else 'paper_birch_1', x, y, P.R.uniform(.55, .68), wall=3.1, onwalk=True, ring=False, force_gap=4)
    P.shape('grass_worn', FAC_BED, .034); P.curb(list(FAC_BED.exterior.coords), .16, .25, 'granite'); c = FAC_BED.centroid
    for i in range(6): t = (i + .5) / 6; a, b = FAC_BED.exterior.coords[0], FAC_BED.exterior.coords[3]; x, y = a[0] + (b[0] - a[0]) * t + 2.3, a[1] + (b[1] - a[1]) * t - .7; P.put('bench_slab', x + 3.4, y - 1.1, 73, onwalk=True)
    c = FAC.centroid; R = P.R                                                                                        # raised round planters with an old tree or a birch, a granite rim to sit on
    for x, y, r in ((-915, 254, 3.0), (-934, 287, 3.4), (-905, 280, 3.0), (-921, 270, 2.6), (-884, 264, 2.6)):
        g = Point(x, y).buffer(r, quad_segs=7)
        if not FAC.buffer(-1).contains(g) or FAC_BED.distance(g) < 2 or P.zone.hit(g.buffer(1.8)) or model_at(g.buffer(1.5)): print('no planter at', x, y); continue
        P.shape('mulch', g, .34, raised=True, bed=True); P.curb(list(g.exterior.coords), .45, .42, 'granite'); P.tree('red_maple_1' if r > 2.8 else 'paper_birch_1', x, y, R.uniform(.7, .85), onwalk=True, ring=False)
        for i in range(int(r * 5)): a = i * 6.2832 / int(r * 5); P.put('grass_tuft' if i % 2 else 'cover_low', x + (r - .75) * math.cos(a), y + (r - .75) * math.sin(a), R.uniform(0, 360), .33, onwalk=True, clear=False)
        P.solid.add(g.buffer(.2), 'a planter')
        for s in (R.uniform(0, 90),): [P.put('bench_slab', *turn(x, y, s + k * 90, 0, r + 1.5), s + k * 90, onwalk=True) for k in (0, 2)]
    for x, y, n in ((-893, 252, 3), (-900, 266, 2)):
        for i in range(n): P.put('game/cafe_set', x + (i - 1) * 2.6 + R.uniform(-.3, .3), y + (i % 2) * 2.2 + R.uniform(-.3, .3), R.uniform(0, 360), onwalk=True)
    e = FAC.exterior.coords; n = 0
    for (ax, ay), (bx, by) in zip(e, e[1:]):                                                                          # lamps along the rim
        for k in range(1, int(math.dist((ax, ay), (bx, by)) / 14) + 1): t = k / (int(math.dist((ax, ay), (bx, by)) / 14) + 1); h = heading(ax, ay, bx, by) + 90; x, y = ax + (bx - ax) * t, ay + (by - ay) * t; h = h if FAC.contains(Point(turn(x, y, h, 0, .5))) else h + 180; P.put('lamp_disc', *turn(x, y, h, 0, 1.4), h, onwalk=True)
def litter(P):
    """Under the trees of the wooded hill nobody mows: fallen leaves and bare soil instead of lawn."""
    P.begin('wood floor'); n = 0
    for t in P.trees:
        if WOOD.contains(Point(t[1], t[2])): r = P.R.uniform(2.4, 4.6); P.blot('leaves', t[1] + P.R.uniform(-1, 1), t[2] + P.R.uniform(-1, 1), r, P.R.uniform(.6, .95), h=.003, n=14); P.R.random() < .4 and P.blot('dirt', t[1] + P.R.uniform(-3, 3), t[2] + P.R.uniform(-3, 3), r * .6, .8, h=.002, n=12); n += 1
    print('wood floor under', n, 'trees')
def students(P):
    """What students bring out: volleyball and hammocks at the halls of residence, picnic tables, chairs."""
    P.begin('students'); R = P.R; c_ = Counter(); rng = np.random.default_rng(3); L = parts(unary_union([g for n, g in PARTS if n in ('honors', 'north', 'hill', 'west')]).difference(unary_union([CAR, FOOT, BUILT, POND]).buffer(1.5))); L = [p for p in L if p.area > 160]
    for p in sorted(L, key=lambda p: -p.area):
        c = p.representative_point(); pt = part(c.x, c.y); q = shapely.maximum_inscribed_circle(p); c, e = Point(q.coords[0]), Point(q.coords[1]); r = q.length; hall = any(ALL[i].use and 'dorm' in ALL[i].use.lower() or 'hall' in ALL[i].name.lower() for i in BTREE.query(p.buffer(12)))
        if pt == 'honors' and r > 8 and c_['net_volley'] < 2 or r > 13 and hall and c_['net_volley'] < 6: c_['net_volley'] += any(P.put('net_volley', c.x, c.y, a) for a in (72, 162, 25, 110))
        for i in range(int(p.area / 1500) + (P.R.random() < .5)):
            for _ in range(30):
                x, y = rng.uniform(p.bounds[0], p.bounds[2]), rng.uniform(p.bounds[1], p.bounds[3])
                if p.contains(Point(x, y)) and p.exterior.distance(Point(x, y)) > 1.4 and P.put(m := R.choice(('picnic_table', 'picnic_table', 'chair_adirondack') if pt != 'honors' else ('picnic_table', 'chair_adirondack')), x, y, a := R.uniform(0, 360), **(dict(accent=R.choice(('#a23a2e', '#e8e4d8', '#3d6a86'))) if m[0] == 'c' else {})):
                    c_[m] += 1
                    if m[0] == 'c': [P.put(m, *turn(x, y, a, s * 1.25, .15), a - s * 14, accent=P.items[-1][7].get('accent')) for s in (1, -1)]
                    break
    T_ = [t for t in P.trees if part(t[1], t[2]) in ('honors', 'hill', 'north', 'pond') and t[4] > 7]
    for a in T_:                                                                                                       # hammocks between two trees that stand right for it
        for b in T_:
            d = math.dist(a[1:3], b[1:3])
            if a[1] < b[1] and 3.9 < d < 6.2 and c_['hammock'] < 14 and R.random() < .5: h = heading(*a[1:3], *b[1:3]); c_['hammock'] += P.put('hammock', (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, h + 90, scale=round(d / 4.1, 2) if d < 4.5 else 1.1, tight=-.05)
    print(dict(c_))
def buses(P):
    """Shelters on the main road at the walks people come from."""
    P.begin('buses'); n = 0; done = []
    for r in ROADS:
        if r[1] < 2: continue
        l = LineString(pairs(r[3]))
        for k in np.arange(20, l.length - 10, 12):
            x, y, h = at(l, k)
            if not AREA.contains(Point(x, y)) or any(math.dist((x, y), d) < 170 for d in done): continue
            for s in (1, -1):
                f = [turn(x, y, h, s * (HALF[r[1]] + u), 0) for u in (3.4, 4.2, 5.0)]
                if NR['foot'].dist(Point(f[0])) < 3.5 and any(P.put('bus_shelter', *q, h - 90 * s) for q in f): P.put('bus_stop', *turn(x, y, h, s * (HALF[r[1]] + 1.0), 4), h); g = Polygon([turn(x, y, h, s * (HALF[r[1]] + a), b) for a, b in ((.2, -3), (3.9, -3), (3.9, 5), (.2, 5))]); P.shape('concrete', g.difference(FOOT.intersection(g.buffer(4))), .029); done.append((x, y)); n += 1; break
    print('bus stops', n)
def odds(P):
    """Fallen leaves in drifts at curbs and walls, weeds at edges of the service yards."""
    P.begin('odds'); R = P.R; n = 0
    for t in R.sample(P.trees, min(len(P.trees), 1500)):
        if t[0][:5] in ('white', 'hemlo'): continue
        a = R.uniform(0, 6.28); q = Point(t[1] + 3 * math.cos(a), t[2] + 3 * math.sin(a)); d = NR['foot'].dist(q)
        if .1 < d < 4 and n < 420: i = NR['foot'].t.query_nearest(q)[0]; e = shapely.ops.nearest_points(NR['foot'].p[i], q)[0]; n += P.put('leaves', e.x + (q.x - e.x) / d * .2, e.y + (q.y - e.y) / d * .2, heading(e.x, e.y, q.x, q.y), .0, round(R.uniform(.7, 1.2), 2), clear=False)
def build(P):
    for f in (entrances, pond, library_garden, fac, buses, utilities, walls, lamps, rows, seats, beds, groves, litter, students, odds): t = __import__('time').time(); f(P); print(f'  {f.__name__} {__import__("time").time() - t:.0f} s', flush=True)
