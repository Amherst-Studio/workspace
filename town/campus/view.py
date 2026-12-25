"""Prepares eye-height pictures from out/campus.json: paints the ground, gathers what is in sight. Then render.py draws them.
   town/geo/run.sh py ../campus/view.py [name ...]   (the views are listed below)"""
import json, sys, os, math
from concurrent.futures import ProcessPoolExecutor
import cm; from cm import np, ground, D, G, STREETS, POND, BTREE, ALL, HUB, parts
from scipy import ndimage as ND
from PIL import Image, ImageDraw
sys.path.insert(0, G + '/lib'); from mesh import Mesh, load
VIEWS = json.load(open(D + '/views.json'))
MAT = dict(paint_white='#d9d8d0', paint_yellow='#cfa133', paint_blue='#2d5c9c', paint_green='#3f8757', paint_red='#8f3a2e', asphalt='#565759', asphalt_new='#393a3c', asphalt_old='#6d6c69', asphalt_patch='#434446', tar_seal='#232325', concrete='#a8a49a', concrete_new='#bdb9ae', concrete_old='#8f8b82', joint='#6a675f',
           brick='#8a4b3a', brick_dark='#6f3d31', brick_joint='#5a3a30', granite='#a39f99', concrete_curb='#a7a399', stain_oil='#2a2826', stain_grease='#1f1a14', stain_rust='#7a5136', stain_light='#8f8d88', puddle='#3f474d', gravel='#8d8578', mulch='#4a3527', dirt='#5c574f', grass_worn='#7d7850', leaves='#a4632c', grass='#5f7040', gum='#4b4a47')
ALPHA = dict(stain_oil=.55, stain_grease=.7, stain_rust=.4, stain_light=.35, puddle=.75, dirt=.35, leaves=.5, gravel=.85, asphalt_old=.6, concrete_old=.7, grass_worn=.7)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
def noise(shape, cells, seed, x0=0, y0=0):
    R = np.random.default_rng(seed); n = [max(2, int(math.ceil(s / cells)) + 3) for s in shape]; a = ND.zoom(R.random(n).astype(np.float32), cells, order=1)[:shape[0], :shape[1]]; return a
def paint(J, x0, y0, x1, y1, res, out):
    W, H = int((x1 - x0) / res), int((y1 - y0) / res); xs, ys = x0 + (np.arange(W) + .5) * res, y0 + (np.arange(H) + .5) * res
    cls = Image.new('L', (W, H)); dr = ImageDraw.Draw(cls); px = lambda c: [((a - x0) / res, (b - y0) / res) for a, b in c]
    for g, k in ((STREETS, 1), (POND.buffer(1.1), 2), (POND, 3)):
        for p in parts(g.intersection(cm.box(x0 - 2, y0 - 2, x1 + 2, y1 + 2))): dr.polygon(px(p.exterior.coords), fill=k); [dr.polygon(px(r.coords), fill=0) for r in p.interiors]
    cls = np.asarray(cls)
    s = lambda metres: max(2, int(metres / res)); big, mid, fin = noise((H, W), s(5), 1), noise((H, W), s(.8), 2), noise((H, W), s(.12), 3); R = np.random.default_rng(4); grit = R.random((H, W), np.float32)
    C = np.zeros((H, W, 3), np.float32)
    for k, col, g, b in ((0, '#5f7038', .34, .3), (1, '#4c4d4f', .2, .12), (2, '#5a5138', .3, .3), (3, '#39463f', .03, .1)): m = cls == k; C[m] = rgb(col) * (1 + g * (grit[m, None] - .5) + b * (big[m, None] - .5) + b * .8 * (mid[m, None] - .5) + g * .6 * (fin[m, None] - .5))
    m = (cls == 0) & (mid * .5 + big * .7 > .75); C[m] = C[m] * .62 + rgb('#7f7a42') * .38 * (.7 + .6 * grit[m, None])
    litter(J, C, cls, x0, y0, res, R)
    for f in sorted([dict(w, h=w['h'] if w['h'] else .001) for w in J['walks']] + J['flats'], key=lambda f: f['h']):
        p = f['p']; X, Y = p[::2], p[1::2]; w = f.get('w', 0)
        if max(X) + w < x0 or min(X) - w > x1 or max(Y) + w < y0 or min(Y) - w > y1: continue
        P = [((a - x0) / res, (b - y0) / res) for a, b in zip(X, Y)]; bx = [int(max(0, min(q[0] for q in P) - w / res - 2)), int(max(0, min(q[1] for q in P) - w / res - 2)), int(min(W, max(q[0] for q in P) + w / res + 3)), int(min(H, max(q[1] for q in P) + w / res + 3))]
        if bx[2] <= bx[0] or bx[3] <= bx[1]: continue
        im = Image.new('L', (bx[2] - bx[0], bx[3] - bx[1])); D_ = ImageDraw.Draw(im); Q = [(a - bx[0], b - bx[1]) for a, b in P]
        if w:
            if len(Q) == 2 or w / res > 4:
                for (ax, ay), (cx, cy) in zip(Q, Q[1:]):
                    l = math.hypot(cx - ax, cy - ay) or 1; nx, ny = -(cy - ay) / l * w / res / 2, (cx - ax) / l * w / res / 2; D_.polygon([(ax + nx, ay + ny), (cx + nx, cy + ny), (cx - nx, cy - ny), (ax - nx, ay - ny)], fill=255)
            else: D_.line(Q, fill=255, width=max(1, round(w / res)))
        else: D_.polygon(Q, fill=255)
        sl = np.s_[bx[1]:bx[3], bx[0]:bx[2]]; a = np.asarray(im, np.float32) / 255 * ALPHA.get(f['m'], .97)
        if f.get('wear'): t = f['wear']; a = a * np.clip((fin[sl] * .45 + grit[sl] * .3 + mid[sl] * .35 - t * .95) * 6 + .5, .06, 1)
        if f['m'].startswith('stain') or f['m'] in ('dirt', 'leaves', 'gravel', 'puddle', 'grass_worn', 'asphalt_old', 'concrete_old'): a = ND.gaussian_filter(a, max(1, .07 / res)) * (.55 + .7 * mid[sl])
        a = np.clip(a, 0, 1)[..., None]; c = rgb(MAT[f['m']]) * (.88 + .16 * grit[sl][..., None] + .1 * mid[sl][..., None]); C[sl] = C[sl] * (1 - a) + c * a
    Image.fromarray((np.clip(C, 0, 1) * 255).astype(np.uint8)).save(out)
def litter(J, C, cls, x0, y0, res, R):
    """Fallen leaves on the grass under and beside the broadleaf trees."""
    col = dict(sugar=('#b5561f', '#c07a2a', '#a8431c'), red_ma=('#a03423', '#b04a28', '#8a2c22'), red_oa=('#7d4a2a', '#8a5a34', '#6d4028'), elm_1=('#b59a3a', '#a58a34', '#c2a848'), paper_=('#c2a23c', '#b8963a', '#cdb352')); H, W = cls.shape
    for n, x, y, h, T_, sd in J['trees']:
        c = next((v for k, v in col.items() if n.startswith(k)), None); r = T_ * .42
        if not c or x + 2 * r < x0 or y + 2 * r < y0 or x - 2 * r > x0 + W * res or y - 2 * r > y0 + H * res: continue
        k = int(170 * r * r / 14); a = R.uniform(0, 6.2832, k); q = r * 1.25 * np.sqrt(R.random(k)) * R.uniform(.5, 1.25, k); i, j = ((x + q * np.cos(a) + .8 - x0) / res).astype(int), ((y + q * np.sin(a) - y0) / res).astype(int); e = max(1, int(round(.05 / res))); m = (i > e) & (j > e) & (i < W - e) & (j < H - e); i, j = i[m], j[m]; pal = np.array([rgb(v) for v in c]); f = pal[R.integers(0, 3, len(i))] * R.uniform(.75, 1.15, (len(i), 1)).astype(np.float32)
        for u in range(e):
            for v in range(e): C[j + u, i + v] = f if res < .05 else C[j + u, i + v] * .6 + f * .4
def sheet(x0, y0, x1, y1, step, dz, hole=None):
    xs, ys = np.arange(x0, x1 + 1e-6, step), np.arange(y0, y1 + 1e-6, step); X, Y = np.meshgrid(xs, ys); Hh = ground(X, Y) + dz; P = np.stack([X, -Y, Hh], 2).reshape(-1, 3); U = np.stack([(X - x0) / (x1 - x0), 1 - (Y - y0) / (y1 - y0)], 2).reshape(-1, 2); n = len(xs); F = []
    for j in range(len(ys) - 1):
        for i in range(n - 1):
            if hole and hole[0] <= xs[i] and xs[i + 1] <= hole[2] and hole[1] <= ys[j] and ys[j + 1] <= hole[3]: continue
            F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1))
    return P, U, np.array(F)
def mass(m, B):
    """A plain stand-in for a building whose finished model is not in this repository."""
    ring = [(x, -y) for x, y in B.poly.exterior.coords[:-1]]; A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])); ring = ring if A > 0 else ring[::-1]; g = [float(ground(x, -y)) for x, y in ring]; lo, hi = min(g) - .5, max(g) + (B.h or 5) * (.75 if B.kind != 'large' else 1); house = B.kind != 'large'
    s, c = (('clapboard', ['#d8d4c4', '#c9c3ae', '#b9c0bd', '#cfc6b8', '#a9b0a2'][len(B.id) * 7 % 5 if 0 else sum(map(ord, B.id)) % 5]) if house else ('brick', ['#8c5040', '#96604a', '#7f4a3c', '#a08a72'][sum(map(ord, B.id)) % 4])); base_ = max(g); fl = max(1, int(((B.h or 5) * (.75 if house else 1)) / 3.1))
    for (a, b) in zip(ring, ring[1:] + ring[:1]):
        m.poly([(*a, lo), (*b, lo), (*b, hi), (*a, hi)], s, c); L = math.dist(a, b); n = int(L / 2.6)
        if n and B.kind != 'outbuilding':
            d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); o = (d[1], -d[0]); P = lambda t, z, e: (a[0] + d[0] * t + o[0] * e, a[1] + d[1] * t + o[1] * e, z)
            for i in range(n):
                t = (i + .5) * L / n
                for k in range(fl):
                    z = base_ + 1.0 + k * 3.1
                    if z + 1.5 > hi - .2: continue
                    m.poly([P(t - .55, z - .08, .02), P(t + .55, z - .08, .02), P(t + .55, z + 1.55, .02), P(t - .55, z + 1.55, .02)], 'paint', '#e6e2d6'); m.poly([P(t - .45, z, .026), P(t + .45, z, .026), P(t + .45, z + 1.45, .026), P(t - .45, z + 1.45, .026)], 'glass', '#27333a')
    if house:
        cx, cy = B.poly.centroid.x, -B.poly.centroid.y; h2 = hi + (B.h or 5) * .28; [m.poly([(*a, hi), (*b, hi), (cx, cy, h2)], 'roof_asphalt', '#57534f') for a, b in zip(ring, ring[1:] + ring[:1])]
    else: m.poly([(*p, hi - .02) for p in ring], 'roof_membrane', '#77756f')
def make(name):
    J = json.load(open(D + '/out/campus.json')); V = VIEWS[name]; (ex, ey), (tx, ty) = V['eye'], V['at']; d = math.hypot(tx - ex, ty - ey); u = ((tx - ex) / d, (ty - ey) / d); cx, cy = ex + u[0] * 20, ey + u[1] * 20; n = (round(cx - 27), round(cy - 27), round(cx + 27), round(cy + 27)); f = (round(ex + u[0] * 90 - 130), round(ey + u[1] * 90 - 130), round(ex + u[0] * 90 + 130), round(ey + u[1] * 90 + 130)); o = D + '/out/scene/' + name; os.makedirs(D + '/out/scene', exist_ok=True)
    paint(J, *n, .018, o + '.png'); paint(J, *f, .08, o + '_far.png'); P, U, F = sheet(*n, 1, 0); P2, U2, F2 = sheet(*f, 2, -.02, n); S = []; lm = []; it = []
    for B in [ALL[i] for i in BTREE.query(cm.box(*f))]:
        p = B.model or (f'{G}/out/landmarks/extra-isenberg-hub.npz' if B is HUB else '')
        if p:
            lm.append((B.id, B.r['origin'][0], -B.r['origin'][1], B.z))
        else: m = Mesh(); mass(m, B); S.append(m)
    m = Mesh(); c = dict(granite='#a5a19b', concrete_curb='#a9a59b')
    for q in J['flats']:
        if not q.get('curb'): continue
        X = list(zip(q['p'][::2], q['p'][1::2]))
        if not any(math.hypot(x - ex, y - ey) < 95 for x, y in X): continue
        for (ax, ay), (bx, by) in zip(X, X[1:]):
            L = math.dist((ax, ay), (bx, by))
            if L < .02: continue
            k = max(1, int(L / 1.5)); w = q['w'] / 2; nx, ny = -(by - ay) / L * w, (bx - ax) / L * w
            for i in range(k):
                s, t = i / k, (i + 1) / k; Q = [(ax + (bx - ax) * e, ay + (by - ay) * e) for e in (s, t)]; T = [(x + sg * nx, y + sg * ny) for (x, y), sg in ((Q[0], 1), (Q[1], 1), (Q[1], -1), (Q[0], -1))]; g = [float(ground(x, y)) for x, y in T]; ha = q['h']; hb = q.get('h1', ha); hh = [ha + (hb - ha) * s, ha + (hb - ha) * t, ha + (hb - ha) * t, ha + (hb - ha) * s]
                g = [max(g) - .06] * 4 if q.get('step') else g; top = [(x, -y, z + e) for (x, y), z, e in zip(T, g, hh)]; bot = [(x, -y, z - (.3 if q.get('step') else .05)) for (x, y), z in zip(T, g)]; m.poly(top, 'concrete', c.get(q['m'], '#a5a19b')); [m.poly([bot[a], bot[b], top[b], top[a]], 'concrete', c.get(q['m'], '#a5a19b')) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]
    for a in J['wires']:
        x, y, h, x2, y2, h2, sag, r = a
        if min(math.hypot(x - ex, y - ey), math.hypot(x2 - ex, y2 - ey)) > 130: continue
        A, B_ = np.array([x, -y, float(ground(x, y)) + h]), np.array([x2, -y2, float(ground(x2, y2)) + h2]); q = [A + (B_ - A) * t - np.array([0, 0, 4 * sag * t * (1 - t)]) for t in np.linspace(0, 1, 9)]; [m.tube(a_, b_, r, n=4, slot='metal', color='#1b1c1d', caps=False) for a_, b_ in zip(q, q[1:])]
    if m.f: S.append(m)
    def mat(x, y, h, z, s, lie):
        t = math.radians(180 - h); c_, s_ = math.cos(t), math.sin(t); M = np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1.]]) * s
        if lie:
            e = .6; gx, gy = float(ground(x + e, y) - ground(x - e, y)) / (2 * e), -float(ground(x, y + e) - ground(x, y - e)) / (2 * e); nn = np.array([-gx, -gy, 1]); nn /= np.linalg.norm(nn); a = np.array([1, 0, gx]); a /= np.linalg.norm(a); M = np.column_stack([a, np.cross(nn, a), nn]) @ M
        return [[*map(float, r), float(q)] for r, q in zip(M, (x, -y, float(ground(x, y)) + z))] + [[0, 0, 0, 1]]
    for a in J['placements']:
        if math.hypot(a[1] - ex, a[2] - ey) < 170: it.append((a[0], a[7].get('accent'), mat(a[1], a[2], a[3], a[4], a[5], a[7].get('lie'))))
    W_ = Mesh(); Q = [q for t in cm.parts(POND.intersection(cm.box(*f))) for q in cm.shapely.constrained_delaunay_triangles(t).geoms] if hasattr(cm.shapely, 'constrained_delaunay_triangles') else []; lev = float(np.percentile(ground(*np.array(POND.exterior.coords)[:, :2].T), 10)) + .1
    up = lambda c: c if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) > 0 else c[::-1]
    [W_.poly(up([(x, -y, lev) for x, y in list(q.exterior.coords)[:3]]), 'glass', '#26352f') for q in Q]
    if W_.f: S.append(W_)
    FL = []
    for K_, near in ((J['trees'], (26, 55)), (J['shrubs'], (7, 26))):
        for n_, x, y, h, H_, sd in K_:
            d_ = math.hypot(x - ex, y - ey); ah = (x - ex) * u[0] + (y - ey) * u[1]
            if d_ < (300 if near[0] > 9 else 130) and ah > -14: FL.append((n_, 0 if d_ < near[0] else 1 if d_ < near[1] else 2, x, -y, float(ground(x, y)), h, H_, sd))
    PAL = ['#b9bdbf', '#2a2d31', '#7d2320', '#e4e4de', '#35506e', '#5c6063', '#8b8468', '#25392f', '#9aa3a8', '#4a3a33']
    for b in J['bays']:
        if b['car'] and math.hypot(b['x'] - ex, b['y'] - ey) < 150: s = b['seed']; h = b['heading'] + (180 if s % 5 == 0 and b['kind'] != 'parallel' else 0) + (s % 7 - 3) * .5; it.append((f"game/car:{(0, 2, 1, 2, 3, 0, 2)[s % 7]}:{PAL[s // 7 % 10]}", None, mat(b['x'] + (s % 11 - 5) * .02, b['y'], h, 0, 1, True)))
    R = {}
    for i, m in enumerate(S): R.update({f's{i}_{k}': v for k, v in m.arrays().items()})
    V = dict(sun=V.get('sun', [215, 38]), fov=V.get('fov', 65), eye=[ex, -ey, float(ground(ex, ey)) + V.get('up', 1.65)], at=[tx, -ty, float(ground(tx, ty)) + V.get('aim', 1.3)])
    np.savez(o + '.npz', P=P, UV=U, F=F, P2=P2, UV2=U2, F2=F2, view=json.dumps(V), solids=json.dumps([0] * len(S)), landmarks=json.dumps(lm), items=json.dumps(it), flora=json.dumps(FL), **R); return name, len(it), len(S), len(FL)
if __name__ == '__main__':
    N = sys.argv[1:] or list(VIEWS)
    with ProcessPoolExecutor(4) as X:
        for r in X.map(make, N): print(*r)
