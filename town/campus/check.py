"""Tests out/campus.json against the map:   town/geo/run.sh py ../campus/check.py [--list]      Exit 1 when anything fails. About a minute.
FAILS on: solid things inside a building, in a street lane, in the pond, on a drive, within 1 m of a hand-made building or in front of one; under 1.8 m of clear walk; a main door
without a walk; walks that end nowhere or have gaps; kinked edges; overlapping solids; floating or buried things; trees nearer than 3 m to a wall; over 120,000 near triangles in
any 100 m square (trees not counted, shrubs counted); missing models. LISTS lawns over 1,500 m2 with nothing on them and building sides over 15 m with bare grass against them.
It reads only the saved file, the map and the building records, not the shapes the plan was made from."""
import json, sys, time; from cm import *
import plan
from plan import meta, outline, base, FRONTS, PROT, MODEL, R4, FLORA, OWN, DT
from planting import OPENLAWN
from net import folded
T0 = time.time(); J = json.load(open(D + '/out/campus.json')); IT = J['placements']; bad = {}; note = {}; CUT = set()
def fail(k, *a): bad.setdefault(k, []).append(' '.join(str(v) for v in a))
def tag(i): return f'{i[0]} at ({i[1]:.1f}, {i[2]:.1f}) [{i[7].get("block")}]'
SOL = [(k, g) for k, i in enumerate(IT) for g in outline(i[0], i[1], i[2], i[3], i[5])]; ST = shapely.STRtree([g for _, g in SOL]); LOW = {'wheel_stop', 'manhole', 'drain', 'tactile', 'handhole', 'valve_box', 'tree_grate'}; tall = lambda i: meta(i[0])['hi'][2] > .12 and i[0] not in LOW
WK = [(w, Polygon(pairs(w['p']))) for w in J['walks']]; [fail('a walk outline is broken', w['m'], w['p'][:2]) for w, p in WK if not p.is_valid]; FP = [p.buffer(0) for w, p in WK if w['use'] == 'walk']; CP = [p.buffer(0) for w, p in WK if w['use'] == 'drive']; FT, CT = shapely.STRtree(FP), shapely.STRtree(CP)
SG = [p for g in parts(STREETS) for p in plan.tiles(g)]; SGT = shapely.STRtree(SG); area = lambda P, T_, g: sum(P[i].intersection(g).area for i in T_.query(g, 'intersects'))
def files():
    for m, v in J['models'].items():
        if m[:5] != 'game/' and not os.path.exists(f'{ROOT}/{v["file"]}') and not os.path.exists(DT + '/../../' + v['file']): fail('model missing', m)
        lim = dict(prop=(600, 60), wall=(600, 60), large=(2500, 250))[v['kind']]
        if m[:5] != 'game/' and (v['tris'][0] > lim[0] or v['tris'][1] > lim[1]): fail('model over its limit', m, v['tris'])
    [fail('unknown tree', t[0]) for t in J['trees'] + J['shrubs'] if t[0] not in FLORA]
def places():
    for k, g in SOL:
        i = IT[k]
        if not tall(i): continue
        for q in BTREE.query(g.buffer(1.0)):
            B = ALL[q]; d = B.poly.distance(g)
            if B.protected and d < .995: fail('too near a hand-made building', tag(i), f'{d:.2f} m from {B.id}')
            if B.poly.intersection(g).area > .02: fail('inside a building', tag(i), B.id)
        if any(f.intersection(g).area > .03 for f in FRONTS): fail('in front of a hand-made building', tag(i))
        if area(SG, SGT, g) > .02: fail('in a street lane', tag(i))
        if POND.intersection(g).area > .02: fail('in the pond', tag(i))
        if area(CP, CT, g) > .02 and i[7].get('block') not in ('parking', 'utilities'): fail('on a drive or lot', tag(i))
def overlaps():
    for k, g in SOL:
        s = affinity.scale(g, .86, .86) if g.length > 4.5 else g
        for b in ST.query(s, 'intersects'):
            if SOL[b][0] > k and 'bicycle' not in (IT[k][0], IT[SOL[b][0]][0]) and tall(IT[k]) and tall(IT[SOL[b][0]]) and s.intersection(affinity.scale(SOL[b][1], .86, .86) if SOL[b][1].length > 4.5 else SOL[b][1]).area > .004: fail('solid things overlap', tag(IT[k]), 'and', tag(IT[SOL[b][0]]))
    for t in J['trees']:
        c = Point(t[1], t[2]).buffer(.3)
        for b in ST.query(c, 'intersects'):
            if tall(IT[SOL[b][0]]) and IT[SOL[b][0]][0] != 'hammock': fail('a tree grows through something', t[0], t[1], t[2], tag(IT[SOL[b][0]]))
def seats():
    HI = [(f['h'], Polygon(pairs(f['p']))) for f in J['flats'] if f.get('raised') and f['h'] > .2]                                       # things in a high planter stand on its soil
    for i in IT:
        M = meta(i[0]); lo, hi = base(i[0], i[1], i[2], i[3], i[5]); lo -= i[4]; hi -= i[4]; top = max([h for h, g in HI if i[4] > .2 and g.distance(Point(i[1], i[2])) < .1] or [0]); lo += top; hi += top
        if lo < -(M['skirt'] * i[5] + .1): fail('floats', tag(i), f'{-lo:.2f} m, foot reaches {M["skirt"]:.2f}')
        if hi > (.2 if M['kind'] == 'large' else .17): fail('buried', tag(i), f'{hi:.2f} m')
def trees():
    for t in J['trees']:
        p = Point(t[1], t[2])
        for q in BTREE.query(p.buffer(3)):
            if ALL[q].poly.distance(p) < 2.995: fail('a tree nearer than 3 m to a wall', t[0], t[1], t[2], f'{ALL[q].poly.distance(p):.1f} m from {ALL[q].id}')
        if POND.distance(p) < 1: fail('a tree in the pond', *t[:3])
        if area(SG, SGT, p.buffer(.3)) + area(CP, CT, p.buffer(.3)) > .01: fail('a tree on a drive', *t[:3])
    for t in J['shrubs']:
        p = Point(t[1], t[2])
        for q in BTREE.query(p):
            if ALL[q].poly.contains(p): fail('a shrub in a building', *t[:3])
def walks():
    """Across every line people walk along, each half metre: the widest gap between solid things."""
    TR = [Point(t[1], t[2]).buffer(.28) for t in J['trees']]; TT = shapely.STRtree(TR); step_ = {}
    for p in J['paths']:
        if p['m'] == 'paint': continue
        l = LineString(pairs(p['p'])); near = [(SOL[i][1], ('item', SOL[i][0])) for i in ST.query(l.buffer(p['w'] / 2 + .6), 'intersects') if tall(IT[SOL[i][0]])] + [(TR[i], ('tree', int(i))) for i in TT.query(l.buffer(p['w'] / 2), 'intersects')]; k = np.arange(0, l.length, .5)
        for s in k:
            q = l.interpolate(s)
            if not any(FP[i].distance(q) < .12 for i in FT.query(q.buffer(.15))) and not any(P[i].distance(q) < .6 for P, T_ in ((CP, CT), (SG, SGT)) for i in T_.query(q.buffer(.7))) and AREA.buffer(-1).contains(q) and not any(ALL[i].poly.distance(q) < .4 for i in BTREE.query(q.buffer(.5))): fail('a gap in a walk', f'({q.x:.1f}, {q.y:.1f})')
            who = [t for g, t in near if g.distance(q) < p['w'] / 2 + .3]; c = [g for g, t in near if g.distance(q) < p['w'] / 2 + .3]
            if not c: continue
            a, b = l.interpolate(max(0, s - .4)), l.interpolate(min(l.length, s + .4)); h = heading(a.x, a.y, b.x, b.y); e = LineString([turn(q.x, q.y, h, -5, 0), turn(q.x, q.y, h, 5, 0)]); w = unary_union([FP[i].intersection(e) for i in FT.query(e, 'intersects')]); w = [v for v in parts(linemerge(w) if w.geom_type == 'MultiLineString' else w, 'LineString') if v.distance(q) < .3]
            if not w: continue
            was = max(v.length for v in w); free = max([u.length for v in w for u in parts(v.difference(unary_union(c)), 'LineString')] or [0])
            if free < min(1.8, was - .03): step_[(p['p'][0], p['p'][1])] = (free, q.x, q.y); CUT.update(who)
    for f, x, y in step_.values(): fail('less than 1.8 m of clear walk', f'({x:.1f}, {y:.1f}) {f:.2f} m')
def ends():
    C = {}; key = lambda a: (round(a[0] * 2), round(a[1] * 2)); ls = [LineString(pairs(p['p'])) for p in J['paths']]; tr = shapely.STRtree(ls); dr = shapely.STRtree([Point(d['x'], d['y']) for d in J['doors']])
    [fail('a walk doubles back on itself', *[round(v, 1) for v in p['p'][:2]]) for p in J['paths'] if p['m'] != 'paint' and not len(dr.query(LineString(list(zip(p['p'][::2], p['p'][1::2]))).buffer(2.6), 'intersects')) and folded(list(zip(p['p'][::2], p['p'][1::2])))]
    for i, l in enumerate(ls):
        for c in (l.coords[0], l.coords[-1]):
            q = Point(c)
            if any(j != i and ls[j].distance(q) < .3 for j in tr.query(q.buffer(.4))) or l.is_ring: continue
            if any(P[k].distance(q) < 1.6 for P, T_ in ((CP, CT), (SG, SGT)) for k in T_.query(q.buffer(1.7))) or len(dr.query(q.buffer(3.4), 'intersects')) or any(ALL[k].poly.distance(q) < 2.2 for k in BTREE.query(q.buffer(2.3))): continue
            near = min((P[k] for P, T_ in ((CP, CT), (SG, SGT)) for k in T_.query(q.buffer(3))), key=lambda g: g.distance(q), default=None)                         # led to the kerb by the rounding of the edge
            if near is not None and near.distance(q) < 2.9 and LineString([q, shapely.ops.nearest_points(near, q)[0]]).difference(unary_union([FP[k].buffer(.1) for k in FT.query(q.buffer(3))])).length < .3: continue
            if any(w['edge'] in ('soldier course', 'brick band') and p.distance(q) < 2.6 for w, p in WK) or not box(X0 + 8, Y0 + 8, X1 - 8, Y1 - 8).contains(q): continue
            fail('a walk ends nowhere', f'({q.x:.1f}, {q.y:.1f})')
    for d in J['doors']:
        q = Point(turn(d['x'], d['y'], d['heading'], 0, .8))
        if d['kind'] == 'main' and AREA.contains(q) and min([FP[i].distance(q) for i in FT.query(q.buffer(2))] + [CP[i].distance(q) for i in CT.query(q.buffer(2))] + [SG[i].distance(q) for i in SGT.query(q.buffer(2))] + [9]) > 1.0 and not model_floor(q): fail('a main door without a walk', d['building'], d['x'], d['y'])
def whole():
    """All the ground that was planned is in the file."""
    from shape import SH
    for n, g, F in (('walks and plazas', unary_union([*SH['walk'].values(), SH['plaza']]), FP), ('lots and drives', unary_union([SH['lot'], SH['drive']]), CP)):
        a, b = g.area, sum(p.area for p in F)
        if b < a * .997: fail('paving missing from the file', n, f'{a - b:.0f} of {a:.0f} m2')
def joined():
    """Every main door must lie on paved ground that hangs together with a street."""
    g = parts(unary_union([p.buffer(.08) for p in FP + CP] + [STREETS])); t = shapely.STRtree(g); sub = {i for i, p in enumerate(g) if p.intersection(STREETS).area > 200}
    court = [p for p in parts(AREA.difference(unary_union([b.poly for b in ALL]))) if p.area < 1500]                             # a door on a closed courtyard only needs its own paving
    for d in J['doors']:
        q = Point(turn(d['x'], d['y'], d['heading'], 0, .8))
        if any(p.contains(q) for p in court): continue
        if d['kind'] == 'main' and AREA.contains(q) and not any(g[i].distance(q) < 1.0 for i in t.query(q.buffer(1)) if i in sub) and not model_floor(q): fail('a main door cut off from the walks', d['building'], d['x'], d['y'])
def model_floor(q): return (MODEL[int((q.y - Y0) * R4) - 3:int((q.y - Y0) * R4) + 4, int((q.x - X0) * R4) - 3:int((q.x - X0) * R4) + 4] == 2).any()
def kinks():
    """Edges of the whole paved ground: a spike, or a zigzag of short pieces."""
    g = unary_union([p.buffer(.03) for p in FP + CP]).buffer(-.03)
    wall = lambda v: any(ALL[t].poly.distance(Point(v)) < 1. for t in BTREE.query(Point(v).buffer(1.1)))                              # against a building the wall is the edge
    for p in parts(g):
        for r in (p.exterior, *p.interiors):
            c = np.array(LineString(r.coords).simplify(.04).coords)[:-1]
            if len(c) < 4: continue
            a, b = np.roll(c, 1, 0) - c, np.roll(c, -1, 0) - c; la, lb = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1); an = np.degrees(np.arccos(np.clip((a * b).sum(1) / np.maximum(la * lb, 1e-9), -1, 1))); s = np.sign(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
            for i in np.flatnonzero((an < 22) & (la > .4) & (lb > .4)): AREA.buffer(-2).contains(Point(c[i])) and not wall(c[i]) and fail('a spike in an edge', f'({c[i][0]:.1f}, {c[i][1]:.1f}) {an[i]:.0f} degrees')
            z = (an < 125) & (la < .8) & (np.roll(an, 1) < 125) & (np.roll(s, 1) != s); m = z & np.roll(z, 1)
            for i in np.flatnonzero(m): wall(c[i]) or fail('a zigzag in an edge', f'({c[i][0]:.1f}, {c[i][1]:.1f})')
def triangles():
    X = np.array([[i[1], i[2], J['models'][i[0]]['tris'][0]] for i in IT] + [[t[1], t[2], FLORA[t[0]]['tris'][0]] for t in J['shrubs']]); worst = (0, 0, 0)
    for x in range(int(X0), int(X1), 25):
        for y in range(int(Y0), int(Y1), 25):
            t = int(X[(X[:, 0] >= x) & (X[:, 0] < x + 100) & (X[:, 1] >= y) & (X[:, 1] < y + 100), 2].sum()); worst = max(worst, (t, x, y))
            if t > 120000: fail('too many triangles', f'{t} in the 100 m square at ({x}, {y})')
    note['most near triangles in a 100 m square, trees not counted'] = [f'{worst[0]} at ({worst[1]}, {worst[2]})']
def empty():
    """Lawn: ground that is not paved, built or water, cut where it is narrower than 5 m. Empty: over 1,500 m2 of it more than 9 m from any tree, shrub, bed or thing."""
    fl = [Polygon(pairs(f['p'])) for f in J['flats'] if f.get('bed')]; pave = unary_union(FP + CP + [STREETS, BUILT, POND]); free = ~raster(pave); free[:6] = free[-6:] = False; free[:, :6] = free[:, -6:] = False; used = ~free
    for x, y in [(i[1], i[2]) for i in IT if tall(i)] + [(t[1], t[2]) for t in J['trees'] + J['shrubs']]:
        j, i = int((y - Y0) * 2), int((x - X0) * 2); 0 <= j < used.shape[0] and 0 <= i < used.shape[1] and used.__setitem__((j, i), True)
    only = np.zeros_like(used)
    for x, y in [(i[1], i[2]) for i in IT if tall(i)] + [(t[1], t[2]) for t in J['trees'] + J['shrubs']]: only[min(used.shape[0] - 1, max(0, int((y - Y0) * 2))), min(used.shape[1] - 1, max(0, int((x - X0) * 2)))] = True
    m = free & (ND.distance_transform_edt(~only) > 18); l, n = ND.label(ND.binary_opening(m, iterations=4)); L = []
    for k, s in enumerate(ND.find_objects(l), 1):
        a = (l[s] == k).sum() / 4
        if a > 1500: q = np.argwhere(l[s] == k).mean(0); x, y = X0 + (s[1].start + q[1]) / 2, Y0 + (s[0].start + q[0]) / 2; nm = next((n_ for n_, g in OPENLAWN if g.buffer(12).contains(Point(x, y))), None); L.append(f'{a:.0f} m2 around ({x:.0f}, {y:.0f})' + (f': left open on purpose, {nm}' if nm else ''))
    note['open lawns over 1,500 m2'] = L; note['bare building sides over 15 m'] = B_ = []; beds = shapely.STRtree(fl + [Point(t[1], t[2]).buffer(.8) for t in J['shrubs']] + [g for k, g in SOL if tall(IT[k])]); G_ = beds.geometries
    for B in ALL:
        if not AREA.buffer(-6).contains(B.poly.centroid) or B.poly.area < 90: continue
        C = list(B.poly.simplify(.35).exterior.coords)
        for a, b in zip(C, C[1:]):
            q = math.dist(a, b)
            if q < 15: continue
            h = heading(*a, *b) + 90; mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; h = h if not B.poly.contains(Point(turn(mx, my, h, 0, .5))) else h + 180; n_ = int(q); bare = 0
            for t in range(n_):
                x, y = a[0] + (b[0] - a[0]) * (t + .5) / n_, a[1] + (b[1] - a[1]) * (t + .5) / n_; p = Point(turn(x, y, h, 0, 1.9)); j, i = int((p.y - Y0) * 2), int((p.x - X0) * 2)
                if not (0 <= j < free.shape[0] and 0 <= i < free.shape[1]) or not free[j, i] or MODEL[j * 2:j * 2 + 2, i * 2:i * 2 + 2].any(): continue
                bare += not len(beds.query(p.buffer(1.7), 'intersects'))
            if bare > 15: B_.append(f'{B.id}{" (hand-made: left as it is)" if B.protected else ""}, {bare} of {q:.0f} m near ({mx:.0f}, {my:.0f})')
if __name__ == '__main__':
    for f in (files, places, overlaps, seats, trees, walks, ends, whole, joined, kinks, triangles, empty):
        t = time.time(); f(); '--time' in sys.argv and print(f'  {f.__name__} {time.time() - t:.1f} s', flush=True)
    print(f'{len(IT)} things ({len(SOL)} solid parts), {len(J["trees"])} trees, {len(J["shrubs"])} shrubs, {len(J["walks"])} pieces of paving, {sum(LineString(pairs(p["p"])).length for p in J["paths"]) / 1000:.1f} km of walk, {len(J["bays"])} bays, {len(J["doors"])} doors, {len(J["flats"])} flat shapes')
    for k, v in note.items(): print(f'{k}: {len(v) if not k.startswith("most") else v[0]}'); k.startswith('most') or [print('   ', a) for a in (v if '--list' in sys.argv else v[:25])]
    for k, v in bad.items(): print(f'FAIL {k}: {len(v)}'); [print('   ', a) for a in (v if '--list' in sys.argv else v[:8])]
    print('ok' if not bad else f'{sum(map(len, bad.values()))} failures', f'({time.time() - T0:.0f} s)'); sys.exit(bool(bad))
