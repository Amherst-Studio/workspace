"""Sixteen typical places and where to stand for them: at the edge of the street, across from a home, with a clear view.   town/geo/run.sh py ../streets/pick_views.py -> views.json"""
from base import *
B = cached('base', make); H = B['homes']; J = pickle.load(open(D + '/out/cache/all.pkl', 'rb')); C = np.array([h['g'].centroid.coords[0] for h in H]); at = shapely.STRtree([Point(c) for c in C]); BL = shapely.STRtree([r[1] for r in B['rec']]); TR = shapely.STRtree([Point(t[1], t[2]) for t in J['trees']]); IT = [i for i in J['placements'] if i[0] not in ('cover_low',)]; TH = shapely.STRtree([Point(i[1], i[2]) for i in IT]); RD = Tree(B['road']); PR = shapely.STRtree(B['prot']); walls = [Point(i[1], i[2]) for i in IT if i[0] == 'stone_wall']; WS = shapely.STRtree(walls); VEG = shapely.STRtree([Point(s[1], s[2]) for s in J['shrubs']]); SWK = shapely.STRtree([Polygon(pairs(w['p'])) for w in J['walks'] if w['kind'] == 'sidewalk']); GR = shapely.STRtree([LineString(pairs(f['p'])) for f in J['flats'] if f.get('street') and f['m'] == 'granite'])
far = lambda h: math.dist(h['g'].centroid.coords[0], CENTRE); y = lambda h, a, b: a <= h['year'] <= b; near = lambda h, q, r: math.dist(h['g'].centroid.coords[0], q) < r; ends = []
for r in B['roads']:
    if r['type'] in (1, 2, 3): ends += [r['line'].coords[0], r['line'].coords[-1]]
E_ = shapely.STRtree([Point(e) for e in ends]); dead = [e for e in ends if len(E_.query(Point(e), 'dwithin', 9)) == 1 and sum(r['line'].distance(Point(e)) < 5 for r in B['roads'] if r['type'] >= 1) == 1]; DE = shapely.STRtree([Point(e) for e in dead]); A = lambda h: h['town'] == 'amherst'; nh = lambda h, r=90: len(at.query(h['g'].centroid, 'dwithin', r)); walk = lambda h: len(SWK.query(h['g'], 'dwithin', 22)) > 0
WS_ = [r['line'] for r in B['roads'] if r['name'] == 'West Street' and 4000 < r['line'].centroid.y < 7000 and r['line'].centroid.x < -6000 and r['line'].length > 900]; COMMON = Polygon([*WS_[0].coords, *(WS_[1].coords if math.dist(WS_[0].coords[-1], WS_[1].coords[0]) < math.dist(WS_[0].coords[-1], WS_[1].coords[-1]) else WS_[1].coords[::-1])]).buffer(-7)     # the long green between the two lines of West Street
WANT = dict(old_village_street=lambda h: A(h) and y(h, 1840, 1925) and far(h) < 2000 and walk(h) and nh(h) > 8, granite_curb_street=lambda h: A(h) and y(h, 1880, 1945) and far(h) < 2300 and walk(h) and len(GR.query(h['g'], 'dwithin', 30)) > 2, subdivision_1960s=lambda h: A(h) and y(h, 1959, 1970) and nh(h) > 9 and far(h) > 1500, ranch_1950s=lambda h: h['style'] == 'ranch' and y(h, 1950, 1964) and nh(h) > 8, culdesac_1990s=lambda h: y(h, 1987, 2001) and len(DE.query(h['g'], 'dwithin', 45)) > 0 and nh(h) > 5,
    subdivision_1980s=lambda h: A(h) and y(h, 1978, 1989) and nh(h) > 7, new_homes=lambda h: h['year'] >= 2006 and nh(h) > 5, flats=lambda h: h['flat'] and h['stories'] >= 2 and h['area'] > 300, hadley_common=lambda h: not A(h) and 0 < h['year'] < 1950 and COMMON.distance(h['g']) < 40, hadley_village=lambda h: not A(h) and near(h, (-5700, 5600), 900) and 0 < h['year'] < 1950, farm_road_hadley=lambda h: not A(h) and h['yard'].area > 5000 and 0 < h['year'] < 1950 and nh(h) < 7 and near(h, (-5000, 0), 6500), farm_road_stone_wall=lambda h: A(h) and h['year'] > 0 and len(WS.query(h['yard'], 'dwithin', 3)) > 5, north_amherst=lambda h: near(h, (-1318, -2222), 700) and 0 < h['year'] < 1940, south_amherst=lambda h: near(h, (865, 5544), 700), cushman=lambda h: near(h, (740, -3050), 800), house_on_a_slope=lambda h: A(h) and h['yard'].area > 5000 and y(h, 1965, 1999) and nh(h) < 5)
out = {}; used = []
for n, f in WANT.items():
    I = [i for i, h in enumerate(H) if f(h) and not any(math.dist(C[i], u) < 350 for u in used)]; best = None; R = random.Random(zlib.crc32(n.encode())); R.shuffle(I)
    for i in I[:70]:
        g = H[i]['g']; c = Point(C[i]); dx, dy, dh = H[i]['door']
        if len(PR.query(g, 'dwithin', 30)): continue
        rd = RD.union(g, 70)
        if rd.is_empty: continue
        for a in range(-60, 61, 10):
            for d in (22, 28, 34, 42) if n != 'hadley_common' else (34, 42, 50):
                q = Point(turn(dx, dy, dh + a, 0, d)); e = rd.boundary.distance(q)
                if (not COMMON.contains(q) if n == 'hadley_common' else not rd.buffer(2.5).contains(q) or e > 2.6) or len(BL.query(q, 'dwithin', 7)) or len(VEG.query(q, 'dwithin', 5)) or len(TR.query(q, 'dwithin', 6.5)) or len(TH.query(q, 'dwithin', 4.5)): continue
                s = LineString([q, (dx + (q.x - dx) * .2, dy + (q.y - dy) * .2)])
                if len(BL.query(s, 'intersects')) or not s.is_valid: continue
                cone = Polygon([(q.x, q.y), turn(q.x, q.y, heading(q.x, q.y, dx, dy) - 26, 0, 55), turn(q.x, q.y, heading(q.x, q.y, dx, dy) + 26, 0, 55)]); th = [IT[k][0] for k in TH.query(cone, 'intersects')]; sc = 1.1 * len(set(th)) + .05 * len(th) + .5 * min(6, len(at.query(cone, 'intersects'))) - 2 * len(TR.query(s.buffer(3), 'intersects')) + (1.2 if 15 <= abs(a) <= 45 else 0) - .03 * abs(d - 30)
                if best is None or sc > best[0]: best = (sc, i, round(q.x, 1), round(q.y, 1))
    if best is None: print(n, len(I), 'nothing'); continue
    _, i, ex, ey = best; dx, dy, dh = H[i]['door']; out[n] = dict(eye=[ex, ey], at=[round(dx, 1), round(dy, 1)], aim=1.2); used.append(C[i]); print(n, len(I), round(best[0], 1), H[i]['year'], H[i]['style'], out[n])
# three places chosen by eye, where the search misses the point of the picture: the stone wall, the green in front of the houses, a street level with its yards
out['subdivision_1960s'] = dict(eye=[-1587.3, 6099.6], at=[-1602.9, 6076.4], aim=1.2); out['farm_road_stone_wall'] = dict(eye=[975.0, 5305.7], at=[992.9, 5334.6], aim=1.2); out['hadley_common'] = dict(eye=[-6707.0, 5624.2], at=[-6662.8, 5605.9], aim=1.4)
open(D + '/views.json', 'w').write('{' + ',\n '.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in out.items()) + '}\n')
