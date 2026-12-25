"""The small lots: banks, restaurants, garages, hotels, shops and offices between the malls; drive-through lanes; the rear and far lots of the Hampshire Mall."""
from kit import *; import fill; from fill import lot, refuse, rest, Along, side_walls, back; import big
_nb = fill.neighbours; fill.neighbours = lambda P, m, r0, c0: {k: v for k, v in _nb(P, m, r0, c0).items() if len(v) < 90}          # the great lots lie across a drive
def bounds(g, d=1.): b = g.bounds; return (b[0] - d, b[1] - d, b[2] + d, b[3] + d)
def run(P):
    for n, L in LOTS.items():
        if L['use'] not in ('small', 'side'): continue
        P.begin(n); B = next((b for b in LOCAL if b.id == L['stores'][0]), None)
        for q in sorted(polys(L['g']), key=lambda q: -q.area):
            if q.area < 130: continue
            if shapely.maximum_inscribed_circle(q).length < 8.2: kerb_rows(P, q, B, n); continue
            c = q.representative_point(); D = [d for d in DOORS if d['b'] == B.id and d['kind'] == 'door']; e = D[0] if D else dict(x=B.x, y=B.y)
            with only_here(q): lot(P, c.x, c.y, n if q.area > 400 else f'{n} {round(c.x)}', 'customers' if L['use'] == 'small' else 'staff', clip=bounds(q), blue=(e['x'], e['y']), park=.55, stops=False, sign=False, fence='none', bins=1 if q.area > 700 and 'Mall' not in n else 0)
        if q.area > 1: big.rim(P, n, lamps=False, hedge=.3, trees=11)
    for n, L in LOTS.items():
        if L['use'] == 'loop': B = next(b for b in LOCAL if b.id == L['stores'][0]); P.begin(n); [kerb_rows(P, q, B, n, 1) for q in polys(L['g']) if q.area > 60]
    # ---- the rear lot: staff on the first rows, trailers along the far edge; the east lot is hardly used: a camper, trailers, a driving school
    big.big(P, 'Hampshire Mall rear lot', full=.35, carts=False); big.big(P, 'Hampshire Mall east lot', full=.13, reserve=[quad(-2514.3, 3771, 146, 46, 19)], carts=False)
    P.begin('trailers'); R = P.R
    trailer_rank(P, (-2533, 3793.5), (-2487, 3762.6), 10, (2, 5, 6), .6)
    b = [b for b in P.bays if b['lot'] == 'Hampshire Mall east lot' and b['kind'] == 'car']; R.shuffle(b)
    for m, k in (('camper', 3), ('trailer_flat', 2), ('trailer_flat', 1)):          # each stands across empty bays, away from the parked cars
        for q in b:
            n = [o for o in P.bays if o['lot'] == q['lot'] and math.dist((o['x'], o['y']), (q['x'], q['y'])) < 5]; p = turn(q['x'], q['y'], q['heading'], 1.3 if k > 1 else 0, 0)
            if len(n) >= 3 and P.put(m, *p, q['heading'] + (0 if m == 'camper' else 90), clear=False, turn_=3):
                g = shapely.union_all(outline(m, *P.items[-1][1:4], 1)); P.bays[:] = [o for o in P.bays if o not in n or Polygon([turn(o['x'], o['y'], o['heading'], u * 1.3, v * 2.6) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).intersection(g).area < .02]
                for o in n: o['car'] = False
                b = [o for o in b if math.dist((o['x'], o['y']), p) > 25]; break
    c = next((o for o in b if not o['car']), None)
    if c: [P.put('cone', *turn(c['x'], c['y'], c['heading'] + 90, u * 5, -4 + v * .4), 0, clear=False) for u in range(-2, 3) for v in (-1, 1)]; P.put('barricade', *turn(c['x'], c['y'], c['heading'] + 90, 13, -4), c['heading'], clear=False)
    # ---- a tent of seasonal goods and a shed row on the Mountain Farms and Home Depot side
    drive_through(P)
def trailer_rank(P, a, b, n, skip=(), edge=.6, use='trailer_box'):
    """Marked slots for dropped trailers side by side along an edge, tails to it; the edge has the lot on its left hand. A slot is there only where all of it is paved."""
    h = heading(*a, *b); R = P.R; L = meta(use)['size'][1]; k = 0; ok = lambda t, v: int(kind(*turn(*a, h, -v, t))) == PAVED; step = min(4.3, math.dist(a, b) / n)
    for i in range(n):
        t = (i + .5) * step
        if not all(ok(t + e, v) for e in (-2, 2) for v in np.arange(edge + .1, edge + L + .6, 1.5)): continue
        for e in (-step / 2, step / 2): P.strip('paint_white', [turn(*a, h, -edge, t + e), turn(*a, h, -edge - L + 1, t + e)], .12, .004, wear=.5)
        if i not in skip: k += bool(P.put(use, *turn(*a, h, -edge - L / 2, t), h + 90 + (180 if R.random() < .3 else 0), turn_=1., clear=False))
    print('trailers', k, 'of', n); return k
def kerb_rows(P, q, B, name, most=4):
    """Bays along the edge of a pad that is served from the drive beside it: square where the pad is deep enough, slanted where it is not."""
    R = P.R; n = 0; P.area(name, 'parking'); E = []; door = min([(d['x'], d['y']) for d in DOORS if d['b'] == B.id] or [(B.x, B.y)], key=lambda d: Point(d).distance(q)); fill.mark(np.ones((1, 1), bool), 0, 0)
    for l in merged(q.exterior.intersection(STB.buffer(.25))):
        c = list(l.simplify(.35).coords); E += [(a, b) for a, b in zip(c, c[1:]) if math.dist(a, b) > 6.5]
    E.sort(key=lambda e: LineString(e).distance(Point(door))); free = q.difference(shapely.union_all([g for g, _ in P.solid.items_near(q, 1)] + [g for g, _ in P.zone.items_near(q, 1)])).buffer(.05)
    for a, b in E:
        if n >= most: break
        L = math.dist(a, b); h = heading(*a, *b); inn = h + 90 if q.contains(Point(turn((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h + 90, 0, .8))) else h - 90
        if inn == h + 90: a, b, h = b, a, (h + 180) % 360; inn = h - 90
        for back_, slant, deep in ((.9, 0, 5.2), (.15, 30, 5.85)):                 # a: tail line; noses `deep` farther in
            got = 0
            for cut in (.6, 3, 6, 9):
                if L - 2 * cut < 6: break
                p, r = [turn(*turn(*a, h, 0, t), inn, 0, back_ + deep) for t in (cut, L - cut)]; f = Polygon([turn(*p, inn, 0, -deep), turn(*r, inn, 0, -deep), r, p])
                if f.difference(free).area < .25 and not P.bayg.hit(f.buffer(-.1)) and not P.solid.hit(f):
                    m = int(math.dist(p, r) / (2.7 / math.cos(math.radians(slant)))); near = min((0, m - 1), key=lambda i: math.dist(turn(*p, h, 0, (i + .5) * 2.7), door)); sp = {}
                    if m > 5 and not n: sp = {near: 'accessible', near + (1 if near == 0 else -1): 'aisle'}
                    P.row(*p, *r, m, w=2.7, slant=slant, special=sp, stops=R.random() < .4, wear=R.uniform(.25, .5), park=.5, lot=name); got = 1; break
            if got: n += 1; break
    return n
class only_here:
    """fill.lot reads the paved cells: hide those of the neighbouring lots while one is laid out."""
    def __init__(s, g): s.g = g
    def __enter__(s):
        b = s.g.buffer(4).bounds; s.w = np.s_[int((b[1] - Y0) * 2):int((b[3] - Y0) * 2) + 1, int((b[0] - X0) * 2):int((b[2] - X0) * 2) + 1]; s.old = KIND[s.w].copy(); X, Y = np.meshgrid(X0 + (np.arange(s.w[1].start, s.w[1].start + s.old.shape[1]) + .5) / 2, Y0 + (np.arange(s.w[0].start, s.w[0].start + s.old.shape[0]) + .5) / 2); m = shapely.contains_xy(s.g.buffer(.3), X, Y); KIND[s.w][(s.old == PAVED) & ~m] = STREET
    def __exit__(s, *a): KIND[s.w] = s.old
def quad(x, y, h, w, l): return Polygon([turn(x, y, h, u * w / 2, v * l / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def drive_through(P):
    """Round banks and quick restaurants: arrows on the lane, clearance bar, menu board, order post, a dashed line, a yellow curb, low hedges between lane and road."""
    for i, name in ((901441, 'Grill loop'), (901460, 'Drive-through loop'), (901252, 'Burger loop'), (901412, 'Bank loop'), (901168, 'Bank lot'), (901201, 'Kiosk loop'), (901100, 'Restaurant lot west'), (901340, 'Shops loop')):
        B = B_(i); P.begin(f'drive-through {i}'); R = P.R; ring = B.poly.buffer(9.5, join_style=2).exterior; W = [w for w in side_walls(B) if w[6] != 'front']; food = i in (901441, 901460, 901252, 901100); eat = 0
        for w in W:
            A = Along(P, B, w); far = next((d for d in np.arange(1.2, 12, .25) if int(kind(*A.at(w[5] / 2, d))) == STREET), None)
            if far is None: continue
            P.strip('paint_yellow', [A.at(.3, far - .12), A.at(w[5] - .3, far - .12)], .14, .0045, wear=.35)
            for t in np.arange(3, w[5], 11): P.symbol('arrow', *A.at(t, far + 2.85), A.h, 1.0, wear=.35)
            if food and not eat and w[5] > 8 and far > 1.7:
                eat = 1; P.put('menu_board', *A.at(w[5] * .25, far - .75), w[4], front=True, clear=False); P.put('order_post', *A.at(w[5] * .25 + 2.6, far - .85), w[4], front=True, clear=False); P.words('ORDER', *A.at(w[5] * .25 + 1.5, far + 2.8), A.h, .5, wear=.35)
                P.put('clear_bar', *A.at(1.0, far + 1.1), A.h, front=True, clear=False)
            for t in np.arange(1.5, w[5] - 1, 4.5): P.put(R.choice(('bollard_pipe', 'game/planter', 'mums')), *A.at(t, max(1.4, far - .6)), w[4], front=True)
