"""What the layout of the malls needs beyond town/downtown/dt.py and fill.py: trees and shrubs, the lists written by ground.py and doors.py, rows of bays, curbs."""
import os, sys, json, math; os.environ['SITE'] = 'malls'; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../downtown']
import dt; from dt import *; import fill
D = HERE; FL = G + '/../flora/out3/'; FLORA = {n: json.load(open(f'{FL}{n}/tree.json')) for n in sorted(os.listdir(FL)) if os.path.exists(f'{FL}{n}/tree.json')}
LOTS = {L['name']: dict(L, g=shapely.union_all([Polygon(p) for p in L['p']])) for L in json.load(open(D + '/out/lots.json'))}; _d = json.load(open(D + '/out/doors.json')); DOORS, HELD = _d['doors'], _d['held']
def polys(g): return [p for p in (getattr(g, 'geoms', None) or [g]) if p.geom_type == 'Polygon'] if not g.is_empty else []
def B_(i): return next(b for k, b in BUILD.items() if k.endswith('_' + str(i)))
def doors(i, kind='door'): return [d for d in DOORS if d['b'].endswith('_' + str(i)) and d['kind'] == kind]
MALL, FARMS, DEPOT, MARKET = 901191, 900839, 901587, 901557
STB = SURF['street']; PAV = SURF['paved']; WLK = SURF['walk']; LAWN = SURF['lawn']; LT = shapely.STRtree(LAWN_ := polys(LAWN)); [shapely.prepare(p) for p in LAWN_]
def on_lawn(g): return any(LAWN_[i].contains(g) for i in LT.query(g))
class Mall(Plan):
    def __init__(s):
        super().__init__(3503); s.gates = []; s.trees, s.shrubs = [], []; s.dressed = set(); s.trunk = Grid(); s.R0 = random.Random(77)
        for h in HELD: s.solid.add(Polygon(h['p']).buffer(0), 'part of ' + h['b'])
        for d in DOORS:
            if d['kind'] == 'door': s.door(d['x'], d['y'], d['h'], 'shop' if d['src'] == 'model' else 'front', d['w'], 1.8, d['b'])
    def put(s, m, x, y, h=180., *a, **f):
        if m == 'young_tree':                                                   # the light trees of town/flora stand in for the downtown one
            T, k = TREES[(int(abs(x) * 3 + abs(y))) % len(TREES)]; return lone(s, T, x, y, k * s.R.uniform(.7, .95)) if s.beds.hit(Point(x, y).buffer(.3)) else s.tree(T, x, y, k * s.R.uniform(.75, 1.05), gap=4.5)
        return super().put(m, x, y, h, *a, **f)
    def island(s, pts, mat='mulch', curb='concrete_curb', tree=None, grow=()):
        g = Polygon(pts); s.beds.add(g, 'bed'); super().island(pts, mat, curb, tree, grow)
    def tree(s, name, x, y, k=1., wall=3.2, gap=5.5):
        """A tree of town/flora: it keeps off walls, lanes, wires' poles, lamps, and the open view of hand-made fronts."""
        T = FLORA[name]; c = Point(x, y); g = c.buffer(.28, quad_segs=2)
        if not (CORE[0] + 4 < x < CORE[2] - 4 and CORE[1] + 4 < y < CORE[3] - 4) or int(kind(x, y)) in (STREET, BUILDING, WALK) or any(LOCAL[q].poly.distance(c) < (max(wall, 6) if LOCAL[q].protected else wall) for q in BTREE.query(c.buffer(7))): return False
        if any(f.contains(c) for f in FRONTS) or s.solid.hit(g, .5, ) or s.zone.hit(g) or s.bayg.hit(g) or any(q.distance(c) < gap for q, _ in s.trunk.items_near(c, gap)): return False
        s.trunk.add(g, name); s.solid.add(g, 'a tree'); s.trees.append([name, round(x, 2), round(y, 2), round(s.R.uniform(0, 360), 1), round(T['height'] * k, 2), s.R.randrange(1 << 20)]); return True
    def shrub(s, name, x, y, h=None, k=1.):
        T = FLORA[name]; g = Point(x, y).buffer(.42, quad_segs=2)
        if int(kind(x, y)) in (STREET, BUILDING, WALK, PAVED) and not s.beds.hit(g) or s.solid.hit(g) or s.zone.hit(g) or T['height'] * k > .9 and any(f.intersects(g) for f in FRONTS) or any(LOCAL[q].protected and LOCAL[q].poly.distance(g) < 1.05 for q in BTREE.query(g.buffer(1.1))): return False
        s.solid.add(g, name); s.shrubs.append([name, round(x, 2), round(y, 2), round((s.R.uniform(0, 360) if h is None else h) % 360, 1), round(T['height'] * k, 2), s.R.randrange(1 << 20)]); return True
    beds = Grid()
    def bed(s, q, what='mulch', curb='concrete_curb'):
        """A raised island with its curb. what: mulch | grass | gravel"""
        s.island(q, what, curb); g = Polygon(q); s.solid.add(g, 'an island'); return g
def _near(s, g, d):
    b = g.bounds; I = {i for u in range(int((b[0] - d) // 8), int((b[2] + d) // 8) + 1) for v in range(int((b[1] - d) // 8), int((b[3] + d) // 8) + 1) for i in s.c.get((u, v), ())}; return [s.items[i] for i in I]
Grid.items_near = _near
TREES = [('red_maple_1', .62), ('sugar_maple_2', .5), ('elm_1', .5), ('red_maple_1', .5), ('paper_birch_1', .7), ('red_oak_1', .45)]
def rounded(x, y, h, w, l, r=.9, n=4):
    """Outline of an island w wide and l long with round corners."""
    r = min(r, w / 2 - .02, l / 2 - .02); out = []
    for cu, cv, a0 in ((w / 2 - r, l / 2 - r, 0), (w / 2 - r, -l / 2 + r, 90), (-w / 2 + r, -l / 2 + r, 180), (-w / 2 + r, l / 2 - r, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); out.append(turn(x, y, h, cu + r * math.sin(a), cv + r * math.cos(a)))
    return out
def along(l, step, start=0.):
    """Points every `step` metres on a line with the heading of the line there."""
    n = int((l.length - start) / step) + 1
    for i in range(n):
        t = start + i * step
        if t > l.length: return
        a, b = l.interpolate(max(0, t - .6)), l.interpolate(min(l.length, t + .6)); p = l.interpolate(t); yield p.x, p.y, heading(a.x, a.y, b.x, b.y)
def lines(g): return [l for q in (getattr(g, 'geoms', None) or [g]) for l in ([q] if q.geom_type == 'LineString' else [LineString(q.coords)] if q.geom_type == 'LinearRing' else lines(q) if hasattr(q, 'geoms') else [])] if not g.is_empty else []
def merged(g): m = shapely.line_merge(shapely.union_all(lines(g))) if lines(g) else g; return lines(m)

def lone(P, name, x, y, k):
    """A tree that stands in an island."""
    c = Point(x, y)
    if any(q.distance(c) < 4.5 for q, _ in P.trunk.items_near(c, 5)): return False
    P.trunk.add(c.buffer(.25, quad_segs=2), name); P.trees.append([name, round(x, 2), round(y, 2), round(P.R.uniform(0, 360), 1), round(FLORA[name]['height'] * k, 2), P.R.randrange(1 << 20)]); return True

def paving(P):
    """walks, lawn, beds and fill for out/malls.json, in the form of town/campus and town/downtown. The map has no paving here, so all of it is `fill` as well as `walks`; nothing old turns green."""
    walls = shapely.union_all([b.poly for b in LOCAL]).buffer(.06); C = [LineString(list(zip(f['p'][::2], f['p'][1::2]))).buffer(.2) for f in P.flats if f.get('curb') and f['h'] >= .06 and len(f['p']) > 3]; T = shapely.STRtree(C); out = []; b = box(*CORE); r = lambda p: [round(float(v), 3) for c in list(p.exterior.coords)[:-1] for v in c]
    def parts(g):                                                              # no holes: cut through each hole until there are none
        for p in polys(g):
            if p.area < .02: continue
            if not p.interiors: yield p; continue
            x = Polygon(p.interiors[0]).centroid.x; bb = p.bounds; yield from parts(p.intersection(box(bb[0] - 1, bb[1] - 1, x, bb[3] + 1))); yield from parts(p.intersection(box(x, bb[1] - 1, bb[2] + 1, bb[3] + 1)))
    for g, name in ((WLK, 'concrete'), (PAV, 'asphalt')):
        for i in range(int((CORE[2] - CORE[0]) / 48) + 1):
            for j in range(int((CORE[3] - CORE[1]) / 48) + 1):
                for p in parts(g.intersection(box(CORE[0] + 48 * i, CORE[1] + 48 * j, CORE[0] + 48 * i + 48, CORE[1] + 48 * j + 48))):
                    e = p.exterior.difference(walls); c = sum(e.intersection(C[k]).length for k in T.query(p)); up = e.length and c > .2 * e.length
                    out.append(dict(m=name, h=0, edge='curb' if up else 'plain', eh=.13 if up else 0, use='drive' if name == 'asphalt' and not p.within(TRAIL) else 'walk', p=r(p)))
    return dict(walks=out, lawn=[], beds=[], fill=[dict(m=w['m'], p=w['p']) for w in out])
TRAIL = LineString([(-2991, 4083.4), (-2591, 3961.2)]).buffer(1.7)
