"""What stands along the store fronts: benches, bins, ash urns, planters, rows of carts, bicycles, seasonal goods under the canopies, tables where food is sold; the fire lane at the curb."""
from kit import *; from fill import Along, side_walls
FOOD = {(FARMS, 'cafe'): [(-3100, 3862), (-3142, 3932), (-3182, 4000)]}
PLAIN = ('bench_walk', 'bin_twin', 'game/planter', 'ash_urn', 'game/planter', 'game/bench', 'game/litter_bin', 'rack_hoops', 'mums')
def wall_run(P, i, goods, step=5.5, faces=None, low=False, least=3.):
    """One thing after another along the front walls, never before a door."""
    B = B_(i); R = P.R; P.begin(f'front {i}'); bag = []; n = 0
    for w in side_walls(B, least):
        A = Along(P, B, w); m = w[5] / 2
        if int(kind(*A.at(m, 1.2))) != WALK and int(kind(*A.at(m * .4, 1.2))) != WALK and int(kind(*A.at(m * 1.6, 1.2))) != WALK: continue
        t = R.uniform(1.2, 2.5)
        while t < w[5] - 1:
            if not bag: bag = [list(g) if isinstance(g, tuple) else [g] for g in goods]; R.shuffle(bag)
            if int(kind(*A.at(t, 1.2))) == WALK:
                c = t
                for m in bag.pop():
                    if low and meta(m)['hi'][2] > 1.3: continue
                    f = dict(accent=R.choice(('#2f6f8f', '#8a3a2c', '#39424a'))) if m == 'bicycle' else {}
                    r = A.put(m, c, turn_=1.5, front=True, tries=(0, .5, 1.1, 1.8), **f)
                    if r is not None: n += 1; c = r + meta(m)['size'][0] * .5 + .55
                t = max(t, c)
            t += step * R.uniform(.7, 1.35)
    return n
def fire_lane(P, i):
    """Yellow curb line and stencilled words where the walk of a store meets the lane."""
    B = B_(i); P.begin(f'fire lane {i}'); R = P.R; near = B.poly.buffer(14); L = [l for l in merged(WLK.boundary.intersection(STB.buffer(.12)).intersection(near)) if l.length > 4]
    for l in L:
        s = l.simplify(.05); P.curb(list(s.coords), .13, .16, 'concrete_curb'); P.strip('paint_yellow', list(s.parallel_offset(.02, 'left').coords) if s.length > 1 else list(s.coords), .15, .1315, wear=.3)
        for x, y, h in along(l, 24, 9):
            o = h + 90 if int(kind(*turn(x, y, h + 90, 0, .8))) == STREET else h - 90; P.words('FIRE LANE', *turn(x, y, o, 0, .95), o + 180, .42, 'paint_yellow', wear=.35)
def tables(P, i, spots, umb=True):
    B = B_(i); P.begin(f'tables {i}'); R = P.R
    for x, y in spots:
        c = B.poly.exterior.interpolate(B.poly.exterior.project(Point(x, y))); w = min(side_walls(B, 1.2), key=lambda w: LineString([w[:2], w[2:4]]).distance(c)); A = Along(P, B, w); t = LineString([w[:2], w[2:4]]).project(c); k = 0
        for j in range(-3, 4):
            if A.put('game/cafe_set', t + j * 2.2, turn_=20, front=True, tries=(0, .4, -.4)) is not None: k += 1; umb and k % 2 and P.put('cafe_umbrella', *A.at(t + j * 2.2, 1.1), w[4], front=True, tight=-.9, clear=False)
        for j in (-4.2, 4.2): A.put('game/planter', t + j * 1.9, front=True)
def carts(P, i, n, m='cart_row'):
    """Rows of carts beside the doors, a few strays."""
    P.begin(f'carts {i}'); R = P.R; B = B_(i)
    for d in sorted(doors(i), key=lambda d: -d['w'])[:n]:
        for s in (-1, 1):
            for e in (0, .8, 1.6, 2.6, 4):
                if any(P.put(m, *turn(d['x'], d['y'], d['h'], s * (d['w'] / 2 + 1.2 + e), v), d['h'], front=True) for v in (2.7, 3.3, 4.2)): P.put(m, *turn(d['x'], d['y'], d['h'], s * (d['w'] / 2 + 1.95 + e), 2.8), d['h'], front=True); break
def run(P):
    fall = [('pumpkin_bin', 'mums'), ('flower_rack', 'mums'), ('pumpkin_bin', 'pumpkin_bin')]
    # Mountain Farms: grocer in the west, great store in the east, small shops between
    carts(P, FARMS, 6); tables(P, FARMS, [(-3190, 4015), (-3168, 3990), (-3128, 3915)]); print('farms', wall_run(P, FARMS, [*PLAIN, 'bench_walk', ('ash_urn', 'bench_walk'), *fall, ('propane_cage',), ('soil_pallets',), ('rack_hoops', 'bicycle')], 7))
    # the great hardware store: machines, grills, sacks, sheds and flowers out on the walk
    P.begin('hardware front'); B = B_(DEPOT); W = [w for w in side_walls(B, 6) if abs((w[4] - 171 + 180) % 360 - 180) < 30]; carts(P, DEPOT, 2)
    for w in W:
        A = Along(P, B, w); G_ = ['mower_row', 'grill_row', 'soil_pallets', 'flower_rack', 'mower_row', 'propane_cage', 'soil_pallets', 'flower_rack', 'pumpkin_bin', 'soil_pallets', 'grill_row', 'cart_row']; t = 3; k = 0
        while t < w[5] - 2: m = G_[k % len(G_)]; r = A.put(m, t, front=True, turn_=1, tries=(0, .6, 1.3), gap=.3); k += 1; t = (r or t) + meta(m)['size'][0] / 2 + meta(G_[k % len(G_)])['size'][0] / 2 + .7
        for d in doors(DEPOT):
            for s in (-1, 1): P.put('bollard_pipe', *turn(d['x'], d['y'], d['h'], s * (d['w'] / 2 + .5), 2.2), d['h'], front=True)
    for d in doors(DEPOT): P.hatch([turn(d['x'], d['y'], d['h'], u, v) for u, v in ((-3.2, 8.4), (3.2, 8.4), (3.2, 13.6), (-3.2, 13.6))], 'paint_yellow', wear=.35)
    # the Hampshire Mall is hand-made: only low things, a metre clear of its walls
    tables(P, MALL, [(-2722, 3676)], False); carts(P, MALL, 1); wall_run(P, MALL, ['bench_walk', 'bin_twin', 'mums', 'game/planter', 'rack_hoops', 'ash_urn', 'bench_slab'], 11, low=True)
    for i in (MALL, FARMS, DEPOT, MARKET, 901330, 901407): fire_lane(P, i)
    carts(P, MARKET, 1); wall_run(P, MARKET, [*fall, 'soil_pallets', 'propane_cage', 'bench_walk', 'bin_twin', 'flower_rack', 'ash_urn'], 5)
    shop = ['bench_walk', 'bin_twin', 'game/planter', 'mums', 'ash_urn', ('game/bike_rack', 'bicycle'), 'game/a_frame', 'game/news_boxes', 'game/litter_bin']; eat = ['game/cafe_set', 'game/planter', 'game/cafe_set', 'mums', 'game/litter_bin', 'game/a_frame', 'game/cafe_set', 'ash_urn']; stay = ['game/planter', 'bench_walk', 'mums', 'ash_urn', 'game/planter', 'game/litter_bin']; work = ['tyres', 'game/a_frame', 'air_pump', 'game/litter_bin', 'game/planter', 'propane_cage']
    for i in (901330, 901407, 901203, 901238, 901267, 901109, 901340, 901300, 901387, 901094, 901111, 900885): wall_run(P, i, shop, 4.5, low=B_(i).protected)
    for i in (901460, 901440, 901507, 901441, 901252, 901100, 901201): wall_run(P, i, eat, 3, low=B_(i).protected)
    for i in (901026, 901435, 901591, 901017, 900995, 900974, 900969, 901621, 901412, 901168, 901746): wall_run(P, i, stay, 5, low=B_(i).protected)
    for i in (901370, 901171, 901599, 900785): wall_run(P, i, work, 4.5)
    # bus stop on the lane before the Hampshire Mall and one at Mountain Farms
    P.begin('bus stops')
    for (x, y), i in (((-2768, 3660), MALL), ((-3205, 4040), FARMS)):
        l = min((l for l in merged(WLK.boundary.intersection(STB.buffer(.12))) if l.length > 14), key=lambda l: l.distance(Point(x, y))); s0 = l.project(Point(x, y)); done = False
        for e in (0, 4, -4, 8, -8, 13, -13, 20, -20, 28, -28):
            p = l.interpolate(min(max(4, s0 + e), l.length - 4)); a, b = l.interpolate(max(0, l.project(p) - 1)), l.interpolate(l.project(p) + 1); h = heading(a.x, a.y, b.x, b.y); o = h + 90 if int(kind(*turn(p.x, p.y, h + 90, 0, .8))) == STREET else h - 90
            for v in (1.6, 1.2, 2.1):
                if not done and P.put('bus_shelter', *turn(p.x, p.y, o, 0, -v), o, front=True): done = True; P.put('bus_stop', *turn(p.x, p.y, o, 3.0, -.6), o + 90, front=True); P.put('game/litter_bin', *turn(p.x, p.y, o, -2.8, -.9), o, front=True); P.words('BUS', *turn(p.x, p.y, o, 0, 1.5), h if abs((o - h - 90 + 180) % 360 - 180) > 90 else h + 180, .8, 'paint_yellow', wear=.3)
        print('bus stop', i, done)
