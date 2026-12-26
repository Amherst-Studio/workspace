"""Prepares the before and after pictures: the painting and gathering of town/campus/view.py on a window of these streets, with the game's own houses. Then render.py draws them.
   town/geo/run.sh py ../streets/view.py [name ...]   -> out/scene/<name>_before.npz and <name>_after.npz        places: views.json
'before' is a reconstruction, not a capture of the game: the old drives, walks and sidewalks on the half-metre cells the game keeps them in, a flat lawn, nothing on it."""
import importlib.util, types
from concurrent.futures import ProcessPoolExecutor
from base import *
import homes, world
B = cached('base', make); Z = Scan(); VIEWS = json.load(open(D + '/views.json')) if os.path.exists(D + '/views.json') else {}
SCH = json.load(open(G + '/lib/schemes.json')); HOMES = {h['id'] for h in B['homes']}
def rows(b):
    """The saved rows in a window."""
    J = json.load(open(D + '/out/streets.json')); A = {k: [] for k, v in J.items() if isinstance(v, list)}; x0, y0, x1, y1 = b; at = lambda k, r: r[1:3] if k in ('placements', 'trees', 'shrubs') else r[:2] if k == 'lawn' else (r['x'], r['y']) if k == 'doors' else r['p'][:2]
    for q in J['squares']:
        a = q['box']
        if a[0] > x1 or a[2] < x0 or a[1] > y1 or a[3] < y0: continue
        S = json.load(open(f'{D}/out/{q["file"]}'))
        for k in A:
            if k not in ('squares', 'streets'): A[k] += [r for r in S.get(k, []) if x0 < at(k, r)[0] < x1 and y0 < at(k, r)[1] < y1]
    return A
def blob(gs, b, seed=0):
    """Shapes as the game shows them now: on half-metre cells, with a rounded, uneven edge."""
    g = unary_union(gs).intersection(box(*b))
    if g.is_empty: return []
    from scipy import ndimage as ND
    X, Y = np.meshgrid(np.arange(b[0], b[2], .5) + .25, np.arange(b[1], b[3], .5) + .25); shapely.prepare(g); m = shapely.contains_xy(g, X, Y).astype(np.float32); n = ND.gaussian_filter(np.random.default_rng(seed).random(m.shape), 1.6); n = (n - n.mean()) / n.std(); m = ND.gaussian_filter(m, .7) + .09 * n > .47; C = []
    for j in range(m.shape[0]):
        d = np.flatnonzero(np.diff(np.concatenate([[0], m[j].astype(np.int8), [0]]))); C += [box(b[0] + p / 2, b[1] + j / 2, b[0] + q / 2, b[1] + (j + 1) / 2) for p, q in zip(d[::2], d[1::2])]
    return [p for p in parts(unary_union(C).buffer(-.02).buffer(.3, quad_segs=4).buffer(-.55, quad_segs=4).buffer(.27, quad_segs=4)) if p.area > .5]
def simple(p):
    if not p.interiors: return [p]
    x = Polygon(p.interiors[0]).representative_point().x; b = p.bounds; return [w for h in (box(b[0], b[1], x, b[3]), box(x, b[1], b[2], b[3])) for q in parts(p.intersection(h)) for w in simple(q)]
def before(J, b):
    S = load('survey'); z = box(*b); P = lambda ks: [q for k in ks for q in [poly(k[1])] if q.intersects(z)]; f = lambda p: [c for q in p.exterior.coords[:-1] for c in q[:2]]; dr = P(S['drive']) + [poly(k[1], k[2]) for k in S['parking'] if poly(k[1]).intersects(z)]; wk = P(k for k in S['walk'] if k[0] in ('PWALK', 'BITUMINOUS', 'CONCRETE', 'CONC_PAD', 'STONE')); w = []
    for gs, m, h, s in ((dr, 'asphalt', .002, 1), (wk, 'concrete', .003, 2)): w += [dict(m=m, h=h, p=f(q)) for p in blob(gs, b, s) for q in simple(p)]
    return dict(J, placements=[], flats=[], walks=w, trees=[], shrubs=[], zones=[], wires=[], bays=[], lawn=[])
def make(a):
    name, mode = a; V = VIEWS[name]; ex, ey = V['eye']; b = (math.floor((ex - 330) / 100) * 100., math.floor((ey - 330) / 100) * 100., math.ceil((ex + 330) / 100) * 100., math.ceil((ey + 330) / 100) * 100.); z = box(*b); inn = lambda g: g.intersects(z); ids = {r[0] for r in B['rec'] if inn(r[1])}; recs = {r['id']: r for r in json.load(open(G + '/records/buildings.json')) if r['id'] in ids}; J = rows(b)
    T_ = lambda k: shapely.STRtree(B[k]); cut = lambda k: [B[k][i].intersection(z) for i in T_(k).query(z, 'intersects')]
    world.use(b, Z, [], [], cut('road'), cut('water'), [], recs, [r for r in B['rec'] if inn(r[1])]); cm = sys.modules['cm']; cm.D = D; near = [q for q in cm.ALL if not q.protected and q.id in recs and q.poly.distance(Point(ex, ey)) < 150]
    need = [recs[q.id] for q in near if not os.path.exists(f'{D}/out/shells/{q.id}.npz')]
    if need: homes.one(need, D + '/out/shells')
    sys.path.insert(0, G + '/lib'); from mesh import load as mload; kit = []
    for q in near:
        f = f'{D}/out/shells/{q.id}.npz'
        if not os.path.exists(f): continue
        m = mload(f)[0]; q.model = f; q._z = m['z']; ox, oy = q.r['origin']; tint = {k: v for k, v in SCH[m['scheme'] % len(SCH)].items() if k != 'wall'}
        for p in m['pieces']: k, x, y, zz, yaw, sx, sz = p[:7]; c, s = math.cos(yaw), math.sin(yaw); kit.append(('kit/' + k, tint, [[c * sx, -s, 0, ox + x], [s * sx, c, 0, -oy + y], [0, 0, sz, m['z'] + zz], [0, 0, 0, 1]]))
    src = open(T + '/campus/view.py').read()
    for u, v in (("c = dict(granite='#a5a19b',", "c = dict(asphalt='#5f6063', granite='#a5a19b',"), ("np.array(POND.exterior.coords)[:, :2]", "np.array([q for p_ in cm.parts(POND) for q in p_.exterior.coords])[:, :2]"), ("in ('dirt', 'leaves', 'gravel', 'puddle', 'grass_worn', 'asphalt_old', 'concrete_old')", "in ('leaves', 'gravel', 'puddle', 'grass_worn')"), ("a = np.clip(a, 0, 1)[..., None]; c = rgb(", "a = np.clip(a, 0, 1)[..., None] * ((cls[sl] == 0)[..., None] if f['m'] in ('mown', 'meadow', 'shade', 'worn', 'oldlawn') else 1); c = rgb(")): assert u in src, u; src = src.replace(u, v)
    cv = types.ModuleType('campus_view'); cv.__file__ = T + '/campus/view.py'; sys.modules['campus_view'] = cv
    old = cm.D; cm.D = D; exec(compile(src, cv.__file__, 'exec'), cv.__dict__); cv.VIEWS = {f'{name}_{mode}': dict(V)}
    cv.MAT.update(mown='#647a3a', meadow='#8d8748', worn='#85784f', shade='#3f4f2a', oldlawn='#6b7a3f', curb_b='#4b4c4e', road_line='#c9a23a', gravel='#998c74', asphalt_old='#767672', concrete='#9f9c93', dirt='#45413a'); cv.ALPHA.update(dirt=.9, gravel=.97, asphalt_old=.97, concrete_old=.97, mown=.55, meadow=.75, worn=.6, shade=.28, oldlawn=.5); cv.HUB = None
    if mode == 'before': J = before(J, b)
    else: J['flats'] = J['flats'] + [dict(m=q['m'], h=dict(mown=.0001, meadow=.0002, shade=.0004, worn=.0005)[q['m']], p=q['p']) for q in J['zones']]
    class Shim:                                                                                                        # make() of the campus reads its one file: here it gets this window
        loads, dumps = staticmethod(json.loads), staticmethod(json.dumps); load = staticmethod(lambda f: J)
    cv.json = Shim; import builtins; cv.open = lambda p, *k: builtins.open(p if 'campus.json' not in str(p) else D + '/views.json', *k)
    if mode == 'before': cv.litter = lambda *k: None
    n = f'{name}_{mode}'; r = cv.make(n); f = f'{D}/out/scene/{n}.npz'; d = dict(np.load(f, allow_pickle=True)); it = json.loads(str(d['items'])) + kit; d['items'] = json.dumps(it); np.savez(f, **d); return r
if __name__ == '__main__':
    N = [a for a in sys.argv[1:]] or list(VIEWS); jobs = [(n, m) for n in N for m in ('before', 'after')]
    with ProcessPoolExecutor(4) as X:
        for r in X.map(make, jobs): print(*r, flush=True)
