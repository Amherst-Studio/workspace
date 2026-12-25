"""Tests what is saved in out/streets.json and out/squares against the map.   town/geo/run.sh py ../streets/check.py [--list]      Exit 1 when anything fails. About a minute and a half, four processes.
Must be 0: ground or things of ours in a building, on a street, in water, on a protected site, in the finished parts of the towns; a drive on another drive; ground paved twice; solid things
in one another, on a walk or on a drive; trees nearer than 3 m to a wall; over 60,000 near triangles in any 100 m square (5 m steps, shrubs counted, trees not); a home whose door cannot be
reached on foot from the street over paved ground, with hedges, walls, fences and everything else solid in the way; missing or heavy models; a word that has no place here.
It reads the saved files, the map, the records and the survey's water and streets (base.py), not the plans the ground was made from."""
import re, time
from concurrent.futures import ProcessPoolExecutor
from base import *
T0 = time.time(); B = cached('base', make); Z = Scan(); TOL = .03                                                       # m2: coordinates are rounded to the centimetre
def read():
    J = json.load(open(D + '/out/streets.json')); A = {k: [] for k, v in J.items() if isinstance(v, list)}; A['streets'] = J['streets']; A['squares'] = J['squares']
    for q in J['squares']:
        S = json.load(open(f'{D}/out/{q["file"]}'))
        for k in A:
            if k not in ('squares',): A[k] += S.get(k, [])
    A['models'] = J['models']; A['about'] = J['about']; return A
J = read(); IT = J['placements']; FLO = {n: json.load(open(f'{T}/flora/out3/{n}/tree.json')) for n in os.listdir(T + '/flora/out3') if os.path.exists(f'{T}/flora/out3/{n}/tree.json')}
WG = [Polygon(pairs(w['p'])) for w in J['walks']]; WT = shapely.STRtree(WG); SOL = []; TAG = []
for n, i in enumerate(IT):
    M = J['models'][i[0]]
    for a, b, c, d in M['solid']: SOL.append(Polygon([turn(i[1], i[2], i[3], -u * i[5], -v * i[5]) for u, v in ((a, c), (b, c), (b, d), (a, d))])); TAG.append((i[0], i[1], i[2]))
for s in J['shrubs']: SOL.append(Point(s[1], s[2]).buffer(.3, quad_segs=2)); TAG.append((s[0], s[1], s[2]))
ST = shapely.STRtree(SOL); BG = [r[1] for r in B['rec']]; FORB = dict(building=BG, street=B['road'], water=B['water'], site=B['site'], done=DONE)
NOWALK = {'pumpkins'}
def cross(G, name, F, tol):
    """Areas of G inside the shapes F."""
    t = shapely.STRtree(F); a, b = t.query(G, 'intersects'); Ga, Fb = np.array(G, dtype=object)[a], np.array(F, dtype=object)[b]; ar = shapely.area(shapely.intersection(Ga, Fb)); k = ar > tol; return [(name, int(x), round(float(v), 2)) for x, v in zip(a[k], ar[k])]
def self_(G, tol, same=None):
    t = shapely.STRtree(G); a, b = t.query(G, 'intersects'); k = a < b; a, b = a[k], b[k]; Ga = np.array(G, dtype=object); ar = shapely.area(shapely.intersection(Ga[a], Ga[b])); k = ar > tol; return [(int(x), int(y), round(float(v), 2)) for x, y, v in zip(a[k], b[k], ar[k])]
def t_ground(name):
    if name == 'site':                                                                                                 # a recorded sidewalk may go on in the street land before a protected house: within 6 m of the street, over 1 m from its walls
        P = shapely.STRtree(B['prot']); R = shapely.STRtree(B['road']); o = [f'{J["walks"][n]["kind"]} under 1 m from a protected building at {J["walks"][n]["p"][:2]}' for n in np.unique(P.query([g if w['kind'] == 'sidewalk' else Point() for g, w in zip(WG, J['walks'])], 'dwithin', .99)[0])]
        for _, n, v in cross(WG, name, FORB[name], TOL):
            w = J['walks'][n]
            if w['kind'] == 'sidewalk' and w['src'] == 'recorded':
                near = unary_union([B['road'][i] for i in R.query(WG[n], 'dwithin', 7)]).buffer(6.05); v = round(unary_union([q for q in B['site'] if q.intersects(WG[n])]).intersection(WG[n]).difference(near).area, 2)
                if v <= TOL: continue
            o.append(f'{w["kind"]} in {name}: {v} m2 at {w["p"][:2]}')
        return o
    return [f'{J["walks"][n]["kind"]} in {name}: {v} m2 at {J["walks"][n]["p"][:2]}' for _, n, v in cross(WG, name, FORB[name], TOL)]
def t_zones(name):
    r = [(z['m'], z['p']) for z in J['zones']] + [('old paving', z['p'] if isinstance(z, dict) else z) for z in J['lawn']]; Z = [Polygon(pairs(p)).buffer(0) for _, p in r]
    return [f'colour {r[n][0]} in {name}: {v} m2 at {r[n][1][:2]}' for _, n, v in cross(Z, name, FORB[name], TOL)]
def t_slack(_):
    """The outline of the streets moves by up to 5 mm with the version of the geometry library: nothing of ours is nearer than 2.5 cm."""
    r = [(z['m'], z['p']) for z in J['zones']] + [('old paving', z['p'] if isinstance(z, dict) else z) for z in J['lawn']] + [('rim', f['p']) for f in J['flats'] if f.get('rim')]; Z = list(WG) + [Polygon(pairs(p)).buffer(0) for _, p in r]; T_ = [w['kind'] for w in J['walks']] + [a for a, _ in r]; P_ = [w['p'] for w in J['walks']] + [p for _, p in r]
    return [f'{T_[n]} under 2.5 cm from the street: {v} m2 at {P_[n][:2]}' for _, n, v in cross(Z, 'street', [g.buffer(.025) for g in B['road']], TOL)]
def t_looks(_): return [f'a walk of road asphalt at {w["p"][:2]}' for w in J['walks'] if w['use'] == 'walk' and w['m'] in ('asphalt', 'asphalt_new')] + [f'no lightness for {m}' for m in sorted({w['m'] for w in J['walks']} - set(json.load(open(D + '/out/streets.json'))['about']['surfaces']))]
def t_things(name):
    F = FORB[name]; o = [f'{TAG[n][0]} in {name} at ({TAG[n][1]:.1f}, {TAG[n][2]:.1f}) {v} m2' for _, n, v in cross(SOL, name, F, .02)]
    if name == 'building':
        P = shapely.STRtree(B['prot']); o += [f'{TAG[n][0]} under 1 m from a protected building' for n in np.unique(P.query(SOL, 'dwithin', .99)[0])]; tr = [Point(t[1], t[2]) for t in J['trees']]; o += [f'a tree under 3 m from a wall at {J["trees"][n][1:3]}' for n in np.unique(shapely.STRtree(BG).query(tr, 'dwithin', 2.99)[0])]
    tr = [Point(t[1], t[2]).buffer(.3) for t in J['trees']]; o += [f'a tree in {name} at {J["trees"][n][1:3]}' for _, n, v in cross(tr, name, F, .02)]; return o
def t_twice(_):
    o = []
    for x, y, v in self_(WG, .06):
        k = {J['walks'][x]['kind'], J['walks'][y]['kind']}; o.append(f'{"a drive on a drive" if k <= {"drive", "lot"} else "paved twice"}: {" / ".join(sorted(k))} {v} m2 at {J["walks"][x]["p"][:2]}')
    return o
def t_solid(_):
    s = [shapely.affinity.scale(g, .88, .88) if g.length > 4.5 else g for g in SOL]; o = [f'{TAG[x][0]} in {TAG[y][0]} at ({TAG[x][1]:.1f}, {TAG[x][2]:.1f})' for x, y, v in self_(s, .012)]; H_ = np.array(['hedge' in t[0] for t in TAG]); o = [q for q in o if not (q.startswith('shrub_hedge') and 'in shrub_hedge' in q)]
    o += [f'{TAG[n][0]} on a {J["walks"][0]["kind"] if 0 else "walk or drive"} at ({TAG[n][1]:.1f}, {TAG[n][2]:.1f}) {v} m2' for _, n, v in cross(SOL, 'w', WG, .035) if TAG[n][0] not in NOWALK]; tr = [Point(t[1], t[2]).buffer(.3) for t in J['trees']]; o += [f'a tree on a walk or drive at {J["trees"][n][1:3]}' for _, n, v in cross(tr, 'w', WG, .02)] + [f'a tree through {TAG[y][0]}' for y in np.unique(ST.query(tr, 'intersects')[1])]; return o
def t_triangles(_):
    """Every 100 m square, moved in steps of 5 m."""
    P = np.array([(i[1], i[2], J['models'][i[0]]['tris'][0]) for i in IT] + [(q[1], q[2], FLO[q[0]]['triangles'][0]['total']) for q in J['shrubs']]); x0, y0 = P[:, 0].min() // 5 * 5 - 100, P[:, 1].min() // 5 * 5 - 100; I, K = ((P[:, 0] - x0) // 5).astype(int), ((P[:, 1] - y0) // 5).astype(int); A = np.zeros((K.max() + 22, I.max() + 22)); np.add.at(A, (K, I), P[:, 2]); S = np.pad(A.cumsum(0).cumsum(1), ((1, 0), (1, 0))); V = S[20:, 20:] - S[:-20, 20:] - S[20:, :-20] + S[:-20, :-20]; k = np.unravel_index(V.argmax(), V.shape)
    print(f'near triangles in the fullest 100 m square: {int(V.max())} at ({x0 + k[1] * 5:.0f}, {y0 + k[0] * 5:.0f})', flush=True); return [f'{int(V[q])} near triangles at {x0 + q[1] * 5:.0f}, {y0 + q[0] * 5:.0f}' for q in map(tuple, np.argwhere(V > 60000))]
def t_reach(part):
    """From the bottom of the front steps over walks and drives to the street, a body of 50 cm wide between all solid things."""
    road = shapely.STRtree(B['road']); o = []; low = [g for g, t in zip(SOL, TAG)]; HM = B['homes']; dr = {d['building']: d for d in J['doors']}
    for h in HM[part::4]:
        d = dr.get(h['id'])
        if d is None: o.append(f'no door: {h["id"]}'); continue
        a = Point(turn(d['x'], d['y'], d['heading'], 0, .35)); ok = False
        for r in (45, 130, 420, 1000):
            z = a.buffer(r); w = [WG[i].buffer(.32, quad_segs=2) for i in WT.query(z, 'intersects')]; rd = unary_union([B['road'][i].intersection(z) for i in road.query(z, 'intersects')])
            if rd.is_empty: continue
            net = unary_union(w + [rd.buffer(.32, quad_segs=2)]); s = [SOL[i].buffer(.24, quad_segs=2) for i in ST.query(z, 'intersects')]; net = net.difference(unary_union(s)); c = [p for p in parts(net) if p.distance(a) < .5]
            if any(p.intersects(rd) for p in c): ok = True; break
        if not ok: o.append(f'door not reached: {h["id"]} at ({d["x"]}, {d["y"]}) flat={h["flat"]}')
    return o
def t_files(_):
    o = []; own = [m for m, v in J['models'].items() if (v['file'] or '').startswith('town/streets/')]; idx = json.load(open(D + '/out/models/index.json')); len(idx) > 15 and o.append(f'{len(idx)} new models')
    for m, v in J['models'].items():
        if v['file'] and not os.path.exists(f'{ROOT}/{v["file"]}'): o.append(f'missing model {m}')
        lim = dict(prop=(600, 60), wall=(600, 60), large=(2500, 250))[v['kind']]
        if v['file'] and (v['tris'][0] > lim[0] or v['tris'][1] > lim[1]): o.append(f'model over its limit {m}')
    o += [f'broken outline {w["kind"]} {w["p"][:2]}' for w, g in zip(J['walks'], WG) if not g.is_valid]; o += [f'unknown plant {t[0]}' for t in J['trees'] + J['shrubs'] if t[0] not in FLO]; o += [f'numbers that are not numbers in {k}' for k in ('walks', 'flats', 'zones') for r in J[k] if not all(math.isfinite(v) for v in r['p'])]
    big = [f for f in os.listdir(D + '/out/squares') if os.path.getsize(f'{D}/out/squares/{f}') > 20e6]; o += [f'over 20 MB: {f}' for f in big]; return o
def t_words(_):
    """No names of owners, no sales, no house numbers: only words this format needs, and names of streets in the table of streets."""
    o = []; bad = re.compile(r'owner|sale|price|value|address|assess|book|deed|mail_|addr|house_?num', re.I); names = {r[0] for r in json.load(open(ROOT + '/src/map.json'))['roads']}; prot = {r[0] for r in B['rec'] if r[3]}
    def walk(v, at):
        if isinstance(v, dict): [(o.append(f'key {k} in {at}') if bad.search(k) else None, walk(q, at)) for k, q in v.items()]
        elif isinstance(v, list): [walk(q, at) for q in v if isinstance(q, (dict, list))]; [o.append(f'text {q!r} in {at}') for q in v if isinstance(q, str) and bad.search(q)]
        elif isinstance(v, str) and at not in ('about',): bad.search(v) and o.append(f'text {v!r} in {at}')
    for k, v in J.items():
        if k not in ('about', 'streets'): walk(v, k)
    o += [f'a street name that is not on the map: {s["name"]}' for s in J['streets'] if s['name'] and s['name'] not in names]; o += [f'a protected record is named: {d["building"]}' for d in J['doors'] if d['building'] in prot]; return o
def t_seats(_):
    o = []
    for i in IT:
        M = J['models'][i[0]]; P = np.array([turn(i[1], i[2], i[3], -u * i[5], -v * i[5]) for a, b, c, d in M['solid'] for u, v in ((a, c), (b, c), (b, d), (a, d))] or [[i[1], i[2]]]); g = Z(P[:, 0], P[:, 1]) - Z(i[1], i[2])
        if M['lie']: e = .6; sx, sy = (Z(i[1] + e, i[2]) - Z(i[1] - e, i[2])) / 1.2, (Z(i[1], i[2] + e) - Z(i[1], i[2] - e)) / 1.2; g = g - (P[:, 0] - i[1]) * sx - (P[:, 1] - i[2]) * sy
        if g.min() < -(M['skirt'] * i[5] + .12): o.append(f'{i[0]} floats {-g.min():.2f} m at {i[1:3]}')
        if g.max() > .22: o.append(f'{i[0]} buried {g.max():.2f} m at {i[1:3]}')
    return o
def run(a): t = time.time(); f, x = a; r = globals()['t_' + f](x); return f, x, r, time.time() - t
if __name__ == '__main__':
    jobs = [('reach', k) for k in range(4)] + [('solid', 0), ('twice', 0)] + [('ground', k) for k in FORB] + [('things', k) for k in FORB] + [('zones', k) for k in FORB if k != 'building'] + [('slack', 0), ('looks', 0), ('triangles', 0), ('files', 0), ('words', 0), ('seats', 0)]; bad = 0; res = {}
    print(f'read {len(J["walks"])} surfaces, {len(IT)} things, {len(J["shrubs"])} shrubs, {len(J["trees"])} trees, {len(J["doors"])} homes in {time.time() - T0:.0f} s', flush=True)
    with ProcessPoolExecutor(4) as X:
        for f, x, r, t in X.map(run, jobs): n = f if x == 0 and f != 'reach' or f == 'reach' else f'{f} in {x}'; res.setdefault(n, []).extend(r)
    for n, r in res.items():
        print(f'{"ok  " if not r else "FAIL"} {n}: {len(r)}'); bad += len(r); [print('      ', q) for q in (r if '--list' in sys.argv else r[:4])]
    print(f'{"PASSED" if not bad else "FAILED"}: {bad} faults, {time.time() - T0:.0f} s'); sys.exit(bad > 0)
