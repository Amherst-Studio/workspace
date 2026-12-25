"""The ground of the malls: town/geo/run.sh py ../malls/ground.py   Writes out/ground.npz (areas of walk, asphalt, lawn and street, and the map's cells to match) and out/ground.json
(the lots by name, and what each is for). The map knows only the drives and the buildings here: every lot, walk and yard is laid between them by the lists below. Run it first, once."""
import os, sys, json, math; os.environ.update(SITE='malls', RAW_GROUND='1'); D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../downtown')
import dt; from dt import *
D = HERE                                                                           # dt's own D is the downtown folder
from shapely.ops import nearest_points
from edges import safe
WIN = box(CORE[0] + 2, CORE[1] + 2, CORE[2] - 2, CORE[3] - 2)
def polys(g): return [p for p in (getattr(g, 'geoms', None) or [g]) if p.geom_type == 'Polygon' and p.area > .01] if not g.is_empty else []
def only(g): return shapely.union_all([p for q in (getattr(g, 'geoms', None) or [g]) for p in polys(q)])
def soft(g, r): return g.buffer(-r).buffer(2 * r).buffer(-r)                      # every corner gets the radius r, both ways
def B_(i): return next(b for k, b in BUILD.items() if k.endswith('_' + str(i)))
lines = [(LineString(list(zip(r[3][::2], r[3][1::2]))), r[1]) for r in ROADS if len(r[3]) > 3]
ROAD = {t: shapely.union_all([l.buffer(HALF[k]) for l, k in lines if k == t]) for t in range(5)}; ST = shapely.union_all([ROAD[t] for t in ROAD]); MAINS = shapely.union_all([ROAD[t] for t in (1, 2, 3, 4)])
BU = shapely.union_all([b.poly for b in LOCAL]); ST = only(ST.difference(BU.buffer(.1)))
FREE = [p for p in polys(WIN.difference(shapely.union(ST, BU)))]; FT = shapely.STRtree(FREE)
def face(x, y): return next(FREE[i] for i in FT.query(Point(x, y), 'within'))
def quad(x, y, h, w, l): return Polygon([turn(x, y, h, u * w / 2, v * l / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def pad(i, front=0, back=0, left=0, right=0):
    """Ground round a building, square with its front; left and right as seen from the street."""
    b = B_(i); (ax, ay), (bx, by) = b.front; h = heading(ax, ay, bx, by) + 90; mx, my = (ax + bx) / 2, (ay + by) / 2
    if b.poly.contains(Point(turn(mx, my, h, 0, .4))): h += 180
    q = [((x - b.x) * vec(h + 90)[0] + (y - b.y) * vec(h + 90)[1], (x - b.x) * vec(h)[0] + (y - b.y) * vec(h)[1]) for x, y in b.poly.exterior.coords]; u = [a for a, _ in q]; v = [a for _, a in q]
    return Polygon([turn(b.x, b.y, h, s, t) for s, t in ((min(u) - right, min(v) - back), (max(u) + left, min(v) - back), (max(u) + left, max(v) + front), (min(u) - right, max(v) + front))])
def beside(i, w, h=None, wide=70):
    """Strip w metres wide along the walls of a building, only those facing about h."""
    b = B_(i); out = []; r = list(shapely.geometry.polygon.orient(b.poly).exterior.coords)
    for a, c in zip(r, r[1:]):
        o = heading(*a, *c) + 90; o = o if not b.poly.contains(Point(turn((a[0] + c[0]) / 2, (a[1] + c[1]) / 2, o, 0, .2))) else o + 180
        if math.dist(a, c) > .3 and (h is None or abs((o - h + 180) % 360 - 180) < wide): out.append(Polygon([a, c, turn(*c, o, 0, w), turn(*a, o, 0, w)]))
    g = shapely.union_all(out); return only(g.buffer(w * .6, join_style=2).buffer(-w * .6, join_style=2).difference(b.poly))
FACING = lambda i: (lambda b: next(o % 360 for o in (heading(*b.front[0], *b.front[1]) + 90, heading(*b.front[0], *b.front[1]) - 90) if not b.poly.contains(Point(turn((b.front[0][0] + b.front[1][0]) / 2, (b.front[0][1] + b.front[1][1]) / 2, o, 0, .4)))))(B_(i))
# ---- lots: name, area, stores it serves, what it is, verge towards the drives (0 where the lot opens onto the lane before the store)
LOTS = []
def lot(name, g, stores, use, verge=3., rows=None, near=24, gates=(), step=75): LOTS.append(dict(name=name, g=g, stores=stores, use=use, verge=verge, rows=rows, near=near, gates=gates, step=step))
MALL, FARMS, DEPOT = 901191, 900839, 901587; A9 = 55.9                          # A9: heading of Route 9 and of the mall's long side
bend = Polygon([(-3205, 4040), (-3130, 3700), (-3600, 3500), (-3600, 4300), (-3230, 4100)])
lot('Hampshire Mall lot', face(-2598, 3503), [MALL], 'big', 4., A9 - 90, 30)
lot('Hampshire Mall west lot', face(-2891.5, 3852.5), [MALL], 'big', 3., A9, 30)
lot('Hampshire Mall rear lot', face(-2735, 3859.5).intersection(box(-2792, 3800, -2600, 3950)), [MALL], 'back', 4., A9 - 90, 14)
lot('Hampshire Mall east lot', face(-2504.5, 3729.5), [MALL], 'far', 5., A9 - 90, 10)
lot('Mountain Farms west lot', face(-3226.5, 3970).intersection(Polygon([(-3600, 3900), (-3330, 3990), (-3228, 3960), (-3192, 4030), (-3200, 4100), (-3600, 4300)])), [FARMS], 'big', 4., 343.5, 26)
lot('Mountain Farms lot', face(-3226.5, 3970).difference(Polygon([(-3600, 3900), (-3330, 3990), (-3228, 3960), (-3192, 4030), (-3200, 4100), (-3600, 4300)])), [FARMS], 'big', 4., 301, 26)
lot('Mountain Farms side lot', face(-3017.5, 3870).intersection(box(-3046, 3840, -2980, 3906)), [FARMS], 'side', 2.5, None, 0)
lot('Home Depot lot', face(-3047.5, 3436), [DEPOT], 'big', 4., 351, 24)
lot('Supermarket lot', face(-3164, 3453), [901557], 'big', 3., 351, 24)
lot('Hotel lot', face(-3205.5, 3495.5), [901435], 'small', 2.5, 351, 20)
for n, x, y, s, v in (('Auto repair forecourt', -3179, 3542, 901370, 1.5), ('Auto repair yard', -3190, 3574, 901370, 2), ('Strip shops west lot', -3110.5, 3515.5, 901407, 2), ('Restaurant lot', -3192.5, 3637, 901252, 0), ('Discount stores west', -3087.5, 3718, 901203, 0),
                      ('Discount stores east', -2980.5, 3639.5, 901267, 0), ('Bank lot', -3035.5, 3748, 901168, 0), ('Corner lot north', -3039, 3791, 901109, 0), ('Corner lot south', -3050, 3805, 901109, 0),
                      ('Restaurant lot west', -3424, 3846, 901100, 1.8), ('Warehouse lot', -2979.5, 4143.5, 900785, 2.5), ('Motel lot', -2438.5, 3339, 901591, 1.2), ('Motel row 1', -2441, 3249.5, 901591, 0), ('Motel row 2', -2419, 3250, 901591, 0), 
                      ('Mall road lot', -2910.5, 3659.5, 901300, 0), ('Nursing home lot', -2556, 3241, 901746, 2.5)): lot(n, face(x, y), [s], 'small', v, None, 0)
E29, E36, E80, E6, E22, E34, E77, E14 = [face(*p) for p in ((-2888, 3582.5), (-2968, 3487.5), (-3186.5, 3777.5), (-2673, 3264.5), (-2891, 3407.5), (-2907.5, 3508.5), (-2986, 3829), (-2624, 4126))]
lot('Grill lot', quad(-2684, 3444, A9, 38, 50).intersection(E29), [901441], 'small', 5., None, 0)
lot('Bank and grill lot', quad(-2776, 3548, A9, 40, 34).intersection(E29), [901412], 'small', 4., None, 0)
lot('Shops lot west', quad(-2886, 3585, A9, 36, 46).intersection(E29), [901340, 901300], 'small', 4., None, 0)
for n, x, y, s in (('Shops loop', -2834, 3598, 901340), ('Grill loop', -2748, 3467.5, 901441), ('Drive-through loop', -2844.5, 3458.5, 901460), ('Burger loop', -3201.5, 3658.5, 901252), ('Kiosk loop', -2986.5, 3711, 901201)): lot(n, face(x, y), [s], 'loop', 0, None, 0)
lot('Bank loop', pad(901412, 3, 9, 6, 9).intersection(face(-2805.5, 3497.5)), [901412], 'loop', 0, None, 0); lot('Strip shops lot', pad(901407, 0, 17, 12, 0).intersection(E36), [901407], 'small', 2.5, None, 0); lot('Store lot', pad(901387, 0, 4, 20, 14).intersection(E36), [901387], 'small', 2., None, 0)
lot('Plaza lot', pad(901330, 21, 0, 10, 10).intersection(E36), [901330], 'small', 7., None, 0); lot('Plaza service lane', pad(901330, 0, 9, 10, 10).intersection(E36), [901330], 'yard', 0, None, 0)
lot('Shop lot', pad(901440, 19, 5, 12, 5).intersection(E34), [901440], 'small', 3., None, 0); lot('Steakhouse lot', quad(-2868, 3408, 94, 46, 60).intersection(E22), [901507], 'small', 4., None, 0)
lot('Offices lot', pad(901621, 30, 0, 26, 0).intersection(E6), [901621], 'small', 3., None, 0); lot('Corner store lot', pad(901109, 21, 0, 16, 0).intersection(E77), [901109], 'small', 4., None, 0)
lot('Garage lot', pad(901171, 13, 9, 13, 17).intersection(E80), [901171], 'small', 4., None, 0); lot('Small shop lot', pad(901111, 6, 5, 0, 11).intersection(E80), [901111], 'small', 2., None, 0)
lot('Shop yard', pad(901094, 11, 13, 9, 9).intersection(E80), [901094], 'small', 2., None, 0); lot('Hotel front lot', pad(901026, 20, 0, 0, 24).intersection(E80), [901026], 'small', 1.5, None, 0)
lot('Brick rows lot', quad(-3336, 3946, 50.5, 62, 108).intersection(E80), [900995], 'small', 3., None, 0)
lot('Path store lot', pad(900885, 24, 0, 10, 4).intersection(E14), [900885], 'small', 3., None, 0); lot('Tyre garage lot', pad(901599, 14, 9, 13, 13).intersection(E14), [901599], 'small', 3., None, 0)
# ---- the backs and flanks of the big ones: paved from the wall to the ring drive
cut = Polygon([(-2894, 3790.4), (-2536, 3572.5), (-2300, 3600), (-2400, 4000), (-2950, 4000)]); inner = shapely.union_all([p for p in FREE if p.distance(B_(MALL).poly) < .2]); mallfront = only(inner.difference(cut))
lot('Hampshire Mall service yard', only(inner.intersection(cut).intersection(Polygon([(-2894, 3790.4), (-2500, 3664), (-2300, 3600), (-2400, 4000), (-2950, 4000)]))).intersection(shapely.union(box(-2835, 3650, -2400, 4000), box(-2870, 3830, -2800, 3900))), [MALL], 'yard', 0, None, 0)
FB = shapely.union_all([p for p in FREE if p.distance(B_(FARMS).poly) < .2 and p.area < 30000]); back_ = Polygon([(-3470, 4119), (-3447, 4186), (-3400, 4300), (-2990, 4100), (-2990, 3906), (-3006, 3904), (-3052, 3990), (-3150, 4060), (-3300, 4090)])
lot('Mountain Farms service yard', only(FB.intersection(back_)).buffer(-.01), [FARMS], 'yard', 0, None, 0)
DB = shapely.union_all([p for p in FREE if p.distance(B_(DEPOT).poly) < .2 and p.area < 20000]); lot('Home Depot yard', only(DB.intersection(shapely.union(box(-3200, 3260, -2940, 3322), box(-2985, 3260, -2940, 3378)))), [DEPOT], 'yard', 0, None, 0)
lot('Supermarket yard', pad(901557, 0, 0, 0, 0).buffer(11, join_style=2).intersection(face(-3357, 3645.5)).intersection(box(-3225, 3325, -3140, 3410)), [901557], 'yard', 0, None, 0)
# ---- walks: strips along the fronts, from the wall to the lane where the lane is near
WALKS = [('Mountain Farms front', only(FB.difference(back_).difference(box(-3046, 3840, -2980, 3906)))), ('Hampshire Mall front', shapely.union(mallfront.intersection(B_(MALL).poly.buffer(5.5, join_style=2)), mallfront.intersection(Polygon([(-2736, 3664), (-2694, 3637), (-2676, 3664), (-2716, 3700), (-2750, 3700)])))),
         ('Home Depot front', DB.intersection(beside(DEPOT, 16, 171, 60)).difference(box(-3000, 3380, -2940, 3420)))]
for i, w in ((901557, 3.2), (901330, 3.), (901407, 2.6), (901370, 1.8), (901203, 2.2), (901238, 2.2), (901267, 2.2), (901201, 2.), (901168, 2.), (901109, 2.6), (901460, 1.8), (901440, 2.), (901507, 2.2), (901441, 2.2), (901412, 1.8), (901340, 2.2), (901300, 2.), (901387, 1.8), (901252, 1.8), (901100, 1.8), (901026, 2.4),
             (901094, 2.), (901111, 1.8), (901171, 1.6), (900885, 2.4), (901599, 1.6), (901621, 2.4), (901017, 1.8), (900995, 1.8), (900974, 1.8), (900969, 1.6), (900785, 2.), (901591, 2.2)): WALKS.append((f'walk {i}', beside(i, w, FACING(i), 50)))
WALKS.append(('Hampshire Mall forecourt', mallfront.intersection(Polygon([(-2764, 3668), (-2738, 3648), (-2722, 3690), (-2744, 3696)]))))          # the main doors open onto paving, not onto lawn
for x, y, w in ((-2874.4, 3781.6, 4.4), (-2715.3, 3650.9, 4.4), (-2781.1, 3688.5, 5)): WALKS.append(('path to a door of the mall', mallfront.intersection(LineString([(x, y), turn(x, y, 325.9, 0, 40)]).intersection(next(p for p in FREE if p.buffer(.3).contains(Point(turn(x, y, 325.9, 0, .5))))).buffer(w / 2, cap_style=2))))
WALKS.append(('walk 901435', beside(901435, 2.4, FACING(901435), 50))); WALKS.append(('kiosk', B_(901284).poly.buffer(2.6, join_style=2)))
TRAIL = LineString([(-2991, 4083.4), (-2591, 3961.2)]); WALKS.append(('path to the bank', beside(901412, 1.8, FACING(901412) + 90, 30)))
MEND = [(-2854.3, 3760, 2.5), (-2567.6, 3248.4, 2), (-3137.6, 3322, 1.5), (-3192.2, 3587.5, 1.6), (-3233.6, 3794.8, 1.6), (-3300, 3889, 1.5), (-3385.1, 3914.2, 3)]
def rounded_corners(W, PAV, r=.75):
    """Corners of walks and lots get a radius, outward and inward ones, except at a wall. Lawn too narrow to mow is paved."""
    core = shapely.union(ST, BU); full = dict(quad_segs=12); sp = lambda a, b: only(safe(shapely.difference, a, b)); un = lambda *g: only(shapely.union_all([only(q) for q in g]))
    op = lambda g, r: g.buffer(-r, **full).buffer(r + .001, **full); cl = lambda g, r: g.buffer(r, **full).buffer(-r - .001, **full); near = lambda q, g: q.buffer(.02).intersection(g).area
    PAV = sp(PAV, box(-3132, 3199, -3118, 3204.5)); o = sp(box(-3046, 3837, -3040.5, 3844), core); W, PAV = sp(W, o), un(PAV, o)      # a wedge of asphalt behind a house; a strip of lawn between walk and lot
    for x, y, r1 in MEND:                                                       # places where an edge still has a jog: a wider radius, inside a circle only; the corners of that are rounded below
        D_ = Point(x, y).buffer(4.5, **full); hard = un(W, PAV, core); g = sp(un(op(cl(hard, r1), r1), core), core); h = only(hard.intersection(Point(x, y).buffer(12)));  new = sp(only(g.intersection(D_)), core); gone = sp(only(hard.intersection(D_)), un(new, core))
        walk = near(Point(x, y).buffer(.5), W) > near(Point(x, y).buffer(.5), PAV); PAV, W = sp(PAV, gone.buffer(.0015)), sp(W, gone.buffer(.0015)); more = sp(new, un(W, PAV, core)).buffer(.0015)
        if walk: W = sp(un(W, more), un(core, PAV))
        else: PAV = sp(un(PAV, more), un(core, W))
    for r in (r, r, .4, .25):
        hard = un(W, PAV, core); cut = [q for q in polys(sp(sp(hard, op(hard, r)), core)) if q.area > .002]
        if cut: c = un(*[q.buffer(.0015) for q in cut]); W, PAV = sp(W, c), sp(PAV, c)
        hard = un(W, PAV, core); add = [q for q in polys(sp(cl(hard, r), hard)) if q.area > .002 and q.distance(BU) > .1]; lawn = only(WIN.difference(hard)); add += [q for q in polys(sp(lawn, op(lawn, .34))) if q.area > .2]
        w = [q.buffer(.0015) for q in add if near(q, W) > near(q, PAV)]; W = sp(un(W, *w), core); PAV = sp(un(PAV, *[q.buffer(.0015) for q in add]), un(W, core))
        g = un(W, core); out = [q.buffer(.0015) for q in polys(sp(sp(g, op(g, r)), core)) if q.area > .002 and near(q, PAV) > 0]
        if out: o = un(*out); W = sp(W, o); PAV = sp(un(PAV, o), un(W, core))
        g = un(W, core); inn = [q.buffer(.0015).intersection(PAV) for q in polys(sp(cl(g, r), g).intersection(PAV)) if q.area > .002 and q.distance(BU) > .1]
        if inn: W = un(W, *inn); PAV = sp(PAV, W)
    PAV = sp(PAV, un(*[q.buffer(.002) for q in polys(sp(PAV, op(PAV, .32))) if q.area > .4 and any(q.distance(Point(p)) < 2 for p in ((-2776.3, 3508.1), (-3125.8, 3202.2)))]))      # two wedges thinner than a kerb is long
    keep = lambda g, a: un(*[p for p in polys(only(g.buffer(-.02).buffer(.02, join_style=2)).intersection(g)) if p.area > a]); return keep(W, 2), keep(PAV, 2)
def main():
    P = []
    for L in LOTS:
        near = shapely.union_all([B_(s).poly for s in L['stores']]).buffer(L['near']) if L['near'] else Polygon(); g = only(L['g'])
        if L['verge']: far = ST.difference(near); g = only(g.difference(far.buffer(L['verge'])))
        g = soft(g, 2.6 if L['use'] in ('big', 'far', 'back') else 2.2) if L['use'] != 'loop' else g; g = only(g.intersection(L['g'])); L['p'] = only(shapely.union_all([p for p in polys(g) if p.area > 40]))
    PAV = shapely.union_all([L['p'] for L in LOTS]); GATES = []
    # ways in: every lot opens to a drive, long ones every seventy metres or so
    road = lambda big: ROAD[0].difference(MAINS.buffer(.5)) if not big else ST
    def gate(p, q, w=7.4):
        h = heading(*p, *q); d = math.dist(p, q); GATES.append(quad((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, h, w, d + 2.4)); L['doors'].append([round(q[0], 2), round(q[1], 2), round(h, 1), w])
    for L in LOTS:
        L['doors'] = []
        if L['use'] == 'loop' or L['use'] == 'yard': continue
        for part in polys(L['p']):
            c = part.exterior; n = int(c.length); C = []; rd = road(False)
            if part.distance(rd) > 14: rd = road(True)
            for k in range(n):
                p = c.interpolate(k + .5); a, b = c.interpolate(max(0, k - 3.8)), c.interpolate(min(c.length, k + 4.8))
                if math.dist((a.x, a.y), (b.x, b.y)) < 8.4: continue
                h = heading(a.x, a.y, b.x, b.y) + 90; h = h if not part.contains(Point(turn(p.x, p.y, h, 0, .5))) else h + 180; e = LineString([(p.x, p.y), turn(p.x, p.y, h, 0, 15)]).intersection(rd)
                if e.is_empty: continue
                q = nearest_points(p, e)[1]; d = p.distance(q)
                if d < 1.2: continue                                             # open to the lane there: no mouth needed
                s = LineString([(p.x, p.y), (q.x, q.y)])
                if s.buffer(3.4).intersects(BU) or MAINS.distance(q) < 9 and rd is not ST: continue
                j = sum(1 for l, t in lines if t == 0 and l.distance(q) < 7.5); C.append((d + 3 * (j > 1) + abs(h - round(h)) * 0, (p.x, p.y), (q.x, q.y)))
            if not C: openly_ = part.exterior.intersection(ST.buffer(.6)).length > 6; openly_ or print('   no way in:', L['name'], round(part.area)); continue
            openly = part.exterior.intersection(ST.buffer(.3)).length > 7; want = 0 if openly and part.area < 3000 else max(1, round(part.exterior.length / L['step'])) if part.area > 1500 else 1; got = []
            for _ in range(want):
                D_ = [(d - 1.2 * min([60] + [math.dist(p, o) for o in got]) * .5, d, p, q) for d, p, q in C if all(math.dist(p, o) > 34 for o in got)]
                if not D_: break
                _, d, p, q = min(D_); gate(p, q); got.append(p)
    G_ = shapely.union_all(GATES) if GATES else Polygon(); allp = shapely.union_all([PAV, G_]).difference(BU)
    flare = only(shapely.union(allp, ST).buffer(1.9).buffer(-1.9).difference(shapely.union(allp, ST)).intersection(G_.buffer(3))); turnouts = shapely.union_all([p for p in polys(ST.buffer(3.6).buffer(-3.6).difference(ST).difference(MAINS.buffer(3))) if p.area < 45])        # mouths and the corners of the drives have real radii
    PAV = shapely.union_all([allp, flare, turnouts, TRAIL.buffer(1.5, cap_style=2), quad(-3096.2, 3298, 351, 6.4, 9).difference(BU)]); W = shapely.union_all([g for _, g in WALKS])
    # a walk is there where something leads to it
    W = only(W.intersection(WIN).difference(shapely.union(BU, ST))); PAV = only(PAV.intersection(WIN).difference(shapely.union_all([BU, ST, W])))
    W = shapely.union_all([p for p in polys(W.buffer(-.55, join_style=2).buffer(.55, join_style=2)) if p.area > 3])
    hard = shapely.union_all([PAV, W, ST, BU]); thin = only(hard.buffer(.55, join_style=2).buffer(-.55, join_style=2).difference(hard)); near_w = [p for p in polys(thin) if p.distance(W) < .05 and p.distance(PAV) > .05]
    W = only(shapely.union_all([W, *near_w])); PAV = only(shapely.union(PAV, thin).difference(shapely.union_all([W, BU, ST]))); PAV = only(PAV.buffer(-.3).buffer(.32, join_style=1).intersection(PAV)); PAV = shapely.union_all([p for p in polys(PAV) if p.area > 4])
    W, PAV = rounded_corners(W, PAV); W, PAV = [only(shapely.set_precision(only(g.simplify(.004)), .001)) for g in (W, PAV)]; PAV = only(PAV.difference(shapely.union_all([W, ST, BU]))); LAWN = only(WIN.difference(shapely.union_all([ST, BU, W, PAV])))
    K = KIND.copy(); r0, c0 = 0, 0; X, Y = np.meshgrid(X0 + (np.arange(K.shape[1]) + .5) / 2, Y0 + (np.arange(K.shape[0]) + .5) / 2)
    for g, k in ((WIN, OPEN), (PAV, PAVED), (W, WALK), (ST, STREET), (BU, BUILDING)):
        for p in polys(g): b = p.bounds; j0, j1, i0, i1 = [max(0, int(v)) for v in ((b[1] - Y0) * 2, (b[3] - Y0) * 2 + 2, (b[0] - X0) * 2, (b[2] - X0) * 2 + 2)]; m = shapely.contains_xy(p, X[j0:j1, i0:i1], Y[j0:j1, i0:i1]); K[j0:j1, i0:i1][m] = k
    os.makedirs(D + '/out', exist_ok=True); np.savez_compressed(D + '/out/ground.npz', kind=K, **{n: np.frombuffer(shapely.to_wkb(v), np.uint8) for n, v in (('walk', W), ('paved', PAV), ('lawn', LAWN), ('street', ST))})
    json.dump([dict(name=L['name'], use=L['use'], stores=[B_(s).id for s in L['stores']], rows=L['rows'], doors=L['doors'], p=[[[round(a, 2) for a in c] for c in p.exterior.coords] for p in polys(L['p'].intersection(PAV).buffer(-.05).buffer(.05))]) for L in LOTS], open(D + '/out/lots.json', 'w'))
    s = K != KIND; print('street cells changed', int(((KIND == STREET) != (K == STREET)).sum()), 'of', int((KIND == STREET).sum())); print({n: round(g.area) for n, g in (('walk', W), ('paved', PAV), ('lawn', LAWN), ('street', ST))}, len(GATES), 'ways in')
if __name__ == '__main__': main()
