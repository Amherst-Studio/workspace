"""Everything that stands around the lake -> out/lake.json, in the form of town/campus/out/campus.json.   town/geo/run.sh py ../lake/place.py
Needs only files of out/ (no public raw data), so a change of the one line in out/friend.json is: edit, run this, run check.py.
Traced from the 2025 picture: 24 docks, the beach, the park's lots and ways, ramp, dam. The rest is invented by rule: a dock for most houses at the water, boats, yards, reeds, stones, poles, walls."""
import json, math, os, random, sys, zlib
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, shapely, shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union, substring
from shapely.prepared import prep
import lk, places as pl
OUT = D + '/out'; J = lambda n: json.load(open(f'{OUT}/{n}.json')); LAND, HOUSES, REC, COV = J('land'), J('houses'), {r['id']: r for r in J('buildings')}, J('cover'); LEVEL = LAND['level']; q2 = lambda p: np.reshape(p, (-1, 2))
poly = lambda p: Polygon(q2(p)) if not isinstance(p, dict) else Polygon(q2(p['o']), [q2(h) for h in p['holes']])
g = lambda x, y: float(lk.height(x, y)); LAKE = unary_union([poly(p) for p in LAND['lake']]); MAIN = max(getattr(LAKE, 'geoms', [LAKE]), key=lambda p: p.area); STRIP = unary_union([box(i * 144, j * 144, i * 144 + 144, j * 144 + 144) for i, j in LAND['strip']]); ISLE = unary_union([poly(p) for p in LAND['islands']]); PONDS = unary_union([poly(p['p']) for p in LAND['ponds']] + [LineString([c[:2] for c in s['p']]).buffer(s['w'] / 2 + .6) for s in LAND['streams']])
ROADS = [(r[0], LineString(q2(r[3])), 6.2, True) for r in LAND['roads']] + [(r['name'], LineString(q2(r['p'])), r['w'], False) for r in LAND['lanes']]; WAY = unary_union([l.buffer(w / 2) for _, l, w, _ in ROADS]); SURF = {k: [Polygon(q2(p)).buffer(0) if not isinstance(p, dict) else poly(p).buffer(0) for p in v] for k, v in COV['surfaces'].items()}
BODY = {i: Polygon([(r['origin'][0] + x, r['origin'][1] - y) for x, y in r['ring']]) for i, r in REC.items()}; FEET = {h['id']: Polygon(q2(h['foot'])).buffer(0) for h in HOUSES if h.get('foot')}
_c = np.load(OUT + '/cover.npz'); CX, CY, COVER = float(_c['x0']), float(_c['y0']), _c['cover']; TREES = _c['trees']; cov = lambda x, y: int(COVER[min(max(int(y - CY), 0), COVER.shape[0] - 1), min(max(int(x - CX), 0), COVER.shape[1] - 1)]); WOOD, MEADOW, LAWN, MARSH, SAND, WATER, YARD = range(7)
IT = {}; [IT.update({k: dict(v, file=f'town/{a}/out/models/{k}.npz') for k, v in json.load(open(f)).items()}) for a, f in (('lake', OUT + '/models/index.json'),)]
for a in ('campus', 'downtown'): M_ = json.load(open(f'{D}/../{a}/out/{a}.json'))['models']; [IT.setdefault(k, v) for k, v in M_.items()]
[IT[n].update(lie=True) for n in ('kayak', 'boat_row', 'board_paddle', 'canoe_up', 'vests_heap')]; IT['kit/woodpile'] = dict(file='town/geo/out/kit/woodpile.npz', size=[2.4, .7, 1.3], solid=[[-1.2, 1.2, -.35, .35]], tris=[0, 0], kind='prop'); IT['kit/shed_small'] = dict(file='town/geo/out/kit/shed_small.npz', size=[2.4, 2.4, 2.6], solid=[[-1.2, 1.2, -1.2, 1.2]], tris=[0, 0], kind='large')
IT['boat/boat'] = dict(file='town/phone/boat/out/boat.npz', size=[1.6, 4.3, 1.], solid=[[-.8, .8, -2.1, 2.1]], tris=[0, 0], kind='large')
IT['boat/dock_straight'] = dict(file='town/phone/boat/out/dock.npz', part='straight', size=[1.524, 3.048, .381], solid=[], kind='large'); IT['boat/dock_end'] = dict(IT['boat/dock_straight'], part='end', size=[1.524, 1.524, .381]); IT['boat/dock_bench'] = dict(IT['boat/dock_straight'], part='bench', size=[1.22, .5, .9], solid=[[-.6, .6, -.25, .25]])
way = lambda h: (math.sin(math.radians(h)), -math.cos(math.radians(h))); head = lambda dx, dy: math.degrees(math.atan2(dx, -dy)) % 360
class Grid:
    """What stands where, in 8 m squares."""
    def __init__(s): s.g = {}
    def cells(s, p): a, b, c, d = p.bounds; return [(i, j) for i in range(int(a // 8), int(c // 8) + 1) for j in range(int(b // 8), int(d // 8) + 1)]
    def add(s, p): [s.g.setdefault(c, []).append(p) for c in s.cells(p)]
    def hit(s, p): return any(p.intersects(q) for c in s.cells(p) for q in s.g.get(c, ()))
SOL = Grid(); [SOL.add(p.buffer(.25)) for p in BODY.values()]; [SOL.add(p.buffer(.2)) for p in FEET.values()]; [SOL.add(p) for q in (WAY.buffer(.3),) for p in getattr(q, 'geoms', [q])]
[SOL.add(Point(float(t[1]), float(t[2])).buffer(.35)) for t in TREES]
def fixed(): S = [Polygon(pl.APRON).buffer(1.5), Polygon(pl.DAM).convex_hull.buffer(1.2), Point(pl.GATE).buffer(2.6), LineString([pl.APRON[2], pl.APRON[3]]).buffer(4)]; [SOL.add(p) for p in S]
ITEMS, FLATS, BAYS, WALKS, PATHS, WIRES, SHRUBS, AREAS, DOCKS, BOATS = [], [], [], [], [], [], [], [], [], []; LOST = 0; BLOCK = ''; USED = set()
def foot(n, x, y, h, sc=1., m=0.):
    S = IT[n].get('solid') or []; dx, dy = way(h); out = []                                                 # front -Y looks along way(h); the model's x axis is to the left of it as seen from behind
    for a, b, c, d in S: out.append(Polygon([(x + u * dy - v * dx, y - u * dx - v * dy) for u, v in ((a * sc - m, c * sc - m), (b * sc + m, c * sc - m), (b * sc + m, d * sc + m), (a * sc - m, d * sc + m))]))
    return unary_union(out) if out else None
def put(n, x, y, h, z=0., sc=1., free=False, solid=True, **f):
    """Stands a model on the ground (z metres above it) if nothing is in its way."""
    global LOST; p = foot(n, x, y, h, sc)
    if not free and p is not None and (SOL.hit(p) or not IT[n].get('lie') and g(x, y) - min(g(*c) for c in p.convex_hull.exterior.coords) > IT[n].get('skirt', .05) * sc + .3 or BLOCK in ('yards', 'park') and z == 0 and g(x, y) < LEVEL + .08 and MAIN.distance(Point(x, y)) < 9): LOST += 1; return False
    if p is not None and solid: SOL.add(p)
    if IT[n].get('lie') and 'lie' not in f: f['lie'] = True
    USED.add(n); ITEMS.append([n, round(x, 2), round(y, 2), round(h % 360, 1), round(z, 3), round(sc, 3), random.Random(f'{n}{x:.1f}{y:.1f}').randrange(10 ** 6), dict(f, block=BLOCK)]); return True
def on_water(n, x, y, h, z=0., **f): return put(n, x, y, h, LEVEL + z - g(x, y), **f)
def shrub(n, x, y, height, R): SHRUBS.append([n, round(x, 2), round(y, 2), round(R.uniform(0, 360), 1), round(height, 2), R.randrange(10 ** 6)])
def depth(x, y): return LEVEL - g(x, y) if MAIN.contains(Point(x, y)) else 0.
RING = LineString(MAIN.exterior.coords); BEACH = Polygon(pl.BEACH); RAMP = Polygon(pl.RAMP); DAMZONE = Polygon(pl.APRON).union(LineString(pl.DAM).convex_hull).buffer(14); clearing = []
# ---- the stretch of LAKE.md: one line of data
def friend_place():
    """The neutral rule: 85 m along the shore and 45 m deep, a slope of 3 to 12 %, no public road inside, far from park, dam and ramp, fewest houses of the record in it."""
    best = []; far_ = unary_union([Point(6640, -12690).buffer(250), DAMZONE.buffer(236), RAMP.buffer(250)]); pub = unary_union([l.buffer(3.2) for n, l, w, main in ROADS if main]); lanes = unary_union([l.buffer(w / 2) for n, l, w, main in ROADS if not main])
    for t in np.arange(0, RING.length, 4.):
        c = RING.interpolate(t); a, b = RING.interpolate((t - 30) % RING.length), RING.interpolate((t + 30) % RING.length); L = math.dist((a.x, a.y), (b.x, b.y))
        if L < 54 or far_.contains(c): continue
        for s in (1, -1):
            d = (s * (b.y - a.y) / L, -s * (b.x - a.x) / L)                                                  # toward the lake
            if not MAIN.contains(Point(c.x + 9 * d[0], c.y + 9 * d[1])) or MAIN.contains(Point(c.x - 6 * d[0], c.y - 6 * d[1])): continue
            F = frame(c.x, c.y, head(*d)); z = Polygon([F(u, v) for u, v in ((-42, 3), (43, 3), (43, 45), (-42, 45))]); y = [g(*F(u, v)) for u in (-30, 0, 30) for v in (4, 20, 38)]; sl = [(g(*F(u, 38)) - g(*F(u, 5))) / 33 for u in range(-36, 37, 9)]
            if not STRIP.contains(z) or z.intersection(LAKE).area > 60 or z.intersects(pub) or z.intersects(ISLE) or z.intersection(PONDS).area > 1 or min(sl) < .02 or max(sl) > .14 or not .03 <= np.mean(sl) <= .12: continue
            wide = min(depth(*F(u, -9)) for u in (-20, 0, 20)); n = sum(p.intersects(z) for p in BODY.values()); best.append((n + z.intersection(lanes).area / 40 + 4 * np.std(sl) / .03 + (2 if wide < .5 else 0), [round(c.x, 1), round(c.y, 1), round(head(*d), 1)]))
    return min(best)
def frame(x, y, h):
    """u to the right when one looks at the lake, v away from it."""
    dx, dy = way(h); return lambda u, v: (x - dy * u - dx * v, y + dx * u - dy * v)
def friend():
    global BLOCK; BLOCK = 'friend'; f = OUT + '/friend.json'
    if not os.path.exists(f): s, at = friend_place(); json.dump(dict(at=at, what='The one free setting: x, y on the shore line and the compass heading toward the lake. The four houses, the docks and the garden of LAKE.md stand here. The default was found by a neutral rule in place.py, not by looking for real houses.'), open(f, 'w'), indent=1)
    x, y, h = json.load(open(f))['at']; F = frame(x, y, h); Z = Polygon([F(u, v) for u, v in ((-43, -1), (46, -1), (46, 47), (-43, 47))]); gone = [i for i, p in BODY.items() if p.intersects(Z)]; clearing.append(Z.difference(WAY.buffer(-.2))); R = random.Random(12); out = []
    for i in gone: BODY.pop(i); FEET.pop(i, None)
    SOL.g = {}; [SOL.add(p.buffer(.25)) for p in BODY.values()]; [SOL.add(p.buffer(.2)) for p in FEET.values()]; [SOL.add(p) for q in (WAY.buffer(.3),) for p in getattr(q, 'geoms', [q])]; far_ = prep(Z); [SOL.add(Point(float(t[1]), float(t[2])).buffer(.35)) for t in TREES if not far_.contains(Point(float(t[1]), float(t[2])))]
    fixed()
    # houses: name, right of the middle, distance of its lake wall from the shore, turn
    for n, u, v, turn, (w, d, front) in (('shore_grey', -25, 22, 2, (9.6, 21, 9)), ('shore_pink', -4, 21, -3, (10, 13, 4)), ('shore_cream', 17, 21, 3, (11.4, 12, 4)), ('shore_cream2', 35, 23, -5, (8, 14, 4))):
        hh = h + turn; c = F(u, v); L = frame(*c, hh); base = [L(a, b) for a in (-w / 2, w / 2) for b in (0, d * .6)]; z = max(g(*p) for p in base) - .15; o = L(0, 0) if n in ('shore_grey', 'shore_pink') else L(0, dict(shore_cream=3.9, shore_cream2=5.2)[n]); out.append([n, round(o[0], 2), round(o[1], 2), round(z, 2), round((hh - 180) % 360, 1)]); SOL.add(Polygon([L(a, b) for a, b in ((-w / 2 - 1.6, -front - .3), (w / 2 + .6, -front - .3), (w / 2 + .6, d), (-w / 2 - 1.6, d))]))
    Q = {n: frame(x_, y_, t_ + 180) for n, x_, y_, z_, t_ in out}; json.dump({n: [[round(g(*Q[n](u, v)) - z_, 3) for u in range(-12, 13)] for v in range(-16, 21)] for n, x_, y_, z_, t_ in out}, open(OUT + '/friend_ground.json', 'w'), separators=(',', ':'))
    P = lambda n, u, v, t=0., z=0., **k: put(n, *F(u, v), h + t, z, **{**dict(free=True), **k})
    # docks: the cream floating one with its bench and the boat beside it, the low aluminium one
    A = []; d0 = 2.4; k = 0; dry = lambda u: next((v for v in np.arange(-4, 9, .2) if g(*F(u, v)) > LEVEL + .06), 3); bank = lambda u: next((v for v in np.arange(6, -8, -.2) if depth(*F(u, v)) > .12), 0)
    v0 = bank(-9) - .1; on_water('dock_gang', *F(-9, v0 + 1.75), h, 0., free=True); [on_water('boat/dock_straight', *F(-9, v0 - 1.524 - 3.048 * i), h, 0., free=True) for i in range(3)]; on_water('boat/dock_end', *F(-9, v0 - 9.144 - .762), h, 0., free=True); on_water('boat/dock_bench', *F(-9.42, v0 - 7.6), h - 90, .3025, free=True); line = LineString([F(-9, v0 + 1.75), F(-9, v0 - 10.7)]); DOCKS.append(dict(kind='floating', p=[round(c, 2) for q in line.coords for c in q], w=1.52, deck=.3025, house='friend'))
    bx_ = F(-7.25, v0 - 6.3); BOATS.append(dict(model='boat/boat', x=round(bx_[0], 2), y=round(bx_[1], 2), heading=round(h, 1), tied=[[round(c, 2) for c in F(-8.3, v0 - 4.8)], [round(c, 2) for c in F(-8.3, v0 - 8.)]], use='drive')); USED.add('boat/boat')
    v1 = dry(-22) + .3; [on_water('dock_alu', *F(-22, v1 - 3.05 * i), h, 0., free=True) for i in range(3)]; DOCKS.append(dict(kind='aluminium', p=[round(c, 2) for q in (F(-22, v1), F(-22, v1 - 9.15)) for c in q], w=1.22, deck=.33, house='friend'))
    v2 = dry(17) + .5; on_water('dock_wood', *F(17, v2), h, 0., free=True); on_water('dock_wood_end', *F(17, v2 - 4.88), h, 0., free=True); DOCKS.append(dict(kind='wood', p=[round(c, 2) for q in (F(17, v2), F(17, v2 - 7.3)) for c in q], w=1.22, deck=.4, house='friend'))
    # stone-faced bank, black arched fence and green edging along it, russet shrubs
    us = np.arange(-44, 48, 1.); vs = np.array([dry(u) for u in us]); vs = np.convolve(np.pad(vs, 2, 'edge'), np.ones(5) / 5, 'valid'); line_ = LineString([F(u, v) for u, v in zip(us, vs)]); k = 1.; tops = []
    for s in np.arange(0, line_.length, .5): q, w_ = line_.interpolate(s), way(h); tops.append(max(g(q.x - w_[0] * .5, q.y - w_[1] * .5), LEVEL + .12))
    tops = np.convolve(np.pad(tops, 8, 'edge'), np.ones(17) / 17, 'valid')
    while k < line_.length - 1:                                                                             # one smooth line, each piece turned along it
        a, b, c = line_.interpolate(k - 1), line_.interpolate(k + 1), line_.interpolate(k); m = math.hypot(b.x - a.x, b.y - a.y); t_ = ((b.x - a.x) / m, (b.y - a.y) / m); o = way(h); n = (-t_[1], t_[0]); n = n if n[0] * o[0] + n[1] * o[1] > 0 else (-n[0], -n[1]); hb = head(*n); at_ = lambda s, w: (c.x + t_[0] * s - n[0] * w, c.y + t_[1] * s - n[1] * w); u = float(np.dot((c.x - x, c.y - y), (-o[1], o[0]))); top = tops[int(k * 2)] + .03; put('bank_stone', c.x, c.y, hb, top - g(c.x, c.y), sc=1., free=True); k += 1.98
        if any(abs(u - w) < 1.6 for w in (-9, -22, 17, 3)): continue
        if u < 27: [put('edging_wire' if -20 < u < 2 else 'fence_arch', *at_(s, .95), hb, 0, free=True) for s in (-.5, .5)]
        if R.random() < .45: shrub(R.choice(['shrub_burning_bush_1', 'shrub_bare_1', 'shrub_bare_1']), *at_(R.uniform(-.6, .6), R.uniform(1.8, 2.6)), R.uniform(.7, 1.3), R)
    # lots, terrace, flag, things about
    for u in (-14.5, 7.2, 27.): [P('fence_net', u, 9 + 2.5 * i, 90) for i in range(12)]
    P('terrace_brick', 1.2, 11.5); P('table_metal', 1.2, 11.9, z=.05); [P('chair_metal', 1.2 + .95 * math.sin(a), 11.9 - .95 * math.cos(a), 180 + math.degrees(a), z=.05) for a in (.4, 1.9, 3.4, 5.1)]; P('fire_bowl', 2.4, 10.3, z=.05); P('flagpole_lawn', 4.6, 6.2)
    P('chair_fold_blue', -11.6, 6.4, -12); P('chair_camp_green', -10.3, 6.9, 9); P('vests_heap', -7.4, 5.0, 30); P('kayak', -17.6, 5.4, 78); P('canoe_up', 11.5, 6.6, 84); P('bottle_propane', -30.6, 28., 90); P('grill_covered', -29.6, 16.8, 25, z=F_DECK(out[0])); P('chair_adirondack', -21.8, 15.6, 6, z=F_DECK(out[0])); P('chair_adirondack', -23.4, 15.5, -8, z=F_DECK(out[0])); P('chair_adirondack', 14.3, 12, 12); P('chair_adirondack', 16., 11.8, -9); P('kit/woodpile', 26.4, 34, 90); P('mailbox', 0, 60, 180) if 0 else None
    # path up beside the grey house to the parked cars
    way_ = [F(-9, 4.2), F(-12.4, 8.5), F(-15.6, 15), F(-17.4, 24), F(-17.8, 33), F(-19, 40)]; w = LineString(way_).buffer(.75, cap_style=1); s = LineString([F(-34, 42.5), F(-12, 42.5)]).buffer(2.7, cap_style=3); WALKS.append(dict(m='gravel', h=.02, edge='plain', use='walk', p=flat(w.difference(s)))); WALKS.append(dict(m='gravel', h=.02, edge='plain', use='drive', p=flat(s))); PATHS.append(dict(w=1.5, m='gravel', c='trail', p=[round(c, 2) for q in way_ for c in q]))
    lane = nearest_points(WAY, s)[0]; e = nearest_points(s, lane)[0]
    if lane.distance(s) < 90: WALKS.append(dict(m='gravel', h=.018, edge='plain', use='drive', p=flat(LineString([(e.x, e.y), (lane.x, lane.y)]).buffer(1.6).difference(s))))
    for i, u in enumerate((-30.5, -26.8, -20.2)): x_, y_ = F(u, 42.4); BAYS.append(dict(x=round(x_, 2), y=round(y_, 2), heading=round(h % 360, 1), length=5.2, width=2.7, kind='yard', car=True, seed=700 + i, lot='friend', block='friend'))
    # tall pines behind, birches, maples at the shore
    T = [('white_pine_1', u, R.uniform(44, 49), R.uniform(20, 27)) for u in (-40, -9, 1, 9, 24, 41)] + [('paper_birch_1', -13.2, 34, 13), ('paper_birch_1', 7.6, 37, 12), ('paper_birch_1', 26.6, 14, 11), ('red_maple_1', -40.4, 5.6, 9), ('red_maple_1', 25.2, 5.3, 8), ('red_maple_1', 44, 9, 11), ('white_pine_1', 28.8, 17.5, 15), ('white_pine_1', 41.5, 16, 17), ('hemlock_1', 41, 30, 13), ('red_oak_1', -41, 30, 16)]
    for n, u, v, H in T: x_, y_ = F(u, v); EXTRA.append([n, round(x_, 2), round(y_, 2), round(R.uniform(0, 360), 1), round(H, 1), R.randrange(10 ** 6)]) if not SOL.hit(Point(x_, y_).buffer(.4)) and STRIP.contains(Point(x_, y_)) else None
    AREAS.append(dict(kind='grass_long', flowers=['white', 'blue'], p=flat(Polygon([F(u, v) for u, v in ((-42, 3), (45, 3), (45, 14), (6, 15), (-42, 13))]).difference(LAKE.buffer(1))))); AREAS.append(dict(kind='grass_mown', p=flat(Polygon([F(u, v) for u, v in ((-42, 13), (6, 15), (45, 14), (45, 46), (-42, 46))]))))
    return gone, out, Z
flat2 = lambda p: dict(o=[round(c, 2) for q in p.exterior.coords[:-1] for c in q], holes=[[round(c, 2) for q in r.coords[:-1] for c in q] for r in p.interiors]); SHEET = LAKE.union(LAKE.buffer(8).difference(DAMZONE.buffer(8))).simplify(.1)
def F_DECK(o): return .56 + o[3] - g(o[1], o[2]) if 0 else max(0., o[3] + .56 - DECK_G(o))
def DECK_G(o): h = o[4] + 180; F = frame(o[1], o[2], h); return g(*F(2, -6.5))
flat = lambda p: [round(c, 2) for q in max(getattr(p, 'geoms', [p]), key=lambda k: k.area).simplify(.05).exterior.coords[:-1] for c in q]; EXTRA = []
# ---- docks, each with a line, a width and a deck height for the game
def dock(s, d, length, kind, L_, R, house=None, traced=False):
    """From the bank at s out along the unit way d."""
    b = next((k for k in np.arange(0, 6, .25) if g(s[0] - d[0] * k, s[1] - d[1] * k) > LEVEL + .03), 0); s = (s[0] - d[0] * b, s[1] - d[1] * b); length += b; h = head(*d); p = lambda t, o=0.: (s[0] + d[0] * t - d[1] * o, s[1] + d[1] * t + d[0] * o); t = 0.; bank = g(*p(-.8)) - LEVEL; W = dict(wood=1.22, aluminium=1.22, floating=1.52)[kind]; deck = dict(wood=.4, aluminium=.33, floating=.3025)[kind]
    if bank > .72 and kind == 'wood': on_water('dock_gang', *p(-.6), h, 0., free=True); t = 1.84; t0 = -.6
    else: t0 = -.5; t = -.5
    n = max(1, round((length - t - (2.4 if L_ else 0)) / dict(wood=4.88, aluminium=3.05, floating=3.048)[kind]))
    for i in range(n):
        if kind == 'floating': on_water('boat/dock_straight', *p(t + .55 + 1.524), h, 0., free=True); t += 3.048
        else: on_water(dict(wood='dock_wood', aluminium='dock_alu')[kind], *p(t), h, 0., free=True); t += 4.88 if kind == 'wood' else 3.05
    if kind == 'floating': t += .55
    end = t
    if L_ and kind == 'wood':
        on_water('dock_wood_end', *p(t), h, 0., free=True); end = t + 2.44
        if R.random() < .55: [on_water('chair_adirondack', *p(t + 1.1, o), h + R.uniform(-15, 15), deck, free=True) for o in (-.7, .6)]
    c = [p(t0), p(end)]; SOL.add(LineString(c).buffer(W / 2)); DOCKS.append(dict(kind=kind, p=[round(v, 2) for q in c for v in q], w=W, deck=deck, head=bool(L_ and kind == 'wood'), house=house, traced=traced)); return t, p
def docks():
    global BLOCK; BLOCK = 'docks'; R = random.Random(41); L = []; off = unary_union([BEACH.buffer(38), DAMZONE, RAMP.buffer(24), clearing[0].buffer(9), ISLE.buffer(12)]); count = 0
    def fits(l): return min(depth(*l.interpolate(l.length + k).coords[0]) if k <= 0 else depth(l.coords[1][0] + (l.coords[1][0] - l.coords[0][0]) / l.length * k, l.coords[1][1] + (l.coords[1][1] - l.coords[0][1]) / l.length * k) for k in (-1.8, 0, 2)) > .3 and not l.buffer(3.5).intersects(off) and all(l.distance(q) > 7 for q in L)
    def dress(t, p, d, R):
        h = head(*d); u = R.random(); side = R.choice([-1, 1])
        if u < .36: x, y = p(t - 2.6, side * 1.75); (BOATS.append(dict(model='boat/boat', x=round(x, 2), y=round(y, 2), heading=round((h + R.choice([0, 180])) % 360, 1), use='moored')), USED.add('boat/boat')) if depth(x, y) > .35 else None
        elif u < .5: x, y = p(t - 3.4, side * 2.6); on_water('lift_boat', x, y, h, 0.) if min(depth(*p(t - 6, side * 2.6)), depth(x, y)) > .3 else None
        if R.random() < .16: x, y = p(t + R.uniform(9, 16), R.uniform(-5, 5)); on_water('buoy_moor', x, y, 0, 0.) if depth(x, y) > 1 else None
    for sh, (a, b, l_) in [(k[0], k[1:]) for k in pl.DOCKS]:
        a, b = pl.S(sh, a, b); e = nearest_points(RING, Point(b))[0]; d = (b[0] - e.x, b[1] - e.y) if math.dist(b, (e.x, e.y)) > 3 else (b[0] - a[0], b[1] - a[1]); m = math.hypot(*d); d = (b[0] - a[0], b[1] - a[1]); m = math.hypot(*d); d = (d[0] / m, d[1] / m); s = nearest_points(RING, Point(a))[0]; s = (s.x, s.y)
        if not MAIN.contains(Point(s[0] + d[0] * 3, s[1] + d[1] * 3)): w = nearest_points(RING, Point(b))[0]; continue_ = True; n = normal(s); d = n or d
        ln = max(5.5, m + (2 if l_ else 0)); ln = next((k for k in np.arange(ln, 19, .5) if depth(s[0] + d[0] * (k - 1), s[1] + d[1] * (k - 1)) > .45), 0); line = LineString([s, (s[0] + d[0] * ln, s[1] + d[1] * ln)])
        if not ln or not fits(line): continue
        L.append(line); t, p = dock(s, d, ln, 'wood' if l_ or R.random() < .5 else 'aluminium', l_, R, None, True); dress(t, p, d, R); count += 1
    for i, b in sorted(BODY.items()):
        r = REC[i]
        if r['kind'] == 'outbuilding' or not r['lake'] or r['lake'][0] > 52 or i in PARK or R.random() > .8: continue
        s = nearest_points(RING, b.centroid)[0]; t0 = RING.project(s)
        for dt in (0, 6, -6, 11, -11):
            s = RING.interpolate((t0 + dt) % RING.length); s = (s.x, s.y); n = normal(s)
            if n is None or LineString([s, (b.centroid.x, b.centroid.y)]).intersects(MAINROADS) and r['lake'][0] > 30: continue
            ln = next((k for k in np.arange(5, 14.7, .8) if depth(s[0] + n[0] * k, s[1] + n[1] * k) > .95), 14.6 if depth(s[0] + n[0] * 14, s[1] + n[1] * 14) > .3 else 0); ln = max(ln, R.choice([5.5, 7.3, 9.8]))
            if not ln: continue
            line = LineString([s, (s[0] + n[0] * ln, s[1] + n[1] * ln)])
            if not fits(line) or MAIN.intersection(line).length < ln * .9 or not all(MAIN.contains(Point(s[0] + n[0] * k + n[1] * o, s[1] + n[1] * k - n[0] * o)) for k in (3, ln) for o in (-1.6, 1.6)): continue
            if depth(s[0] + n[0] * ln * .9, s[1] + n[1] * ln * .9) < .3: continue
            u = R.random(); kind = 'wood' if u < .58 else 'aluminium' if u < .88 else 'floating'; L.append(line); t, p = dock(s, n, ln, kind, kind == 'wood' and R.random() < .55, R, i); dress(t, p, n, R); break
    print('docks', len(DOCKS), 'of them traced', count, 'boats', len(BOATS)); return L
def normal(s):
    t = RING.project(Point(s)); a, b = RING.interpolate((t - 5) % RING.length), RING.interpolate((t + 5) % RING.length); m = math.hypot(b.x - a.x, b.y - a.y)
    if m < 3: return None
    n = ((b.y - a.y) / m, -(b.x - a.x) / m); n = n if MAIN.contains(Point(s[0] + 3 * n[0], s[1] + 3 * n[1])) else (-n[0], -n[1]); return n if MAIN.contains(Point(s[0] + 3 * n[0], s[1] + 3 * n[1])) else None
# ---- park, beach, ramp, dam
PARK = ('lw-91', 'lw-94', 'lw-95', 'lw-99'); MAINROADS = unary_union([l for n, l, w, main in ROADS if main])
def along(p, step, start=0.):
    l = LineString(p); t = start
    while t < l.length: a, b = l.interpolate(t), l.interpolate(min(t + .5, l.length)); a0 = l.interpolate(max(0, t - .5)); m = math.hypot(b.x - a0.x, b.y - a0.y) or 1; yield (a.x, a.y), ((b.x - a0.x) / m, (b.y - a0.y) / m); t += step
def lot(P, name, rows, R, share, block):
    """Bays along the long side of a lot: rows of (offset from its middle line, nose way)."""
    P = Polygon(P); c = list(P.minimum_rotated_rectangle.exterior.coords); a, b = (c[0], c[1]) if math.dist(c[0], c[1]) > math.dist(c[1], c[2]) else (c[1], c[2]); m = math.dist(a, b); u = ((b[0] - a[0]) / m, (b[1] - a[1]) / m); n = (-u[1], u[0]); o = P.centroid; k = 0; T = np.arange(-m / 2 + 1.6, m / 2 - 1.5, 2.75)
    for off, s in rows:
        for t in T:
            x, y = o.x + u[0] * t + n[0] * off, o.y + u[1] * t + n[1] * off; q = Polygon([(x + u[0] * i * 1.3 + n[0] * j * 2.6, y + u[1] * i * 1.3 + n[1] * j * 2.6) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            if not P.buffer(.7).contains(q) or SOL.hit(q): continue
            BAYS.append(dict(x=round(x, 2), y=round(y, 2), heading=round(head(n[0] * s, n[1] * s), 1), length=5.2, width=2.7, kind='gravel', car=R.random() < share, seed=R.randrange(10 ** 6), lot=name, block=block)); k += 1
    return k
def park():
    global BLOCK; BLOCK = 'park'; R = random.Random(7); sand = shapely.affinity.scale(BEACH, .95, .95); bc = BEACH.centroid; toward = head(*normal(tuple(nearest_points(RING, bc)[0].coords[0])))
    for (x, y), d in along(pl.HEDGE, 1.1): shrub('shrub_hedge_1', x, y, R.uniform(.8, 1.05), R) if not any(LineString(l).distance(Point(x, y)) < 1.9 for l, w in pl.WALKS) else None
    for l, w in pl.WALKS: PATHS.append(dict(w=w, m='concrete', c='walk', p=[round(c, 2) for q in l for c in q]))
    v = Polygon(pl.VOLLEY).centroid; put('net_volley', v.x, v.y, toward + 90)
    r = LineString([RING.interpolate((RING.project(Point(p)) if 1 else 0)) for p in (pl.BEACH[-1], pl.BEACH[8])]); s0, s1 = RING.project(Point(pl.BEACH[-1])), RING.project(Point(pl.BEACH[9])); lo, hi = sorted((s0, s1)); arc = substring(RING, lo, hi) if hi - lo < RING.length / 2 else LineString(list(substring(RING, hi, RING.length).coords) + list(substring(RING, 0, lo).coords)); out = arc.buffer(16).exterior.intersection(MAIN); out = max(getattr(out, 'geoms', [out]), key=lambda q: q.length); line = LineString(list(out.coords)).simplify(.5); k = 0      # swim line 16 m out
    Q = [line.interpolate(t) for t in np.arange(0, line.length + .1, 4.)]
    for a, b in zip(Q, Q[1:]): on_water('rope_floats', (a.x + b.x) / 2, (a.y + b.y) / 2, head(-(b.y - a.y), b.x - a.x), 0., sc=1., free=True); k += 1
    SWIM.append([round(c, 2) for q in line.coords for c in q])
    x, y = arc.interpolate(arc.length * .45).coords[0]; n = normal((x, y)); put('chair_guard', x - n[0] * 5, y - n[1] * 5, head(*n)); put('sign_beach', *off(pl.WALKS[0][0][-1], pl.WALKS[0][0][-2], 2.2, 1.9), toward + 180)
    raft = pl.RAFT; on_water('raft_swim', *raft, toward, 0.); lodge = BODY['lw-91'].centroid; bath = BODY['lw-94']
    # tables and benches on the lawn between lodge, bath house and beach
    zone = BEACH.buffer(34).union(bath.buffer(22)).difference(unary_union([BEACH.buffer(2.5), LAKE.buffer(4), Polygon(pl.LOT).buffer(1.5), WAY.buffer(3)] + [LineString(l).buffer(w / 2 + 1.2) for l, w in pl.WALKS])); T = []
    for _ in range(900):
        x, y = R.uniform(zone.bounds[0], zone.bounds[2]), R.uniform(zone.bounds[1], zone.bounds[3])
        if len(T) > 21: break
        if zone.contains(Point(x, y)) and cov(x, y) != WATER and all(math.dist((x, y), t) > 6.5 for t in T) and g(x, y) > LEVEL + .25 and put('picnic_table', x, y, R.uniform(0, 360)): T.append((x, y))
    for x, y in T[::4]: put('game/litter_bin', x + 2.2, y + .6, 0) if 'game/litter_bin' in IT else None
    for (x, y), d in list(along(pl.WALKS[0][0], 9, 4)): put('bench_walk', x - d[1] * 2.1, y + d[0] * 2.1, head(d[1], -d[0]))
    e = nearest_points(LineString(pl.PARKDRIVE[0]), MAINROADS)[0]; m = nearest_points(MAINROADS, e)[0]; far = LineString(pl.PARKDRIVE[0]); a = pl.PARKDRIVE[0][-1]; b = pl.PARKDRIVE[0][-2]; k_ = Point(a); gate = min((Point(pl.PARKDRIVE[0][0]), Point(a)), key=lambda q: q.distance(MAINROADS)); w = nearest_points(MAINROADS, gate)[0]; l_ = next(l for n, l, _, main in ROADS if main and l.distance(w) < .01); t = l_.project(w); a, b = l_.interpolate(max(0, t - 2)), l_.interpolate(t + 2); u = ((b.x - a.x) / 4, (b.y - a.y) / 4); s = 1 if (gate.x - w.x) * -u[1] + (gate.y - w.y) * u[0] > 0 else -1
    for dt in (9, -9, 13, -13):
        if put('sign_park', w.x + u[0] * dt - u[1] * s * 6.2, w.y + u[1] * dt + u[0] * s * 6.2, head(u[1] * s, -u[0] * s)): break
    print('bays', lot(pl.LOT, 'beach lot', ((-9.5, -1), (9.5, 1), (0, 1)), R, .3, 'park'), lot(pl.UPPER, 'upper lot', ((-6, -1), (6, 1)), R, .12, 'park'), lot(pl.BOATLOT, 'boat lot', ((0, 1),), R, .3, 'park')); c = Polygon(pl.LOT).centroid; put('notice_board', *off(pl.WALKS[0][0][0], pl.WALKS[0][0][1], 2, 2.4), toward + 180)
    # ramp and dam
    BLOCK = 'ramp'; r = np.array(pl.RAMP); e = Point(pl.RAMP_END); s = nearest_points(RING, e)[0]; back = Point(*r.mean(0)); d = ((s.x - back.x), (s.y - back.y)); m = math.hypot(*d); d = (d[0] / m, d[1] / m); hh = head(*d)
    [put('sign_ramp', s.x - d[0] * k - d[1] * o, s.y - d[1] * k + d[0] * o, hh + 180) for k, o in ((19, 7.2),)] ; WALKS.append(dict(m='concrete_old', h=.03, edge='plain', use='drive', p=flat(LineString([(s.x - d[0] * 7, s.y - d[1] * 7), (s.x + d[0] * 5, s.y + d[1] * 5)]).buffer(2.3, cap_style=2)))); BLOCK = 'dam'
    q = pl.GATE; put('sign_dam', *off(pl.APRON[1], pl.APRON[0], -1.3, 1.6), head(*normal(tuple(nearest_points(RING, Point(q))[0].coords[0])))); put('sign_dam', q[0] + 1.6, q[1] + 14, 90)
SWIM = []
def off(a, b, t, o): m = math.dist(a, b); u = ((b[0] - a[0]) / m, (b[1] - a[1]) / m); return a[0] + u[0] * t - u[1] * o, a[1] + u[1] * t + u[0] * o
# ---- the shore itself
def shore(lines):
    global BLOCK; BLOCK = 'shore'; R = random.Random(3); near_ = unary_union(lines).buffer(1.6) if lines else Point(0, 0); skip = prep(unary_union([BEACH.buffer(4), RAMP.buffer(3), clearing[0].buffer(2), DAMZONE.buffer(-11), near_])); L = RING.length; ph = [R.uniform(0, 6.3) for _ in range(9)]; wave = lambda t, k: math.sin(t / 23 + ph[k]) + math.sin(t / 9.7 + ph[k + 1]) * .7 + math.sin(t / 61 + ph[k + 2]); n_ = [0, 0, 0]
    rings = [RING] + [LineString(p.exterior.coords) for p in getattr(ISLE, 'geoms', [ISLE])]
    for K, ring in enumerate(rings):
        for t in np.arange(0, ring.length, 1.5):
            c = ring.interpolate(t); n = normal((c.x, c.y)) if K == 0 else None
            if K: a, b = ring.interpolate(t - 1 if t > 1 else 0), ring.interpolate(t + 1); m = math.hypot(b.x - a.x, b.y - a.y) or 1; n = ((b.y - a.y) / m, -(b.x - a.x) / m); n = n if MAIN.contains(Point(c.x + 2 * n[0], c.y + 2 * n[1])) else (-n[0], -n[1])
            if n is None or skip.contains(c): continue
            x, y = c.x, c.y; d2 = depth(x + n[0] * 3, y + n[1] * 3); land = cov(x - n[0] * 3, y - n[1] * 3); corner = (x > 7200 and y > -12900 and y < -11700 and y > -12100) or y < -13000 or math.hypot(x - 7180, y + 12960) < 190; wet = land == MARSH; house = land in (LAWN, YARD); w = wave(t, 0) + (1.5 if wet else 0) + (.8 if corner else 0) - (1.5 if house else 0)
            if w > .75 and d2 < .95:                                                                         # reeds in patches, deepest where the bottom is flat
                for k in range(2 if w > 2.1 else 1):
                    o = R.uniform(.2, 1.1) + k * 1.05; px, py = x + n[0] * o + n[1] * R.uniform(-.4, .4), y + n[1] * o - n[0] * R.uniform(-.4, .4); z = depth(px, py)
                    if z < .5: put('reeds', px, py, head(*n) + R.uniform(-25, 25), max(0, z - .3), R.uniform(.9, 1.3), free=True); n_[0] += 1
            elif wave(t, 3) > .15 and R.random() < .72:                                                       # stones along the water line
                sc = R.choice([.3, .4, .4, .55, .75]); put('boulder', x + n[0] * R.uniform(-.7, .9), y + n[1] * R.uniform(-.7, .9), R.uniform(0, 360), -.12 * sc - .02, sc, free=True, solid=sc > .5); n_[1] += 1
            if not house and wave(t, 6) > -.3 and R.random() < .34: o = R.uniform(.8, 3.2); shrub(R.choice(['shrub_bare_1', 'shrub_bare_1', 'shrub_burning_bush_1', 'shrub_rhododendron_1'][:4 if land == WOOD else 3]), x - n[0] * o, y - n[1] * o, R.uniform(.8, 1.9), R) if not SOL.hit(Point(x - n[0] * o, y - n[1] * o).buffer(.5)) else None; n_[2] += 1
    print('reeds', n_[0], 'stones', n_[1], 'shrubs by the water', n_[2])
# ---- yards
def yards():
    global BLOCK; BLOCK = 'yards'; hard = [p for k in ('gravel', 'asphalt') for p in SURF[k]]; HT = shapely.STRtree(hard); box_ = 0
    for i, b in sorted(BODY.items()):
        r = REC[i]; R = random.Random(zlib.crc32(i.encode()) ^ 77)
        if r['kind'] == 'outbuilding' or i in PARK: continue
        c = np.array(b.exterior.coords)[:-1]; E = [(c[k], c[(k + 1) % len(c)]) for k in range(len(c))]; ccw = b.exterior.is_ccw; S = []
        for a, e in E:
            m = math.dist(a, e)
            if m > 2.2: u = (e - a) / m; n = np.array([u[1], -u[0]]) * (1 if ccw else -1); S.append((a, u, n, m, float(n @ np.array([*way(r['lake'][1])])) if r['lake'] else 0))
        side = sorted(S, key=lambda s: abs(s[4]))[:3]; R.shuffle(side); lakeside = r['lake'] and r['lake'][0] < 60
        for a, u, n, m, _ in side[:1]: p = a + u * m * R.uniform(.2, .8) + n * .7; put('bottle_propane', *p, head(*n)) if R.random() < .6 else None
        for a, u, n, m, _ in side[1:2]: p = a + u * m * .5 + n * .75; put('kit/woodpile', *p, head(*n)) if m > 3 and R.random() < .45 else None
        if R.random() < .6:                                                                                    # shrubs along the road side of the house
            a, u, n, m, _ = min(S, key=lambda s: s[4]); k = R.choice(['shrub_evergreen_1', 'shrub_rhododendron_1', 'shrub_hydrangea_1', 'shrub_burning_bush_1'])
            for t in np.arange(.7, m - .5, R.uniform(1.3, 2.4)): p = a + u * t + n * .85; shrub(k if R.random() < .8 else 'shrub_evergreen_1', *p, R.uniform(.7, 1.25), R) if not SOL.hit(Point(*p).buffer(.45)) else None
        cen = np.array(b.centroid.coords[0])
        if lakeside:
            w = np.array(way(r['lake'][1])); hh = r['lake'][1]; dist = r['lake'][0]; v = np.array([-w[1], w[0]]); sh = np.array(nearest_points(RING, b.centroid)[0].coords[0]); mid = sh - w * R.uniform(4, max(4.5, min(9, dist * .45)))
            if dist > 9:
                u_ = R.random(); o = R.uniform(-3, 3)
                if u_ < .3: put('fire_bowl', *(mid + v * o), 0); [put('chair_adirondack', *(mid + v * o + np.array([math.cos(a), math.sin(a)]) * 1.75), head(-math.cos(a), -math.sin(a))) for a in [R.uniform(0, 6.28) + k * 1.4 for k in range(R.choice([2, 3, 4]))]]
                elif u_ < .52: put('picnic_table', *(mid + v * o), R.uniform(0, 360))
                elif u_ < .8: [put('chair_adirondack', *(mid + v * (o + k)), hh + R.uniform(-14, 14)) for k in (-.65, .65)]
                elif u_ < .87: put('flagpole_lawn', *(mid + v * o), R.uniform(200, 300))
            for k in range(R.choice([0, 0, 1, 1, 2])): n = R.choice(['canoe_up', 'kayak', 'kayak', 'boat_row', 'board_paddle']); p = sh - w * R.uniform(2.2, 4.2) + v * R.choice([-1, 1]) * R.uniform(3.2, 8.5); put(n, *p, (hh + R.uniform(-12, 12)) + (90 if R.random() < .5 and n != 'board_paddle' else 0)) if not LAKE.buffer(1.2).contains(Point(*p)) and g(*p) < LEVEL + 1.6 else None
        elif R.random() < .5: p = cen + np.array([math.cos(R.uniform(0, 6.3)), math.sin(R.uniform(0, 6.3))]) * (math.sqrt(b.area) * .7 + 4); put(R.choice(['picnic_table', 'fire_bowl', 'kit/shed_small', 'kit/woodpile']), *p, R.uniform(0, 360)) if cov(*p) != WATER and STRIP.contains(Point(*p)) else None
        near_ = [hard[k] for k in HT.query(b.buffer(9), predicate='intersects') if hard[k].area < 900]; done = 0
        for d in sorted(near_, key=lambda p: p.distance(b)):                                                  # cars on the drive, nose to the house
            for _ in range(24):
                x, y = R.uniform(d.bounds[0], d.bounds[2]), R.uniform(d.bounds[1], d.bounds[3])
                if done > 1 or not d.contains(Point(x, y)) or math.dist((x, y), cen) > 24: continue
                h0 = head(cen[0] - x, cen[1] - y)
                for dh in (0, 25, -25, 50, -50, 75, -75, 90):
                    q = rect(x, y, h0 + dh, 2.1, 4.7)
                    if d.buffer(.5).contains(q) and not SOL.hit(q): SOL.add(q.buffer(.3)); BAYS.append(dict(x=round(x, 2), y=round(y, 2), heading=round((h0 + dh + R.choice([0, 180])) % 360, 1), length=5., width=2.5, kind='yard', car=R.random() < .7, seed=R.randrange(10 ** 6), lot=i, block='yards')); done += 1; break
        if b.distance(MAINROADS) < 60 and R.random() < .85:
            w = nearest_points(MAINROADS, b.centroid)[0]; o = np.array([b.centroid.x - w.x, b.centroid.y - w.y]); o /= np.hypot(*o); t = np.array([-o[1], o[0]])
            for k in (4, -4, 7, -7): 
                if put('mailbox', *(np.array([w.x, w.y]) + o * 3.95 + t * k), head(*-o)): box_ += 1; break
    print('mailboxes', box_, 'cars on drives', sum(b['block'] == 'yards' for b in BAYS))
def rect(x, y, h, w, l): dx, dy = way(h); return Polygon([(x + dx * l / 2 * a - dy * w / 2 * b, y + dy * l / 2 * a + dx * w / 2 * b) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
# ---- along the roads
def roadside():
    global BLOCK; R = random.Random(19); n_ = [0, 0, 0]
    for name, l, w, main in ROADS:
        BLOCK = 'poles'; inside = prep(STRIP)
        if l.length > 120 and (main or l.length > 260):                                                      # poles with three wires
            side = 1 if zlib.crc32(name.encode()) & 1 else -1; last = None; t = 14.
            while t < l.length - 6:
                P = None
                for dt, s in ((0, side), (4, side), (-4, side), (8, side), (-8, side), (0, -side), (5, -side), (-5, -side)):
                    c, a, b = l.interpolate(t + dt), l.interpolate(max(0, t + dt - 1)), l.interpolate(min(l.length, t + dt + 1)); m = math.hypot(b.x - a.x, b.y - a.y); u = ((b.x - a.x) / m, (b.y - a.y) / m); o = w / 2 + 1.9; x, y = c.x - u[1] * s * o, c.y + u[0] * s * o
                    if inside.contains(Point(x, y)) and not LAKE.buffer(1.5).contains(Point(x, y)) and not PONDS.contains(Point(x, y)) and put('pole_utility', x, y, head(-u[1], u[0])): P = (x, y, u, s); break
                if P and last and math.dist(P[:2], last[:2]) < 75:
                    for o, hz in ((-1.05, 10.42), (0, 11.12), (1.05, 10.42)): a, b = [(q[0] - q[2][1] * o, q[1] + q[2][0] * o) for q in (last, P)]; WIRES.append([round(a[0], 2), round(a[1], 2), hz, round(b[0], 2), round(b[1], 2), hz, round(R.uniform(.8, 1.2), 2), .008])
                    a, b = last, P; WIRES.append([round(a[0], 2), round(a[1], 2), 7.2, round(b[0], 2), round(b[1], 2), 7.2, round(R.uniform(.6, .9), 2), .018])
                n_[0] += bool(P); last = P; t += R.uniform(40, 47)
        if not main: continue
        BLOCK = 'walls'; t = 30.
        while t < l.length - 40:                                                                                # old field walls behind the verge, in runs with gaps
            run = R.uniform(24, 90); s = R.choice([-1, 1]); o = R.uniform(6.4, 8.2)
            for k in np.arange(0, run, 3.):
                if t + k > l.length - 3 or R.random() < .05: continue
                c, a, b = l.interpolate(t + k), l.interpolate(t + k - 1.5), l.interpolate(t + k + 1.5); m = math.hypot(b.x - a.x, b.y - a.y); u = ((b.x - a.x) / m, (b.y - a.y) / m); x, y = c.x - u[1] * s * o, c.y + u[0] * s * o
                if inside.contains(Point(x, y)) and cov(x, y) in (WOOD, MEADOW) and not LAKE.buffer(6).contains(Point(x, y)) and not PONDS.contains(Point(x, y)) and not any(p.distance(Point(x, y)) < 2.2 for p in HARD.geometries[HARD.query(Point(x, y).buffer(3))]): n_[1] += put('wall_field', x, y, head(-u[1], u[0]) if s < 0 else head(u[1], -u[0]))
            t += run + R.uniform(10, 140)
        BLOCK = 'roads'
        for s in (-1, 1):                                                                                       # guard rail where the ground falls away
            for t in np.arange(4, l.length - 4, 3.81 if 0 else RAIL):
                c, a, b = l.interpolate(t), l.interpolate(t - 1), l.interpolate(t + 1); u = ((b.x - a.x) / 2, (b.y - a.y) / 2); f = lambda o: (c.x - u[1] * s * o, c.y + u[0] * s * o); drop = g(c.x, c.y) - min(g(*f(8)), g(*f(10)))
                if inside.contains(Point(*f(9))) and drop > 2.3 and not any(l2.distance(Point(*f(4.6))) < w2 / 2 + 1 for n2, l2, w2, _ in ROADS if l2 is not l): n_[2] += put('guardrail', *f(4.05), head(u[1] * s, -u[0] * s))
    BLOCK = 'roads'; done = []
    for name, l, w, main in ROADS:                                                                             # stop signs where a paved or named way meets a main one; closed ends
        for end, k in ((Point(l.coords[0]), 1), (Point(l.coords[-1]), -1)):
            hit = next((l2 for n2, l2, w2, m2 in ROADS if l2 is not l and m2 and l2.distance(end) < 4), None); a = l.interpolate(7 if k > 0 else l.length - 7); d = (end.x - a.x, end.y - a.y); m = math.hypot(*d) or 1; d = (d[0] / m, d[1] / m)
            if hit is not None and l.length > 60 and not (hit.distance(end) < 4 and min(end.distance(Point(hit.coords[0])), end.distance(Point(hit.coords[-1]))) < 4 and main): e = l.interpolate(6.2 if k > 0 else l.length - 6.2); put('sign_stop', e.x - d[1] * (w / 2 + 1.3), e.y + d[0] * (w / 2 + 1.3), head(-d[0], -d[1]))
        x_ = l.intersection(EDGE); X = [p for p in getattr(x_, 'geoms', [x_]) if not x_.is_empty and p.geom_type == 'Point']; X += [Point(c) for c in (l.coords[0], l.coords[-1]) if EDGE.distance(Point(c)) < 1.5]
        if main: X += [Point(l.interpolate(k).coords[0]) for k in (0, l.length) if all(o is l or o.distance(l.interpolate(k)) > 6 for _, o, _, _ in ROADS)]
        for p in X:                                                                                             # where a road leaves the strip: a barrier 12 m before the rim
            if p.y > -9300 or p.distance(Point(LAND['joins'][0]['x'], LAND['joins'][0]['y'])) < 200 or l.length < 16: continue
            s = l.project(p); q = next((l.interpolate(s + k * 12) for k in (1, -1) if 0 < s + k * 12 < l.length and STRIP.contains(l.interpolate(s + k * 12)) and STRIP.contains(l.interpolate(s + k * 4))), None)
            if q is None or any(math.dist((q.x, q.y), e[1:]) < 9 for e in done): continue
            m = math.dist((p.x, p.y), (q.x, q.y)); put('sign_closed', q.x, q.y, head((q.x - p.x) / m, (q.y - p.y) / m), free=True); done.append((name, round(q.x, 1), round(q.y, 1)))
    print('poles', n_[0], 'wall pieces', n_[1], 'guard rails', n_[2], 'closed ends', done); return done
EDGE = unary_union([p.exterior for p in getattr(STRIP, 'geoms', [STRIP])]); RAIL = IT['guardrail']['size'][0]; HARD = shapely.STRtree([p for v in SURF.values() for p in v])
ABOUT = dict(format='as town/campus/out/campus.json; fields only of this file below', units='metres; x grows east, y grows SOUTH', placement='[model, x, y, heading, height above the ground, scale, seed, flags]; heading: compass way the front (-Y) looks, for boat/... the bow or outer end (+Y); things in the water carry the height that sets their zero at the lake level (docks, raft, buoys, reeds)', houses='[file in out/houses, x, y, height of its zero in game heights, turn clockwise in degrees]; x of the model is east, y north, before the turn', hidden='records of out/buildings.json that are not drawn, because the stretch of LAKE.md stands there', docks='{kind, p: line from bank to end, w: width, deck: height of the boards over the lake, head: a wider end piece 3.05 x 2.44, traced: seen on the 2025 picture}: walkable; tie the boat here', boats='{model, x, y, heading of the bow, use: drive (the boat one can take) or moored, tied: two points on the dock}; z = 0 of the boat at the lake level as in BOAT.md', water='draw the lake as this flat sheet at the level: it reaches 8 m under the bank, so the ground itself makes the water line (not at the dam)', swim='line of floats: people swim inside', clear='no tree of trees.bin inside these outlines', trees='extra trees, as in campus.json', areas='{kind: grass_long (with flowers) or grass_mown, p}', ends='[road, x, y] where a road of the strip ends in a barrier', spill='{a, b: ends of the crest, down: way of the water, top, foot: heights}: falling water of the dam', credit='USGS 3D Elevation Program (public domain); MassGIS, MassDOT, MassDEP, MassWildlife')
def main():
    gone, shorehouses, Z = friend(); L = docks(); L += [LineString(q2(d['p'])) for d in DOCKS if d['house'] == 'friend']; park(); yards(); shore(L); ends = roadside(); a, b, c, d = pl.APRON; dn = (c[0] - b[0], c[1] - b[1]); hs = [[h['id'], h['x'], h['y'], h['h'], 0] for h in HOUSES if h['id'] in BODY] + shorehouses
    import importlib.util; S = importlib.util.spec_from_file_location('dam', D + '/houses/dam.py'); K = importlib.util.module_from_spec(S); S.loader.exec_module(K); o = K.REC; hs += [['dam', *o['dam']['origin'], LEVEL, 0], ['culvert', *o['culvert']['origin'], round(g(*o['culvert']['origin']), 2), 0]]
    SHRUBS[:] = [s for s in SHRUBS if lk.height(s[1], s[2]) > LEVEL - .02]                                      # shrubs keep their feet dry
    out = dict(about=ABOUT, level=LEVEL, water=[flat2(p) for p in getattr(SHEET, 'geoms', [SHEET])], models={n: {k: v for k, v in IT[n].items() if k in ('file', 'part', 'size', 'tris', 'solid', 'skirt', 'lie', 'kind')} for n in sorted(USED)}, houses=hs, hidden=gone, placements=ITEMS, flats=FLATS, bays=BAYS, walks=WALKS, paths=PATHS, wires=WIRES, trees=EXTRA, shrubs=SHRUBS, docks=DOCKS, boats=BOATS, swim=SWIM, areas=AREAS, clear=[flat(p) for p in clearing], ends=ends, spill=dict(a=a, b=b, down=round(head(*dn), 1), top=LEVEL - .03, foot=round(LEVEL - 1.1, 2)))
    json.dump(out, open(OUT + '/lake.json', 'w'), separators=(',', ':')); from collections import Counter; print(len(ITEMS), 'things', len(SHRUBS), 'shrubs', len(BAYS), 'bays', len(WIRES), 'wires', len(hs), 'houses, hidden', gone, 'no room for', LOST, round(os.path.getsize(OUT + '/lake.json') / 1e6, 2), 'MB'); print(Counter(i[0] for i in ITEMS).most_common(60))
if __name__ == '__main__': main()
