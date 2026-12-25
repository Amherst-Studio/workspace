"""Eye-height pictures of the lake from the files of out/ alone: paints the ground, gathers what is in sight; scene.py draws it.
   town/geo/run.sh py ../lake/view.py OUT.jpg X Y HEADING [--up 1.7] [--pitch 0] [--fov 62] [--size 1600x900] [--range 700] [--sun 215,28]
X, Y map metres, HEADING compass degrees; --up: eye above the ground (above the water when over the lake). Writes out/cache/view.npz, then calls Blender."""
import json, math, os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, lk
from PIL import Image, ImageDraw
from scipy import ndimage as ND
A = sys.argv[1:]; opt = dict(up='1.7', pitch='0', fov='62', size='1600x900', range='1500', sun='215,28', samples='40'); pos = []
while A: k = A.pop(0); (opt.__setitem__(k[2:], A.pop(0)) if k[:2] == '--' else pos.append(k))
out, X, Y, H = pos[0], float(pos[1]), float(pos[2]), float(pos[3]); OUT = D + '/out'; J = lambda n: json.load(open(f'{OUT}/{n}.json')); P_, LAND, COV = J('lake'), J('land'), J('cover'); LEVEL = LAND['level']; c = np.load(OUT + '/cover.npz'); CX, CY, C = int(c['x0']), int(c['y0']), c['cover']; T = c['trees']; names = [str(n) for n in c['names']]; land = np.load(OUT + '/land.npz'); far = np.load(OUT + '/far.npz')
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; R = np.random.default_rng(4)
def noise(shape, n, seed): r = np.random.default_rng(seed); k = [max(2, int(math.ceil(s / n)) + 3) for s in shape]; return ND.zoom(r.random(k).astype(np.float32), n, order=1)[:shape[0], :shape[1]]
COL = dict(enumerate(['#6e5637', '#8b8350', '#66763c', '#7b7440', '#c9b48a', '#6b6146', '#6d6840', '#7b7055'])); MAT = dict(asphalt='#4f5052', gravel='#8f877a', concrete='#aaa69b', concrete_old='#918d84')
from shapely.geometry import Polygon as PG
_i = ND.distance_transform_edt(C == 5, return_distances=False, return_indices=True); N_ = C[_i[0], _i[1]]           # land codes carried on into the water: the height decides what is wet
def paint(x0, y0, w, h, res, f):
    W_, H_ = int(w / res), int(h / res); xs, ys = x0 + (np.arange(W_) + .5) * res, y0 + (np.arange(H_) + .5) * res; i = np.clip((xs - CX).astype(int), 0, C.shape[1] - 1); j = np.clip((ys - CY).astype(int), 0, C.shape[0] - 1); XX, YY = np.meshgrid(np.arange(W_) * res, np.arange(H_) * res); s = lambda m: max(2, int(m / res)); big, mid, fin = noise((H_, W_), s(6), 1), noise((H_, W_), s(.9), 2), noise((H_, W_), s(.15), 3); wob = 1.6
    j2 = np.clip(((ys[:, None] - CY) + (big - .5) * 5 + (mid - .5) * wob).astype(int), 0, C.shape[0] - 1); i2 = np.clip(((xs[None] - CX) + (mid - .5) * wob + (big.T[:H_, :W_] - .5 if big.T.shape == big.shape else 0) * 5).astype(int), 0, C.shape[1] - 1); K = C[j2, i2]; K = N_[j2, i2]; I = np.zeros((H_, W_, 3), np.float32); grit = R.random((H_, W_), np.float32)
    for k, col in COL.items(): m = K == k; b = .45 if k == 0 else .3; I[m] = rgb(col) * (1 + b * (big[m, None] - .5) + b * (mid[m, None] - .5) + .45 * (fin[m, None] - .5) + .35 * (grit[m, None] - .5))
    m = (K == 0) & (fin * .6 + mid * .5 > .62); I[m] = I[m] * .5 + rgb('#a0622c') * .5 * (.6 + .8 * grit[m, None]); m = ((K == 2) | (K == 6)) & (grit + big * .5 > 1.2); I[m] = I[m] * .55 + rgb('#a8692f') * .45                                            # fallen leaves
    im = Image.new('L', (W_, H_)); d = ImageDraw.Draw(im); px = lambda p: [((a - x0) / res, (b - y0) / res) for a, b in zip(p[::2], p[1::2])]; M = ['asphalt', 'gravel', 'concrete', 'concrete_old']
    def ring(p, v):
        for q, vv in [(p, v)] if not isinstance(p, dict) else [(p['o'], v)] + [(h_, 0) for h_ in p['holes']]:
            if max(q[::2]) > x0 and min(q[::2]) < x0 + w and max(q[1::2]) > y0 and min(q[1::2]) < y0 + h: d.polygon(px(q), fill=vv)
    [ring(p, M.index(n) + 1) for n in ('gravel', 'asphalt', 'concrete') for p in COV['surfaces'][n]]; [ring(q['p'], M.index(q['m'] if q['m'] in M else 'gravel') + 1) for q in P_['walks']]; S = np.asarray(im)
    for k, n in enumerate(M): m = S == k + 1; g_ = .5 if n == 'gravel' else .16; I[m] = rgb(MAT[n]) * (1 + g_ * (grit[m, None] - .5) + .2 * (big[m, None] - .5) + .2 * (mid[m, None] - .5))
    for q in LAND['roads']: d2 = Image.new('L', (W_, H_)); e = ImageDraw.Draw(d2); [e.line(px(np.asarray(lk.LineString(np.reshape(q[3], (-1, 2))).offset_curve(o).coords).ravel().tolist()), fill=255, width=max(1, int(.11 / res))) for o in (-.09, .09)] if min(abs(np.array(q[3][::2]) - x0 - w / 2)) < w and res < .5 else None; m = np.asarray(d2) > 0; I[m] = rgb('#c9a23c')
    z = lk.height(xs[None].repeat(H_, 0)[::4, ::4], ys[:, None].repeat(W_, 1)[::4, ::4]); z = ND.zoom(z, 4, order=1)[:H_, :W_]; z = np.pad(z, ((0, H_ - z.shape[0]), (0, W_ - z.shape[1])), 'edge'); wa = ND.binary_dilation(C == 5, iterations=5)[j[:, None], i[None]]; dp = np.where(wa, np.clip(LEVEL - z, 0, 9), 0)[..., None]; bed = rgb('#8a7a55') * (.75 + .5 * mid[..., None] + .3 * (grit[..., None] - .5)); wet = np.clip((LEVEL + .08 - z) / .1, 0, 1)[..., None] * wa[..., None]; I = I * (1 - .35 * wet); I = np.where((dp > .06), bed * np.exp(-dp * np.array([.75, .62, .9])) + rgb('#141d1c') * (1 - np.exp(-dp * .8)), I)
    Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8)[::-1]).save(f)
CA = f'{OUT}/cache/{os.path.basename(out)[:-4]}'; os.makedirs(CA, exist_ok=True); S_ = float(opt['range']); hx, hy = math.sin(math.radians(H)), -math.cos(math.radians(H)); n0 = 48.; nx, ny = X + hx * 38 - n0, Y + hy * 38 - n0; fx, fy = X + hx * S_ * .72 - S_, Y + hy * S_ * .72 - S_
paint(nx, ny, 2 * n0, 2 * n0, .05, CA + '/near.png'); paint(fx, fy, 2 * S_, 2 * S_, .45, CA + '/far.png')
def grid(x0, y0, x1, y1, st, hole=None):
    x = np.arange(x0, x1 + .01, st); y = np.arange(y0, y1 + .01, st); XX, YY = np.meshgrid(x, y); Z = lk.height(XX, YY); n = len(x); V = np.c_[XX.ravel(), YY.ravel(), Z.ravel()]; i, j = np.meshgrid(np.arange(n - 1), np.arange(len(y) - 1)); a = (j * n + i).ravel(); cx, cy = XX[:-1, :-1].ravel() + st / 2, YY[:-1, :-1].ravel() + st / 2; ok = np.ones(len(a), bool)
    if hole: ok &= ~((cx > hole[0]) & (cx < hole[2]) & (cy > hole[1]) & (cy < hole[3]))
    u, v = np.clip(((cx - CX) // 144 * 0).astype(int), 0, 1), 0; q = {(int(p), int(r)) for p, r in LAND['strip']}; ok &= np.array([(int(p), int(r)) in q for p, r in zip(cx // 144, cy // 144)]); a = a[ok]; return V, np.r_[np.c_[a, a + n, a + 1], np.c_[a + 1, a + n, a + n + 1]]
s3 = lambda v: math.floor(v / 3) * 3; nb = (s3(nx) + 3, s3(ny) + 3, s3(nx + 2 * n0), s3(ny + 2 * n0)); V1, F1 = grid(*nb, 1.); V2, F2 = grid(max(s3(fx), CX), max(s3(fy), CY), min(s3(fx + 2 * S_), CX + C.shape[1] - 3), min(s3(fy + 2 * S_), CY + C.shape[0] - 3), 3, nb); uv = lambda V, x0, y0, w: np.c_[(V[:, 0] - x0) / w, 1 - (V[:, 1] - y0) / w * 1.]
uv = lambda V, x0, y0, w: np.c_[(V[:, 0] - x0) / w, (V[:, 1] - y0) / w]
ex, ey = X, Y; ground = float(lk.height(X, Y)); ez = max(ground, LEVEL if C[min(max(int(Y - CY), 0), C.shape[0] - 1), min(max(int(X - CX), 0), C.shape[1] - 1)] == 5 else -99) + float(opt['up'])
half = math.radians(float(opt['fov']) / 2 + 9); see = lambda x, y, r=0: (lambda dx, dy: (math.hypot(dx, dy) < 14 + r) or (dx * hx + dy * hy) > math.hypot(dx, dy) * math.cos(half))(x - ex, y - ey); it, tr = [], []
for n, x, y, h, z, sc, sd, f in P_['placements']:
    d = math.hypot(x - ex, y - ey)
    if d < min(S_, 420) and see(x, y, 6) and not (d > 90 and n in ('boulder', 'mailbox', 'chair_adirondack')): it.append([n, x, y, float(lk.height(x, y)) + z, h, sc, 0 if d < 70 else 1] + ([[float(lk.height(x - 1, y) - lk.height(x + 1, y)) / 2, float(lk.height(x, y + 1) - lk.height(x, y - 1)) / 2, 1.]] if f.get('lie') else []))
for b in P_['boats']: d = math.hypot(b['x'] - ex, b['y'] - ey); (it.append(['boat/boat', b['x'], b['y'], LEVEL, b['heading'], 1, 0]) if d < 400 and see(b['x'], b['y'], 6) else None)
if 'boats' in opt: it += [['boat/boat', x, y, LEVEL + z, h, 1, 0, p, l] for x, y, z, h, p, l in json.load(open(opt['boats']))]                       # boats under way: x, y, height of the keel over the lake, heading, bow up, right side down
hs = [[i, x, y, h, t, 0 if math.hypot(x - ex, y - ey) < 130 else 1] for i, x, y, h, t in P_['houses'] if math.hypot(x - ex, y - ey) < S_ * 1.2 and see(x, y, 30)]
from shapely.geometry import Polygon, Point; from shapely.prepared import prep; clear = [prep(Polygon(np.reshape(p, (-1, 2)))) for p in P_['clear']]; dd = np.hypot(T[:, 1] - ex, T[:, 2] - ey)
for k in np.flatnonzero(dd < S_ * 1.25): 
    n, x, y, a, h = T[k]; d = dd[k]
    if see(x, y, 12) and not any(q.contains(Point(x, y)) for q in clear): tr.append([names[int(n)], 0 if d < 22 else 1 if d < 60 else 2, float(x), float(y), float(lk.height(x, y)), float(a), float(h)])
for n, x, y, a, h, sd in P_['trees'] + P_['shrubs']: d = math.hypot(x - ex, y - ey); r = 'shrub' in n; (tr.append([n, (0 if d < 12 else 1 if d < 40 else 2) if r else (0 if d < 30 else 1 if d < 70 else 2), x, y, float(lk.height(x, y)), a, h]) if d < (170 if r else S_) and see(x, y, 6) else None)
bays = [[b['x'], b['y'], float(lk.height(b['x'], b['y'])), b['heading'], b['seed']] for b in P_['bays'] if b['car'] and math.hypot(b['x'] - ex, b['y'] - ey) < 300 and see(b['x'], b['y'])]; wires = [[w[0], w[1], float(lk.height(w[0], w[1])) + w[2], w[3], w[4], float(lk.height(w[3], w[4])) + w[5], w[6], w[7]] for w in P_['wires'] if min(math.hypot(w[0] - ex, w[1] - ey), math.hypot(w[3] - ex, w[4] - ey)) < 160]
fh = far['height']; fj, fi = np.mgrid[:fh.shape[0], :fh.shape[1]]; FX, FY = float(far['x0']) + fi * 24., float(far['y0']) + fj * 24.
np.savez(CA + '/view.npz', V1=V1, F1=F1, U1=uv(V1, nx, ny, 2 * n0), V2=V2, F2=F2, U2=uv(V2, fx, fy, 2 * S_), far=np.stack([FX, FY, fh + far['top']], -1), farcover=far['cover'], strip=far['strip'], lake=json.dumps(P_['water']), ponds=json.dumps(LAND['ponds']), items=json.dumps(it), trees=json.dumps(tr), houses=json.dumps(hs), bays=json.dumps(bays), wires=json.dumps(wires), models=json.dumps(P_['models']), view=json.dumps(dict(eye=[ex, ey, ez], box=[fx, fy, fx + 2 * S_, fy + 2 * S_], heading=H, level=LEVEL, out=os.path.abspath(out), **{k: opt[k] for k in ('fov', 'pitch', 'size', 'sun', 'samples')})))
print(len(it), 'things', len(tr), 'trees', len(hs), 'houses', flush=True); r = subprocess.run(['./run.sh', 'blender', '../lake/scene.py', CA], cwd=D + '/../geo', capture_output=True, text=True); print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if 'saved' in l or 'Error' in l or 'line' in l)[-900:])
