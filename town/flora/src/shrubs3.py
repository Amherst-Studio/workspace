"""Six shrubs, three levels each (900 / 300 / 80 triangles), same axes and channels as the trees.
usage: geo/run.sh py flora/src/shrubs3.py OUT3 [shrub ...]     (needs leaves3.py's and shrub_leaves3.py's sheets)
Dense shrubs have a dark solid core inside the leaves: it hides the far side, so few leaf cards are needed and little is overdrawn."""
import sys, os, json, math, shutil
from concurrent.futures import ProcessPoolExecutor
import numpy as np
_argv = list(sys.argv); sys.argv = _argv[:2]
import grow3 as g3
from grow3 import nz, UP, Mesh, tube, write_glb, rand_unit, OUT3, FL
WANT = _argv[2:]
SHEET = json.load(open(f'{OUT3}/textures/shrub3.json')); CAP = (900, 300, 80)
V = lambda *a: np.array(a, float)


SHEET['disc'] = dict(SHEET['head_a'], uv=[*SHEET['head_a']['uv'][:3], SHEET['head_a']['uv'][2] + .775 * (SHEET['head_a']['uv'][3] - SHEET['head_a']['uv'][2])], aspect=SHEET['head_a']['aspect'] / .775)   # the head without its stalk


def tile(name):
    """rectangle on the sheet (u0, u1, v at the top, v at the foot), width over height, mean colour."""
    if name in SHEET: t = SHEET[name]; return t['uv'], t['aspect'], np.array(t['mean_linear'])
    atlas = 'conifer3' if name.split('_')[0] in ('hemlock', 'pine') else 'broadleaf3'; t = g3.ATLAS[atlas][name]; (u0, u1, v0, v1), (cx, cy), r = t['box'], t['cell'], t['rows']
    return ((cx + u0) / 4, (cx + u1) / 4, (cy + 1 - v1) / r, (cy + 1 - v0) / r), (u1 - u0) / (v1 - v0), np.array(t['mean_linear'])


def card(foot, spine, nrm, size, name, col, **k):
    """a card standing on foot, size metres tall along spine, facing nrm. rank: low = kept longest at the far levels."""
    spine = nz(np.array(spine, float)); nrm = np.array(nrm, float); nrm = nz(nrm - spine * (nrm @ spine))
    return dict(foot=np.array(foot, float), spine=spine, nrm=nrm, size=size, tile=name, col=np.array(col, float), **k)


def mix(rng, *cols):
    """a colour between the given ones."""
    w = rng.dirichlet(np.ones(len(cols)) * .7); return (np.array(cols) * w[:, None]).sum(0) * rng.uniform(.88, 1.12)


def fib(n, rng):
    i = np.arange(n) + .5; z = 1 - 2 * i / n; a = i * 2.39996 + rng.uniform(0, 6.28); r = np.sqrt(1 - z * z); return np.c_[np.cos(a) * r, z, np.sin(a) * r]


# ---------------------------------------------------------------- the six
# each returns: stems [(points, radii, sides near)], core (vertices, triangles, colour) or None, cards, hull centre, hull half size
def hedge(rng, s):
    """clipped boxwood, a section 2 m long along X. Neighbours meet core to core, so the end leaves sink into the next section."""
    L, H, D = s['L'], s['H'], s['D']; c = V(0, H / 2, 0); cards = []; faces = [(V(0, 0, 1), L, H, D / 2), (V(0, 0, -1), L, H, D / 2), (V(0, 1, 0), L, D, H), (V(1, 0, 0), D, H, L / 2), (V(-1, 0, 0), D, H, L / 2)]
    share = (.305, .305, .19, .10, .10); wave = lambda x, y: .022 * math.sin(6.2832 * x / L + 1) + .016 * math.sin(6.2832 * 2 * x / L + 4 * y)
    for (n, w, h, off), sh in zip(faces, share):
        m = max(4, int(round(s['cards'] * sh))); ax = nz(np.cross(UP, n)) if abs(n[1]) < .5 else V(1, 0, 0); ay = UP if abs(n[1]) < .5 else V(0, 0, 1); k = (np.arange(m) + .5) / m
        spots = []
        for i in range(m):          # each next leaf spray goes where the hedge is barest (wrapping along X)
            q = rng.random((24, 2)) - .5
            if spots: e = np.abs(q[:, None] - np.array(spots)); e[..., 0] = np.minimum(e[..., 0], 1 - e[..., 0]) if w == L else e[..., 0]; q = q[np.argmax(np.hypot(e[..., 0] * w, e[..., 1] * h).min(1))][None]
            spots.append(q[0])
        for i, (u, v) in enumerate(spots):
            p = ax * u * w + ay * v * h; p = p + (UP * H / 2 if abs(n[1]) < .5 else 0); edge = max(0, abs(v) - .42) / .08 if abs(n[1]) < .5 and v > 0 else max(0, abs(v) - .40) / .10 if abs(n[1]) > .5 else 0
            lean = nz(n + (UP if abs(n[1]) < .5 else ay * np.sign(v)) * edge * .8); p = p + n * (off - .035 + wave(p[0], p[1]) - .05 * edge ** 2)
            stray = rng.random() < .05; f = nz(lean + rand_unit(rng) * (.42 if not stray else 1.0)); sp = nz(UP * .5 + rand_unit(rng) + (n * .9 if stray else 0)); q = nz(sp - f * (sp @ f)); size = s['size'] * rng.uniform(.82, 1.2)
            cards.append(card(p - q * size / 2 + n * .02 * rng.random(), q, f, size, 'box', mix(rng, (.050, .100, .026), (.082, .150, .038), (.120, .185, .050)), hull=lean, deep=rng.uniform(.72, 1) * (1 if abs(n[1]) > .5 else .62 + .38 * min(1, p[1] / H * 1.3)), rank=(i + rng.random()) / m))
    a, b = D / 2 - .075, H - .075; prof = [(-a, -.06), (-a, b - .05), (-a + .05, b), (a - .05, b), (a, b - .05), (a, -.06)]; P = [V(x, y, z) for x in (-L / 2, L / 2) for z, y in prof]
    T = [t for i in range(5) for t in ((i, i + 6, i + 7), (i, i + 7, i + 1))] + [(0, i, i + 1) for i in range(1, 5)] + [(6, 6 + i + 1, 6 + i) for i in range(1, 5)]
    return [], (np.array(P), T, (.10, .185, .055)), cards, c, V(L / 2, H / 2, D / 2)


def lumps(rng, n, R, H, low, squash=.9, rough=.16, foot=-.42, bays=0, skirt=False):
    """middles of the foliage masses on a rounded bush, and a direction out of the bush for each."""
    d = fib(int(round(n * 2 / (1 - foot))), rng); d = d[d[:, 1] > foot]; az = np.arctan2(d[:, 2], d[:, 0]); dent = 1 + bays * (np.sin(2 * az + 1) * .5 + np.sin(3 * az + 4 * d[:, 1] + 2) * .7); c = V(0, low + (H - low) * .46, 0); h = V(R, (H - low) * .54, R * squash)
    q = d.copy()
    if skirt: y = q[:, 1]; k = np.where(y < 0, (1 - np.abs(y) ** 4) ** .25 / np.sqrt(np.maximum(1 - y * y, 1e-3)), 1); q[:, 0] *= k; q[:, 2] *= k      # stays wide down to the ground
    return c + q * h * (rng.uniform(1 - rough, 1 + rough * .5, len(d)) * dent)[:, None], nz(d / h), c, h


def blob(rng, c, h, k, colour):
    """solid core: a rounded lump of 40 triangles."""
    rings = [(-.98, .13), (-.42, 1.06), (.40, .84), (.88, .40)]; P = [c + V(math.cos(a) * r, y, math.sin(a) * r) * h * k * rng.uniform(.9, 1.06) for y, r in rings for a in np.arange(6) * 1.0472 + rng.uniform(0, 1)] + [c + V(0, h[1] * k, 0)]
    T = [t for i in range(3) for j in range(6) for t in ((i * 6 + j, i * 6 + 6 + (j + 1) % 6, i * 6 + (j + 1) % 6), (i * 6 + j, i * 6 + 6 + j, i * 6 + 6 + (j + 1) % 6))] + [(18 + j, 24, 18 + (j + 1) % 6) for j in range(6)]
    P = np.array(P); P[:6, 1] = -.05      # its foot stands in the ground
    return P, T, colour


def stems_to(rng, tips, r, n_low=1, spread=.10, bend=.35, sides=3):
    out = []
    for i, t in enumerate(tips):
        a = math.atan2(t[2], t[0]); f = V(math.cos(a), 0, math.sin(a)) * spread * rng.uniform(.3, 1) - UP * .06; k = np.linspace(0, 1, 4)[:, None]; m = f * (1 - k) + t * k; m += np.array([1, 0, 1]) * (t - f) * (-(k * (1 - k)) * bend) + rng.normal(0, .012, (4, 3)) * (k > 0)
        out.append((m, np.linspace(r, r * .45, 4) * rng.uniform(.8, 1.15), sides))
    return out


def evergreen(rng, s):
    """loose spreading yew by a house wall: arching feathery sprays, some long ones left uncut."""
    H, R = s['H'], s['R']; cen, out, c, h = lumps(rng, s['masses'], R * .74, H * .82, .10, rough=.30, foot=-.90, bays=.12, skirt=True); cards = []; tips = []
    for m, (p, d) in enumerate(zip(cen, out)):
        o = nz(d * V(1, .35, 1) + UP * .45); wild = rng.random() < .30
        for i in range(s['cards'] // len(cen) + 1):
            sp = nz(o * .9 + rand_unit(rng) * .55 + UP * .15); sz = s['size'] * rng.uniform(.75, 1.15) * (1.3 if wild and i < 3 else 1); foot = p * .80 + c * .20 + rand_unit(rng) * .11 - sp * sz * .25; nr = nz(UP * rng.uniform(.3, 1) + rand_unit(rng) * .6 + d * .4)
            cards.append(card(foot, sp - UP * (.12 if d[1] > -.3 else .75), nr, sz, 'hemlock_a' if rng.random() < .5 else 'hemlock_b', mix(rng, (.045, .085, .022), (.070, .130, .034), (.120, .190, .050)), hull=d, deep=None, rank=i + m * .618034 % 1))
        tips.append(p)
    return stems_to(rng, [tips[i] for i in range(0, len(tips), 3)], .022), blob(rng, c - UP * .04, h, .58, (.055, .095, .032)), cards, c, h


def rhododendron(rng, s):
    H, R = s['H'], s['R']; cen, out, c, h = lumps(rng, s['masses'], R * .84, H * .92, .16, rough=.17, foot=-.90, bays=.09, skirt=True); cards = []
    for m, (p, d) in enumerate(zip(cen, out)):
        for i in range(s['cards'] // len(cen) + 1):
            f = nz(d + UP * .25 + rand_unit(rng) * (.45, .15, 1.6)[i % 3]); sz = s['size'] * rng.uniform(.80, 1.15); sp = nz(UP * .8 + rand_unit(rng) * .7); q = nz(sp - f * (sp @ f)); mid = p + f * rng.uniform(-.04, .07) + rand_unit(rng) * V(1, 1, 1) * .17 * (i > 0)
            cards.append(card(mid - q * sz * .5, q, f, sz, 'rhodo', mix(rng, (.045, .092, .026), (.068, .125, .034), (.100, .160, .044)), hull=d, deep=None, rank=i + m * .618034 % 1, curl=-.10))
    return stems_to(rng, cen[1::4], .026), blob(rng, c, h, .72, (.050, .080, .032)), cards, c, h


def burning_bush(rng, s):
    """wide, flat-topped, level layers of small leaves in scarlet and pink, green left inside."""
    H, R = s['H'], s['R']; cen, out, c, h = lumps(rng, s['masses'], R * .84, H * .90, .22, rough=.34, foot=-.62, bays=.12); cards = []
    for m, (p, d) in enumerate(zip(cen, out)):
        tone = rng.normal(0, .10)
        for i in range(s['cards'] // len(cen) + 1):
            o = rand_unit(rng) * V(.17, .11, .17); q = p + o; sp = nz(d * V(1, .5, 1) + UP * .45 + rand_unit(rng) * .7); f = nz(d + rand_unit(rng) * .8 + UP * .5); sz = s['size'] * rng.uniform(.8, 1.2); t = np.clip(.55 + .30 * (q[1] - c[1]) / h[1] + tone + rng.normal(0, .12), 0, 1)
            col = [np.interp(t, (0, .25, .55, .8, 1), k) for k in ((.14, .32, .44, .50, .46), (.11, .055, .020, .020, .034), (.026, .022, .018, .024, .036))]
            cards.append(card(q - sp * sz * .5, sp, f, sz, 'elm_a' if rng.random() < .5 else 'elm_b', np.array(col) * rng.uniform(.85, 1.1), hull=d, deep=None, rank=i + m * .618034 % 1))
    return stems_to(rng, cen[::2], .020, spread=.16, bend=.55), None, cards, c, h


def hydrangea(rng, s):
    """upright canes, each ending in a dried flower head; the leaves below are going yellow and brown."""
    H, R = s['H'], s['R']; d = fib(int(s['heads'] * 1.9), rng); d = d[d[:, 1] > -.05][:s['heads']]; c = V(0, H * .48, 0); h = V(R * .86, H * .42, R * .86); cards = []; tips = []
    for m, v in enumerate(d):
        p = c + v * h * rng.uniform(.82, 1.05); p[1] -= .05 * rng.random(); ax = nz(v * V(1, .3, 1) * .5 + UP * 1.0); sz = s['head'] * rng.uniform(.80, 1.15); col = mix(rng, (.40, .27, .13), (.46, .29, .16), (.42, .21, .13), (.37, .29, .13)); a0 = rng.uniform(0, 3.14); name = 'head_a' if rng.random() < .5 else 'head_b'; tips.append(p - ax * sz * .4)
        for k in range(2): cards.append(card(p - ax * sz * .55, ax, V(math.cos(a0 + k * 1.57), 0, math.sin(a0 + k * 1.57)), sz, name, col, hull=nz(v + UP * .4), deep=1, rank=-2 + k + m / 60, far=(-1 if m % 3 == 0 else 9) + m / 60, round=True, flip=False))
        u = nz(np.cross(ax, rand_unit(rng))); cards.append(card(p + ax * sz * .02 - u * sz * .46, u, ax, sz * .92, 'disc', col, hull=nz(v + UP * .4), deep=1, rank=2 + m / 60, far=9, round=True, flip=False))
    for i in range(s['cards']):
        v = nz(rand_unit(rng) + V(0, -.1, 0)); p = c * V(1, .82, 1) + v * h * V(1, .92, 1) * rng.uniform(.55, .92); sp = nz(v * V(1, .4, 1) + UP * rng.uniform(-.1, .7) + rand_unit(rng) * .4); f = nz(v + UP * .7 + rand_unit(rng) * .5); sz = s['size'] * rng.uniform(.8, 1.2)
        cards.append(card(p - sp * sz * .5, sp, f, sz, 'hydra_a' if rng.random() < .55 else 'hydra_b', mix(rng, (.30, .27, .050), (.36, .22, .050), (.16, .19, .045), (.24, .13, .045)), hull=v, deep=None, rank=.4 + i / s['cards']))
    return stems_to(rng, tips, .008, spread=.16, bend=.25), None, cards, c, h


def bare(rng, s):
    """a leafless shrub: many arching canes that fork, then fans of fine twigs on cards."""
    H, R = s['H'], s['R']; stems = []; cards = []; c = V(0, H * .5, 0); h = V(R, H * .5, R)
    for i in range(s['canes']):
        a = i * 2.39996 + rng.normal(0, .2); lean = math.sqrt((i + .5) / s['canes']) * .62; o = V(math.cos(a), 0, math.sin(a)); l = H * rng.uniform(.62, .80); k = np.linspace(0, 1, 6)[:, None]
        P = o * .13 * lean * 2 - UP * .06 + (UP * k * math.cos(lean * .7) + o * (k * .45 + k ** 2 * .55) * lean * 1.05) * l + rng.normal(0, .020, (6, 3)) * (k > 0) * (1 + k); stems.append((P, np.linspace(.0135, .0045, 6) * rng.uniform(.8, 1.25), 4))
        for j in range(s['forks']):
            t = rng.uniform(.30, .85); q = np.array([np.interp(t * 5, np.arange(6), P[:, z]) for z in range(3)]); d = nz(nz(P[-1] - P[2]) + rand_unit(rng) * .62 + o * .15); l2 = l * rng.uniform(.28, .45); k2 = np.linspace(0, 1, 3)[:, None]; Q = q + d * k2 * l2 + UP * .05 * k2 ** 2
            stems.append((Q, np.linspace(.0065, .003, 3), 3)); ends = [(Q[-1] - d * l2 * .55, d)]
            for e, dd in ends: cards.append((e, dd, .1))
        cards.append((P[4] - nz(P[5] - P[4]) * .12, nz(P[-1] - P[-2]), 0)); cards.append((P[3], nz(P[-1] - P[-3] + rand_unit(rng) * .15), .6))
    out = []
    for i, (p, d, r) in enumerate(cards):
        for k in range(2):
            sp = nz(d + rand_unit(rng) * (.12 if k == 0 else .40) + UP * .12); sz = min(s['size'] * rng.uniform(.80, 1.15), (H - p[1]) / max(sp[1], .3)); out.append(card(p, sp, rand_unit(rng), sz, 'twig', mix(rng, (.145, .10, .070), (.19, .12, .080), (.11, .082, .062)), hull=nz(p - c + UP * .3), deep=1, rank=r + k * 1.2 + rng.random()))
    return stems, None, out, c, h


SHRUBS = {
    'shrub_hedge_1': (hedge, 1, dict(species='Buxus, clipped', bark='bark_maple', L=2.0, H=1.2, D=.75, cards=437, size=.225, grow=(1, 1.72, 3.2), wind=.25, repeat_m=2.0)),
    'shrub_evergreen_1': (evergreen, 2, dict(species='Taxus x media, unclipped', bark='bark_hemlock', H=1.05, R=1.0, masses=36, cards=400, size=.36, grow=(1, 1.45, 2.3), wind=.6)),
    'shrub_rhododendron_1': (rhododendron, 3, dict(species='Rhododendron catawbiense', bark='bark_oak', H=1.75, R=1.05, masses=58, cards=390, size=.365, grow=(1, 1.45, 2.4), wind=.5)),
    'shrub_burning_bush_1': (burning_bush, 4, dict(species='Euonymus alatus', bark='bark_maple', stem=(.42, .37, .32), H=2.0, R=1.15, masses=46, cards=380, size=.36, grow=(1, 1.50, 2.7), wind=.8)),
    'shrub_hydrangea_1': (hydrangea, 5, dict(species='Hydrangea macrophylla, dried heads', bark='bark_elm', H=1.25, R=.80, heads=32, head=.215, cards=225, size=.33, grow=(1, 1.35, 2.3), wind=.7)),
    'shrub_bare_1': (bare, 6, dict(species='Forsythia, leafless', bark='bark_maple', H=1.9, R=.95, canes=14, forks=3, size=.62, grow=(1, 1.25, 1.75), wind=1.0)),
}


def build(name):
    fn, seed, s = SHRUBS[name]; rng = np.random.default_rng(seed); stems, core, cards, c, h = fn(rng, s); H = s['H']; d = f'{OUT3}/{name}'; os.makedirs(d, exist_ok=True)
    used = sorted({x['tile'] for x in cards}); atlas = 'shrub3' if used[0] in SHEET else 'conifer3' if used[0].startswith('hemlock') else 'broadleaf3'; tris = []; areas = []
    cards.sort(key=lambda x: x['rank']); st = sorted(range(len(stems)), key=lambda i: -stems[i][1][0] * np.linalg.norm(stems[i][0][-1] - stems[i][0][0]))
    for lod in range(3):
        wood = Mesh(); budget = int(CAP[lod] * ((.68, .44, .46)[lod] if fn is bare else (.24, .16, .15)[lod])); spent = 0
        if core:
            P, T, col = core; T = np.array(T)
            if lod == 2 and fn is not hedge:      # far: the lump with every second side left out
                keep = [0, 2, 4, 12, 14, 16, 24]; P = P[keep]; T = np.array([t for j in range(3) for t in ((j, 3 + (j + 1) % 3, (j + 1) % 3), (j, 3 + j, 3 + (j + 1) % 3))] + [(3 + j, 6, 3 + (j + 1) % 3) for j in range(3)])
            q = P[T].reshape(-1, 3); fnv = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); flip = (fnv * (P[T].mean(1) - P.mean(0))).sum(1) < 0; T[flip] = T[flip][:, ::-1]; q = P[T].reshape(-1, 3)
            N = nz((q - c) / h ** 2); col = np.clip(np.array(col) * ((1, 1.8, 5.0)[lod] if fn is hedge else (2.6, 3.0, 3.6)[lod]), 0, 1); tn = nz(np.cross(UP, N) + 1e-6); uv = np.c_[(q[:, 0] + q[:, 2]) * .9, -q[:, 1] * .9]; m = len(q); dark = (.34, .42, .62)[lod]
            wood.add(np.arange(m).reshape(-1, 3), pos=q, nrm=N, tan=np.c_[tn, np.ones(m)], uv=uv, wind=np.c_[np.clip(q[:, 1] / H, 0, 1) ** 2 * s['wind'], np.zeros(m)], flut=np.zeros((m, 2)), aux=np.c_[np.clip(dark * (.4 + .6 * np.clip(q[:, 1] / H, 0, 1)), .03, 1), np.zeros(m)], col=np.c_[np.tile(col, (m, 1)), np.ones(m)]); spent += len(T)
        for i in st:
            P, r, sides = stems[i]; k = sides if lod == 0 else 3
            if lod: j = np.linspace(0, len(P) - 1, 3 if lod == 1 else 2).round().astype(int); P, r = P[j], r[j] * (1.25, 1.7)[lod - 1]; P = P if fn is bare else P[0] + (P - P[0]) * (.55 if fn is burning_bush else .72)
            cost = 2 * k * (len(P) - 1)
            if spent + cost > budget: continue
            w0 = len(wood.aux); tube(wood, P, r, k, H, 1, np.clip(P[:, 1] / H, 0, 1) * .5, rng.random(), 0, False); spent += cost
            wood.col[w0][:, :3] = s.get('stem', (.6, .55, .5)); wood.aux[w0][:, 0] = np.clip(.35 + .65 * np.clip(np.linalg.norm((wood.pos[w0] - c) / h, axis=1), 0, 1), 0, 1) if fn is not bare else .9
        n = min(len(cards), (CAP[lod] - spent) // 2); leaves = Mesh(); total = 0; pick = cards[:n]
        if lod == 2 and core and fn is not hedge:      # far: one card for the barest spot at a time
            mids = np.array([x['foot'] + x['spine'] * x['size'] / 2 for x in cards]); far = np.full(len(cards), 9.); o = [int(np.argmax(mids[:, 1]))]
            while len(o) < n: far = np.minimum(far, np.linalg.norm((mids - mids[o[-1]]) * V(1, 1.2, 1), axis=1) * np.where(np.linalg.norm((mids - c) / h, axis=1) > 1.08, .5, 1)); o.append(int(np.argmax(far)))
            pick = [cards[i] for i in o]
        elif lod == 2: pick = sorted(cards, key=lambda x: x.get('far', x['rank']))[:n]
        for x in pick:
            g = s['grow'][lod]; nm = x['tile']
            if lod == 2 and not x.get('round') and fn not in (bare, burning_bush): x = dict(x); f = x['nrm'] * (1 if x['nrm'] @ x['hull'] > 0 else -1); x['nrm'] = nz(f * .35 + x['hull'] * (1.6 if fn is hedge else .8)); old = x['spine']; x['spine'] = nz(old - x['nrm'] * (old @ x['nrm'])); x['foot'] = x['foot'] + (old - x['spine']) * x['size'] / 2
            if nm == 'twig' and lod: nm = 'twig_far'
            if nm.startswith('head') or nm == 'disc': g = (1, 1.12, 1.65)[lod]
            (u0, u1, vt, vb), asp, mean = tile(nm); sz = x['size'] * g; mid = x['foot'] + x['spine'] * x['size'] / 2; side = nz(np.cross(x['spine'], x['nrm'])); w = sz * asp / 2
            if lod and not nm.startswith('twig') and fn is not hedge: mid = c + (mid - c) * (1 - (.20 if fn is burning_bush else .10) * (g - 1))          # bigger cards sit further in
            if nm.startswith('twig'): mid = x['foot'] + x['spine'] * sz / 2 - x['spine'] * (sz - x['size']) * .8
            fl = -1 if x.get('flip', True) and rng.random() < .5 else 1; b = x.get('curl', .07) * sz; p = np.array([mid - x['spine'] * sz / 2 - side * w * fl + x['nrm'] * b, mid - x['spine'] * sz / 2 + side * w * fl - x['nrm'] * b, mid + x['spine'] * sz / 2 + side * w * fl + x['nrm'] * b, mid + x['spine'] * sz / 2 - side * w * fl - x['nrm'] * b])
            p[:, 1] = np.clip(p[:, 1], .015, s['H'] * 1.06); total += (np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) + np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[0]))) / 2; q = (p - c) / h; rr = np.linalg.norm(q, axis=1)
            if x.get('round'): N = nz((p - mid) / sz * 1.5 + x['hull'] * .75 + UP * .25)
            else:
                face = x['nrm'] if x['nrm'] @ x['hull'] > 0 else -x['nrm']; N = nz(x['hull'] * .8 + (nz(q / h) * .4 if fn is not hedge else 0) + face * (.42, .25, .1)[lod] + UP * .22)
            if nm.startswith('twig'): N = nz(x['hull'] * .45 + (x['nrm'] if x['nrm'] @ x['hull'] > 0 else -x['nrm']) * .3 + UP * .6)
            N = np.array(np.broadcast_to(N, (4, 3)))
            occ = np.full(4, x['deep']) if x['deep'] is not None else np.clip(.16 + .86 * np.clip(rr, 0, 1.1) ** 2, .1, 1) * (.60 + .40 * np.clip(p[:, 1] / H * 1.25, 0, 1))
            if fn is hydrangea and not x.get('round'): occ = np.clip(occ, .12, .9)
            col = x['col'] / mean; col = col / max(1, col.max()); T_ = nz(side * fl - N * (N @ (side * fl))[:, None]); ws = np.where((np.cross(N, T_) @ x['spine']) > 0, 1., -1.); idx = np.array([(0, 1, 2), (0, 2, 3)])
            leaves.add(idx, pos=p, nrm=N, tan=np.c_[T_, ws], uv=[(u0, vb), (u1, vb), (u1, vt), (u0, vt)], wind=np.c_[np.clip(p[:, 1] / H, 0, 1) ** 2 * s['wind'], np.full(4, min(1, np.clip(mid[1] / H, 0, 1) * .5 * s['wind']))],
                       flut=np.c_[np.full(4, rng.random()), np.array([0, 0, 1, 1]) * (.3 if x.get('round') or nm.startswith('twig') else 1)], aux=np.c_[np.clip(occ, .03, 1), np.ones(4)], col=np.c_[np.tile(np.clip(col, 0, 1), (4, 1)), np.ones(4)])
        wood.done(); leaves.done()
        bark = s['bark']; tex = lambda q: f'../textures/{q}.png'
        write_glb(f'{d}/lod{lod}.glb', [(wood, dict(name=bark, albedo=tex(bark + '_albedo'), normal=tex(bark + '_normal'), rough=.9)), (leaves, dict(name=f'leaf_{atlas}', albedo=tex(atlas + '_albedo'), normal=tex(atlas + '_normal'), rough=.6, cut=True))])
        tris.append({'total': wood.tris + leaves.tris, 'bark': wood.tris, 'leaves': leaves.tris, 'cards': leaves.tris // 2}); areas.append(round(total, 1))
        if lod == 0: allp = np.concatenate([wood.pos, leaves.pos]); top = float(allp[:, 1].max())
    for m in ('albedo', 'normal'): shutil.copyfile(f'{FL}/out/textures/{bark}_{m}.png', f'{OUT3}/textures/{bark}_{m}.png')
    info = {'name': name, 'species': s['species'], 'height': round(top, 2), 'radius': round(float(np.abs(allp[:, [0, 2]]).max()), 2), 'stems': 9, 'triangles': tris, 'leaf_card_area_m2': areas, 'bounds': {'min': allp.min(0).round(3).tolist(), 'max': allp.max(0).round(3).tolist()},
            'leaf_atlas': atlas, 'bark': bark, 'caps': CAP, 'no_impostor': True, 'solid_core': core is not None}
    if s.get('repeat_m'): info['repeat_along_x_m'] = s['repeat_m']
    json.dump(info, open(f'{d}/tree.json', 'w'), indent=1); return f"{name:22} H {top:.2f} " + ' '.join(f"L{i} {t['total']} (bark {t['bark']}, {t['cards']} cards, {a} m2)" for i, (t, a) in enumerate(zip(tris, areas)))


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        for line in pool.map(build, WANT or list(SHRUBS)): print(line)
