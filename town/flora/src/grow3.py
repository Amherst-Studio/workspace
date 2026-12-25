"""Round 3 trees: many small leaf sprays turned every way around the twig ends, in rounded foliage masses.
usage: geo/run.sh py flora/src/grow3.py OUT3 [tree ...]     (OUT3/textures must hold the leaves3.py sheets)"""
import sys, os, json, math, shutil
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__)); FL = os.path.join(HERE, '..')
OUT3 = sys.argv[1]; WANT = sys.argv[2:]
sys.path.insert(0, HERE); sys.argv = [sys.argv[0], os.path.join(FL, 'out')]
import grow
from grow import nz, UP, Mesh, tube, write_glb, chain_plan, occlusion
from species import SPECIES
from check_area import area as glb_area

ATLAS = json.load(open(f'{OUT3}/textures/atlas3.json'))
CAP = (6000, 2000, 600)
AREA_LIMIT = 1.3

# autumn colour from 0 (still green, shaded) to 1 (turned first: top and sunny side), linear
RAMP = {
    'sugar': [(0, (.24, .25, .028)), (.2, (.50, .36, .024)), (.45, (.62, .270, .016)), (.70, (.60, .150, .012)), (1, (.46, .050, .012))],
    'red': [(0, (.24, .20, .028)), (.2, (.46, .20, .018)), (.45, (.50, .075, .012)), (.75, (.40, .030, .013)), (1, (.24, .018, .016))],
    'oak': [(0, (.17, .17, .030)), (.25, (.27, .16, .026)), (.5, (.33, .115, .020)), (.75, (.30, .062, .015)), (1, (.20, .035, .014))],
    'birch': [(0, (.22, .27, .030)), (.3, (.42, .38, .028)), (.6, (.58, .42, .026)), (1, (.60, .34, .022))],
    'elm': [(0, (.18, .22, .032)), (.3, (.36, .32, .030)), (.6, (.52, .37, .028)), (1, (.46, .24, .024))],
}

# tree -> (species row in species.py, seed, changes). clumps = foliage masses, clump_r = their radius,
# tone = middle of the colour ramp, wood = most bark triangles per level
TREES = {
    'sugar_maple_1': ('sugar_maple', 11, dict(leaf='sugar', tone=.70, height=14.5, radius=4.75, crown_base=.17, dbh=.46, clumps=54, inner=12, clump_r=1.25, twigs=2,
                      profile=[.50, .82, .97, 1.0, .95, .84, .66, .36], limbs=14, wood=(1800, 440, 64))),
}


def ramp(kind, t):
    xs = [p[0] for p in RAMP[kind]]
    return np.array([np.interp(np.clip(t, 0, 1), xs, [p[1][i] for p in RAMP[kind]]) for i in range(3)])


def rand_unit(rng): return nz(rng.normal(0, 1, 3))


# ---------------------------------------------------------------- wood
def plan(ch, P, r, par, lod, H, bole):
    """rings of one branch: grow.py's, with fewer sides and rings, so that every foliage mass can have its own branch."""
    pts, rad, _ = chain_plan(ch, P, r, par, max(lod, 1) if not bole else lod, H, bole)
    if not bole and lod == 0:
        keep = grow.simplify(P[ch], r[ch], max(.09, r[ch[0]] * .5)); pts = P[ch][keep]; rad = r[ch][keep].copy(); rad[0] = min(r[ch[0]] * .9, r[ch[1]] * 1.4)
    t = float(rad[min(1, len(rad) - 1)])
    s = [9 if bole else 6 if t > .10 else 5 if t > .06 else 4 if t > .03 else 3, 6 if bole else 4 if t > .08 else 3, 4 if bole else 3][lod]
    return pts, rad, s


# ---------------------------------------------------------------- broadleaf skeleton
def broadleaf(spec, rng):
    """trunk and main limbs from grow.py, then foliage masses packed evenly over a rounded crown, then twigs to each."""
    sk, H, stray = grow.broadleaf(dict(spec, clumps=1, attr=1), rng)
    P = np.array(sk.p); order = np.array(sk.order)
    bole = P[order <= 0]; bole = bole[np.argsort(bole[:, 1])]
    cb = spec['crown_base'] * H; prof = np.array(spec['profile'], float); cr = spec['clump_r']
    ph = rng.uniform(0, 6.28, 5); rough = spec.get('rough', 1.0)
    axis = lambda y: np.array([np.interp(y, bole[:, 1], bole[:, 0]), 0, np.interp(y, bole[:, 1], bole[:, 2])]) * spec.get('follow', .7)

    def R(f, a):
        lobe = 1 + rough * (.07 * math.sin(2 * a + ph[0] + 3 * f) + .06 * math.sin(3 * a + ph[1] - 5 * f) + .05 * math.sin(5 * a + ph[2] + 9 * f))
        return spec['radius'] * np.interp(f, np.linspace(0, 1, len(prof)), prof) * lobe
    top = H - cr * .55; low = cb + cr * .5

    def sample(shell):
        while True:
            f = rng.random(); a = rng.uniform(0, 6.283); r = R(f, a)
            if rng.random() > r / spec['radius']: continue
            edge = max(0, r - cr * .72)
            rr = edge * rng.uniform(.90, 1.04) if shell else edge * math.sqrt(rng.random()) * .72
            if shell and f > .86: rr = edge * math.sqrt(rng.random())
            y = low + f * (top - low)
            return axis(y) + np.array([math.cos(a) * rr, y, math.sin(a) * rr])
    centres = []
    for shell, n in ((True, spec['clumps']), (False, spec['inner'])):
        cand = np.array([sample(shell) for _ in range(n * 30)])
        for _ in range(n):
            d = cKDTree(np.array(centres)).query(cand)[0] * rng.uniform(.8, 1.0, len(cand)) if centres else rng.random(len(cand))
            centres.append(cand[int(np.argmax(d))])
    centres = np.array(centres); rad = cr * rng.uniform(.80, 1.18, len(centres))
    # a branch to every mass, nearest first, leaving the older wood at a forward angle and bending up into the mass
    order = list(sk.order); base = np.nonzero((np.array(order) >= 0))[0]
    root = np.array([0, cb * .9, 0])
    todo = sorted(range(len(centres)), key=lambda i: np.linalg.norm(centres[i] - root))
    ready = [int(i) for i in base]
    for i in todo:
        c = centres[i]; Q = np.array([sk.p[j] for j in ready]); v = c - Q; L = np.linalg.norm(v, axis=1) + 1e-6
        rise = v[:, 1] / L; bole_ = np.array([sk.order[j] == 0 for j in ready])
        run = nz(np.array([sk.p[j] - sk.p[sk.par[j]] for j in ready])); fwd = (run * v).sum(1) / L
        j = ready[int(np.argmin(L * (1.25 - .35 * np.clip(rise, -1, 1) - .45 * np.clip(fwd, -.6, 1)) + (L < .5) * 9 + bole_ * .8))]
        p0 = sk.p[j]; v = c - p0; L = np.linalg.norm(v); steps = max(2, int(round(L / .55)))
        sag = UP * L * (-.10 if v[1] > 0 else .10) + rng.normal(0, .05, 3) * L; pts = [p0 + v * t + sag * 4 * t * (1 - t) for t in np.linspace(0, 1, steps + 1)[1:]]
        ids = sk.path(j, pts, 1 if sk.order[j] == 0 else sk.order[j]); ready += ids
        out = nz(nz(v) + nz(c - root) * .8 + UP * .2)
        for t in range(spec.get('twigs', 3)):       # the branch ends in a few twigs inside the mass
            d = nz(out * (.9 if t == 0 else .25) + rand_unit(rng) * (.35 if t == 0 else 1.0)); k = rad[i] * (.75 if t == 0 else .62)
            ids_ = sk.path(ids[-1] if t < 2 else ids[-2], [c + d * k * .5, c + d * k + UP * .06], sk.order[ids[-1]] + (t > 0))
            ready.append(ids_[0])
    return sk, H, centres, rad


# ---------------------------------------------------------------- leaf cards
def broad_cards(rng, spec, centres, rad, n, wood):
    """a card = middle, spine (foot to tip), face normal, clump. Half lie over the mass, half stick out of it."""
    mid = (centres.max(0) + centres.min(0)) / 2; half = np.maximum((centres.max(0) - centres.min(0)) / 2 + spec['clump_r'], 1)
    outer = np.linalg.norm((centres - mid) / half, axis=1)
    w = rad ** 2 * (.45 + outer); w /= w.sum()
    pick = np.concatenate([rng.permutation(len(centres)), rng.choice(len(centres), max(0, n - len(centres)), p=w)])[:n]
    out = []
    for c in pick:
        away = nz((centres[c] - mid) / half)
        while True:
            d = rand_unit(rng)
            if d @ away > -.45 or rng.random() < .25: break        # the side facing the trunk needs few leaves
        r = rad[c] * (.42 + .58 * rng.random() ** .55)
        p = centres[c] + d * r * np.array([1, .80, 1])
        if rng.random() < .52:
            nrm = nz(d + rng.normal(0, .42, 3))
            twig = wood.query(p)[1]; lead = nz(nz(p - wood.data[twig]) * .9 + d * np.array([1, 0, 1]) * .3 - UP * .35 + rng.normal(0, .4, 3))
            spine = nz(lead - nrm * (lead @ nrm))
        else:
            spine = nz(d + away * .25 - UP * spec.get('hang', .15) + rng.normal(0, .35, 3))
            nrm = rand_unit(rng); nrm = nz(nrm - spine * (nrm @ spine))
        out.append(dict(mid=p, spine=spine, nrm=nrm, c=int(c), d=d, tile='ab'[rng.integers(2)], flip=rng.random() < .5,
                        k=rng.uniform(.84, 1.16), cup=rng.choice([-1, 1]) * .09, phase=rng.random()))
    return out, mid, half


def turn(rng, spec, pos, mid, half):
    """how far each place in the crown has turned: one smooth field, further along at the top, outside and south (+Z)."""
    q = (pos - mid) / half; ph = rng.uniform(0, 6.28, 3); ax = [rand_unit(rng) for _ in range(3)]
    noise = sum(np.sin(pos @ v * f + p) * a for v, f, p, a in zip(ax, (.5, .9, 1.7), ph, (.6, .35, .2)))
    return spec['tone'] + spec.get('spread', 1) * (.16 * q[:, 1] + .22 * (np.linalg.norm(q, axis=1) - .75) + .06 * q[:, 2] + .13 * noise)


# ---------------------------------------------------------------- one card as two triangles, bent on the diagonal
def quad(c, atlas, tile, S):
    t = ATLAS[atlas][tile]; u0, u1, v0, v1 = t['box']; cx, cy = t['cell']; S = S * c['k']
    side = nz(np.cross(c['spine'], c['nrm'])); fl = -1 if c['flip'] else 1; um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    pos = np.array([c['at'] + c['spine'] * ((v - vm) * S) + side * ((u - um) * S * fl) + c['nrm'] * (c['cup'] * S * b)
                    for u, v, b in ((u0, v0, 1), (u1, v0, -1), (u1, v1, 1), (u0, v1, -1))])
    uv = np.array([((cx + u) / 4, (cy + 1 - v) / 4) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
    idx = np.array([(0, 1, 2), (0, 2, 3)])
    return pos, uv, idx if fl > 0 else idx[:, ::-1], side * fl


def quad_area(p): return float(sum(np.linalg.norm(np.cross(p[b] - p[a], p[c] - p[a])) for a, b, c in ((0, 1, 2), (0, 2, 3))) / 2)


TODAY = {k: glb_area(f'{FL}/today/today_{i}/lod0.glb') for k, i in (('broadleaf3', 4), ('conifer3', 3))}


def build(name):
    base, seed, over = TREES[name]; spec = dict(SPECIES[base][0], **over); rng = np.random.default_rng(seed)
    conif = spec.get('conifer', False); atlas = 'conifer3' if conif else 'broadleaf3'
    sk, H, centres, rad = broadleaf(spec, rng)
    P, par, kids, load, r, cum, chains = grow.analyse(sk, spec, H)
    n = len(P); order = np.array(sk.order); sway = np.zeros(n)
    for i in range(1, n):
        if order[i] > 0: sway[i] = min(1, sway[par[i]] + np.linalg.norm(P[i] - P[par[i]]) / spec.get('sway_len', 6.0))
    size = [r[ch[min(1, len(ch) - 1)]] * (1 + .25 * min(cum[ch[-1]] - cum[ch[0]], 8)) for ch, _ in chains]; size[0] = 1e9
    rank = sorted(range(len(chains)), key=lambda i: -size[i]); limb = rng.random(len(chains)); ph = rng.uniform(0, 6.28)

    # ------------------------------------------------ wood, three levels
    woods = []
    for lod in range(3):
        wood = Mesh(); used = {}; spent = 0
        for ci in rank:
            ch, parent = chains[ci]
            if len(ch) < 2 or (parent >= 0 and parent not in used): continue
            pp, rr, s = plan(ch, P, r, par, lod, H, ch[0] == 0); cost = 2 * s * (len(pp) - 1)
            if ci and spent + cost > spec['wood'][lod]: continue
            sw = np.interp(np.linspace(0, 1, len(pp)), np.linspace(0, 1, len(ch)), sway[ch])
            tube(wood, pp, rr, s, H, 1, sw, limb[ci], ph, ch[0] == 0); spent += cost; used[ci] = (pp, sw)
        woods.append((wood.done(), used)); need = sum(2 * s * (len(p) - 1) for p, _, s in (plan(ch, P, r, par, lod, H, ch[0] == 0) for ch, _ in chains if len(ch) > 1)) if lod == 0 else need
    seg = [(a + (b - a) * t, sa + (sb - sa) * t) for pp, sw in woods[0][1].values() for a, b, sa, sb in zip(pp[:-1], pp[1:], sw[:-1], sw[1:])
           for t in np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / .12) + 1))]
    wp = np.array([s[0] for s in seg]); ws = np.array([s[1] for s in seg]); wtree = cKDTree(wp)

    bare = int((wtree.query(centres)[0] > .5).sum())

    # ------------------------------------------------ leaves
    count = [(CAP[l] - woods[l][0].tris) // 2 for l in range(3)]
    cards, mid, half = broad_cards(rng, spec, centres, rad, count[0], wtree)
    limit = TODAY[atlas][0] * (H / TODAY[atlas][1]) ** 2 * AREA_LIMIT
    tiles = {0: lambda c: f"{spec['leaf']}_{c['tile']}", 1: lambda c: f"{spec['leaf']}_far", 2: lambda c: f"{spec['leaf']}_far"}
    for c in cards: c['at'] = c['mid']
    def side_for(cs, lod, share):       # tile side in metres that spends the given share of the leaf area allowed
        return math.sqrt(limit * share / sum(quad_area(quad(c, atlas, tiles[lod](c), 1.0)[0]) for c in cs))
    # the allowance follows the finished height, so measure that first
    S0 = side_for(cards, 0, spec.get('area', .97)); top = max(quad(c, atlas, tiles[0](c), S0)[0][:, 1].max() for c in cards)
    limit *= (top / H) ** 2; S0 = side_for(cards, 0, spec.get('area', .97))
    for c in cards:                       # no loose sprays: pull a foot that hangs in the air towards its twig
        foot = quad(c, atlas, tiles[0](c), S0)[0][:2].mean(0); d, j = wtree.query(foot)
        if d > .34: c['mid'] = c['mid'] + (wp[j] - foot) * (1 - .34 / d)
        c['at'] = c['mid']; c['sway'] = float(ws[j])
    pos = np.array([c['mid'] for c in cards]); ctone = rng.normal(0, .07, len(centres))
    T = turn(rng, spec, pos, mid, half)
    ao = occlusion([dict(base=c['mid'] - c['spine'] * S0 * .5, spine=c['spine'], size=S0 * 1.15) for c in cards])
    far = tiles[1](cards[0]); mean = [np.array(ATLAS[atlas][tiles[0](dict(tile=t))]['mean_linear']) for t in 'ab'] + [np.array(ATLAS[atlas][far]['mean_linear'])]
    for c, t in zip(cards, T):
        col = ramp(spec['leaf'], t + ctone[c['c']] + rng.normal(0, .06)) * rng.uniform(.90, 1.10); c['col'] = col
    # spread the picks for the far levels evenly through the crown
    cell = np.floor(pos / 1.5).astype(int); seen = {}; rk = np.zeros(len(cards)); key = rng.random(len(cards))
    for i in np.argsort(key):
        k = tuple(cell[i]); seen[k] = seen.get(k, 0) + 1; rk[i] = seen[k] + key[i] * .9
    order_ = np.argsort(rk)

    d = f'{OUT3}/{name}'; os.makedirs(d, exist_ok=True); tris = []; areas = []
    for lod in range(3):
        wood = woods[lod][0]; cs = [cards[i] for i in order_[:count[lod]]]
        if lod:                           # far off you look level: cards that stand up never show as a thin slanting blade
            cs = [dict(c) for c in cs]
            for c in cs:
                nn = nz(c['nrm'] * np.array([1, .55 if lod == 1 else .35, 1])); up = nz(c['spine'] + UP * (.3 if lod == 1 else .6)); c['spine'] = nz(up - nn * (up @ nn)); c['nrm'] = nn
        S = S0 if lod == 0 else side_for(cs, lod, spec.get('area', .97))
        wood.aux[:, 0] = np.clip(ao(wood.pos.astype(float)) * 1.05 - .10 + .45 * np.clip(1.3 - wood.pos[:, 1] / spec['crown_base'] / H, 0, 1), .03, 1); wood.col[:, :3] = spec.get('bark_tint', .72)      # wood inside the crown is in the shade
        leaves = Mesh(); total = 0
        for c in cs:
            if lod:                       # bigger cards sit further in, so the outline stays where it was
                off = c['mid'] - centres[c['c']]; L = np.linalg.norm(off) + 1e-6
                c['at'] = centres[c['c']] + off * max(.10, 1 - .40 * (S - S0) / L)
                far_ = c['at'] - mid; c['at'] = mid + far_ * (1 - .16 * (S - S0) / half.mean())
            p, uv, idx, side = quad(c, atlas, tiles[lod](c), S); total += quad_area(p)
            q = (p - mid) / half; kn = nz(p - (centres[c['c']] - nz(centres[c['c']] - mid) * rad[c['c']] * .45))
            face = c['nrm'] if c['nrm'] @ (c['d'] + nz(q.mean(0)) * .5) > 0 else -c['nrm']
            N = nz(kn * .55 + nz(q / half) * .30 + UP * .18 + face * (.30, .20, .08)[lod])
            Tn = nz(side - N * (N @ side)[:, None]); wsign = np.where((np.cross(N, Tn) @ c['spine']) > 0, 1.0, -1.0)
            inclump = np.linalg.norm(p - centres[c['c']], axis=1) / rad[c['c']]
            occ = np.clip(ao(p) ** 1.25 * np.clip(.30 + .75 * inclump, .3, 1) * np.clip(.25 + .95 * np.linalg.norm(q, axis=1), .3, 1), .03, 1)
            m = mean[2] if lod else mean['ab'.index(c['tile'])]
            col = c['col'] / m; col = col / max(1, col.max())
            shade = np.array([.90, .90, 1.0, 1.0])[:, None]
            leaves.add(idx, pos=p, nrm=N, tan=np.c_[Tn, wsign], uv=uv, wind=np.c_[np.clip(p[:, 1] / H, 0, 1) ** 2, np.full(4, c['sway'])],
                       flut=np.c_[np.full(4, c['phase']), [0, 0, 1, 1]], aux=np.c_[occ, np.ones(4)], col=np.c_[np.clip(col * shade, 0, 1), np.ones(4)])
        leaves.done(); leaves.pos[:, 1] = np.maximum(leaves.pos[:, 1], .25)
        if lod: leaves.pos[:, 1] = np.minimum(leaves.pos[:, 1], top - .1 + np.maximum(leaves.pos[:, 1] - top + .1, 0) * .3)
        bark = f"bark_{spec['bark']}"
        write_glb(f'{d}/lod{lod}.glb', [(wood, dict(name=bark, albedo=f'../textures/{bark}_albedo.png', normal=f'../textures/{bark}_normal.png', rough=.9)),
                                        (leaves, dict(name=f'leaf_{atlas}', albedo=f'../textures/{atlas}_albedo.png', normal=f'../textures/{atlas}_normal.png', rough=.65, cut=True))])
        tris.append({'total': wood.tris + leaves.tris, 'bark': wood.tris, 'leaves': leaves.tris, 'cards': len(cs), 'card_side_m': round(S, 2)}); areas.append(round(total))
        if lod == 0:
            allp = np.concatenate([wood.pos, leaves.pos]); top = float(allp[:, 1].max())
            crown = float(np.percentile(np.hypot(leaves.pos[:, 0], leaves.pos[:, 2]), 97)); lowleaf = float(np.percentile(leaves.pos[:, 1], 1))
            bounds = {'min': allp.min(0).round(3).tolist(), 'max': allp.max(0).round(3).tolist()}
    for m in ('albedo', 'normal'): shutil.copyfile(f'{FL}/out/textures/{bark}_{m}.png', f'{OUT3}/textures/{bark}_{m}.png')
    lim = TODAY[atlas][0] * (top / TODAY[atlas][1]) ** 2 * AREA_LIMIT
    json.dump({'name': name, 'species': spec['species'], 'height': round(top, 2), 'crown_radius': round(crown, 2), 'stems': spec.get('stems', 1), 'triangles': tris,
               'leaf_card_area_m2': areas, 'leaf_area_limit_m2': round(lim), 'lowest_leaf_m': round(lowleaf, 2), 'bounds': bounds, 'leaf_atlas': atlas, 'bark': bark,
               'caps': CAP, 'no_impostor': True}, open(f'{d}/tree.json', 'w'), indent=1)
    leaf_cm = 100 * S0 * ATLAS[atlas][tiles[0](cards[0])]['leaf']
    return (f'{name} H {top:.1f} R {crown:.1f} ' + ' '.join(f"L{i} {t['total']} (bark {t['bark']}, {t['cards']} x {t['card_side_m']} m, {a} m2)" for i, (t, a) in enumerate(zip(tris, areas)))
            + f' | wood wanted {need} | bare masses {bare}/{len(centres)} | limit {lim:.0f} m2 | leaf {leaf_cm:.0f} cm')


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool:
        for line in pool.map(build, WANT or list(TREES)): print(line)
