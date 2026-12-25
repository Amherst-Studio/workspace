"""Round 2 foliage on the round 1 skeletons (sugar_maple_1, white_pine_1 only).
usage: geo/run.sh py flora/src/grow2.py OUT2"""
import sys, os, json, math
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT2 = sys.argv[1]
sys.path.insert(0, HERE)
sys.argv[1] = os.path.join(HERE, '..', 'out')
import grow
from grow import nz, UP, Mesh, tube, write_glb, chain_plan, occlusion
from species import SPECIES

HYBRID = 'hybrid' in sys.argv[2:]
TODAY = os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','today','textures')


def hybrid_atlas():
    """today's Canopy sprays (northern_foliage.png, 4x4): maple tiles 4 and 12, pine tiles 6, 7, 14, 15."""
    os.makedirs(f'{OUT2}/textures', exist_ok=True)
    al = np.array(Image.open(f'{TODAY}/today_albedo.png'))[..., 3] / 255
    T = al.shape[0] // 4
    out = {}
    for kind, keys, tiles in (('maple', ['m0', 'm1', 'm2', 'm3'], [4, 12, 4, 12]), ('pine', ['top0', 'top1', 'side0', 'side1'], [6, 7, 14, 15])):
        out[kind] = {}
        for key, t in zip(keys, tiles):
            a = al[(t // 4) * T:(t // 4 + 1) * T, (t % 4) * T:(t % 4 + 1) * T]
            ys, xs = np.nonzero(a > .4)
            out[kind][key] = {'cell': [t % 4, t // 4], 'box': [xs.min() / T, xs.max() / T, 1 - ys.max() / T, 1 - ys.min() / T], 'mean_linear': [1, 1, 1]}
        for m in ('albedo', 'normal', 'translucency'):
            Image.open(f'{TODAY}/today_{m}.png').save(f'{OUT2}/textures/{kind}_{m}.png')
    out['leaf_width_frac'] = [.033, .039, .045]     # measured by eye on a 4x zoom of tile 4
    out['needle_len_frac'] = [.05, .065, .08]
    return out, 4


ATLAS, GRID = hybrid_atlas() if HYBRID else (json.load(open(f'{OUT2}/textures/atlas.json')), 2)
CAP = (7000, 2500, 700)

# ramp positions 0..1: linear leaf albedo (maple) or needle tint (pine)
RAMPS = {
    'maple': [(0, (.070, .125, .030)), (.22, (.16, .19, .034)), (.42, (.40, .27, .032)), (.62, (.42, .145, .020)),
              (.80, (.34, .075, .016)), (1.0, (.20, .030, .016))],
    'pine': [(0, (.62, .74, .60)), (.55, (.66, .74, .55)), (.75, (.80, .74, .42)), (1.0, (.86, .58, .28))],
}
# preset = (shift added to the tree's turn value, colour multiplier)
PRESETS = {'maple': [(-.40, (1, 1, 1)), (0, (1, 1, 1)), (.16, (.86, .80, .80))],
           'pine': [(-.15, (1, 1, 1)), (0, (1, 1, 1)), (.22, (1, .96, .92))]}


if HYBRID:
    # today's textures carry their own colour: the ramp is only a gentle multiplier
    RAMPS = {'maple': [(0, (.9, 1.25, .8)), (.35, (1.05, 1.18, .9)), (.6, (1.12, 1.1, 1)), (1.0, (.92, .68, .8))],
             'pine': [(0, (.92, .95, .95)), (.55, (1, 1, 1)), (1.0, (1.0, .85, .55))]}
    PRESETS = {'maple': [(-.35, (1, 1, 1)), (0, (1, 1, 1)), (.25, (.88, .82, .85))], 'pine': PRESETS['pine']}


def ramp(kind, t):
    xs = [p[0] for p in RAMPS[kind]]
    return np.stack([np.interp(np.clip(t, 0, 1), xs, [p[1][i] for p in RAMPS[kind]]) for i in range(3)], -1)


def write_ramps():
    for kind in RAMPS:
        t = np.linspace(0, 1, 256)
        mean = 1.0 if kind == 'pine' or HYBRID else np.mean([ATLAS[kind][k]['mean_linear'] for k in ATLAS[kind]], 0)
        rows = [np.clip(ramp(kind, t + s) * np.array(m) / mean / (1.4 if HYBRID else 1), 0, 1) for s, m in PRESETS[kind]]
        img = np.stack([np.where(r <= .0031308, r * 12.92, 1.055 * r ** (1 / 2.4) - .055) for r in rows])
        Image.fromarray((img * 255 + .5).astype(np.uint8), 'RGB').save(f'{OUT2}/textures/{kind}_ramp.png')


def turn_value(rng, pos, mid, rad, kind):
    """one smooth field per tree: top, outside and sunny side further along, plus soft patches."""
    q = (pos - mid) / rad
    outer = np.clip(np.linalg.norm(q, axis=-1), 0, 1.2)
    ph = rng.uniform(0, 6.28, (3, 3))
    noise = sum(np.sin(pos @ nz(rng.normal(0, 1, 3)) * f + ph[i, 0]) * a for i, (f, a) in enumerate([(.55, .6), (.95, .3), (1.6, .15)]))
    if kind == 'pine':
        return np.clip(.30 + .55 * np.clip(.65 - outer, 0, 1) + .10 * noise, 0, 1)
    sun = q[..., 2]          # +Z of the model; turn the instance so this faces south
    return np.clip(.60 + .17 * q[..., 1] + .16 * (outer - .7) + .07 * sun + .13 * noise, 0, 1)


def rand_unit(rng):
    return nz(rng.normal(0, 1, 3))


def maple_cards(rng, spec, sk, P, centres, n):
    mid = (centres.max(0) + centres.min(0)) / 2
    rad = np.maximum((centres.max(0) - centres.min(0)) / 2, 1)
    outer = np.linalg.norm((centres - mid) / rad, axis=1)
    w = .5 + outer; w /= w.sum()
    n_fill = int(n * .10)
    counts = np.floor(w * (n - n_fill)).astype(int)
    counts[np.argsort(-(w * (n - n_fill) - counts))[:n - n_fill - counts.sum()]] += 1
    cards = []
    inner = np.nonzero(np.array(sk.order) > 0)[0]
    inner = inner[np.linalg.norm((P[inner] - mid) / rad, axis=1) < .65]
    for c, k in enumerate(counts):
        for i in range(k):
            # spread over a flattened dome around the clump so it reads as one layered mass
            d = rand_unit(rng)
            d[1] = abs(d[1]) * .8 - .28
            d = nz(d)
            r = .55 + .45 * rng.random()
            centre = centres[c] + d * np.array([1.0, .62, 1.0]) * r
            radial = nz((centre - mid) * np.array([1, 0, 1]))
            nrm = nz(d * .7 + UP * .55 + radial * .35 + rng.normal(0, .3, 3))
            cards.append((centre, nrm, c, 1.0))
    for i in range(n_fill):
        p = P[rng.choice(inner)] + rng.normal(0, .5, 3)
        cards.append((p, nz(rand_unit(rng) * .6 + UP * .7), int(np.argmin(np.linalg.norm(centres - p, axis=1))), .9))
    out = []
    for centre, nrm, c, k in cards:
        radial = nz((centre - mid) * np.array([1, 0, 1]))
        lead = nz(radial * .6 - UP * .25 + rng.normal(0, .6, 3))
        spine = nz(lead - nrm * np.dot(lead, nrm))
        size = spec['card'] * rng.uniform(.85, 1.15) * k
        out.append(dict(centre=centre, spine=spine, nrm=nrm, size=size, c=c, tile=f'm{rng.integers(4)}',
                        flip=rng.random() < .5, cup=.17, phase=rng.random()))
    return out, mid, rad


def pine_cards(rng, spec, sk, P, centres, tips, n):
    """each plume is a side view card (upswept tufts, seen from eye level) plus a tilted top card."""
    mid = (centres.max(0) + centres.min(0)) / 2
    rad = np.maximum((centres.max(0) - centres.min(0)) / 2, 1)
    w = np.array([t[3] for t in tips]); w = w / w.sum()
    n_sites = n // 2
    pick = rng.choice(len(tips), n_sites, p=w, replace=len(tips) < n_sites)
    cards = []
    for i in pick:
        node, d, c, weight = tips[i]
        flat = nz(np.array([d[0], 0, d[2]]) + 1e-6)
        spine = nz(flat + UP * rng.uniform(.0, .3) + rng.normal(0, .12, 3))
        size = spec['card'] * rng.uniform(.82, 1.18)
        centre = P[node] + spine * size * .05 + rng.normal(0, .12, 3)
        side = nz(np.cross(spine, UP))
        for kind in ('side', 'top'):
            if kind == 'side':
                # width axis of the card (side = spine x nrm) must point to the sky
                lean = rng.uniform(-.35, .35)
                nrm = nz(side * math.cos(lean) + UP * math.sin(lean))
                if np.cross(spine, nrm)[1] < 0: nrm = -nrm
                cen = centre + UP * size * .10
                cup = .10
            else:
                tilt = side * rng.uniform(-.5, .5) - flat * rng.uniform(0, .25)
                nrm = nz(UP + tilt)
                cen = centre + UP * size * .08 + side * rng.uniform(-.3, .3) * size
                cup = .16
            sp = nz(spine - nrm * np.dot(spine, nrm))
            cards.append(dict(centre=cen, spine=sp, nrm=nrm, size=size * (1 if kind == 'side' else .92), c=c,
                              tile=f'{kind}{rng.integers(2)}', flip=False, cup=cup, phase=rng.random()))
    return cards, mid, rad


def quad_of(c, atlas, scale, lod):
    """a cupped hexagon (6 verts, 4 tris) for the near levels, a quad (2 tris) far away."""
    t = ATLAS[atlas][c['tile']]
    u0, u1, v0, v1 = t['box']; cx, cy = t['cell']
    S = c['size'] * scale
    spine, nrm = c['spine'], c['nrm']
    side = nz(np.cross(spine, nrm))
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    fl = -1 if c['flip'] else 1
    pos = []; uv = []; h = []
    q = .2 * (v1 - v0)
    if lod < 2:
        pts = [(um, v0, 1), (u1, v0 + q, 0), (u1, v1 - q, 0), (um, v1, 1), (u0, v1 - q, 0), (u0, v0 + q, 0)]
        idx = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]
    else:
        iu, iv = .05 * (u1 - u0), .05 * (v1 - v0)
        pts = [(u0 + iu, v0 + iv, 0), (u1 - iu, v0 + iv, 0), (u1 - iu, v1 - iv, 0), (u0 + iu, v1 - iv, 0)]
        idx = [(0, 1, 2), (0, 2, 3)]
    for u, v, mid in pts:
        p = c['centre'] + spine * ((v - vm) * S) + side * ((u - um) * S * fl) + nrm * ((c['cup'] * S * (mid - .5)) * (lod < 2))
        pos.append(p); uv.append(((cx + u) / GRID, (cy + 1 - v) / GRID)); h.append((v - v0) / (v1 - v0))
    if c['flip']: idx = [(a, cc, b) for a, b, cc in idx]
    return np.array(pos), np.array(uv), np.array(h), np.array(idx)


def area_of(pos, idx):
    v = pos[idx]
    return float(np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1).sum() / 2)


def build(name, kind, seed, ncards, card, wood_plan):
    if HYBRID:
        card = {'sugar_maple': 1.11, 'white_pine': 1.42}[name]
        ncards = {'sugar_maple': 800, 'white_pine': 760}[name]
    spec = dict(SPECIES[name][0]); spec['card'] = card
    rng = np.random.default_rng(seed)
    conif = spec.get('conifer', False)
    if conif:
        sk, H, centres, tips = grow.conifer(spec, rng)
    else:
        sk, H, centres = grow.broadleaf(spec, rng)
    P, par, kids, load, r, cum, chains = grow.analyse(sk, spec, H)
    n = len(P); order = np.array(sk.order)
    sway = np.zeros(n)
    for i in range(1, n):
        if order[i] > 0: sway[i] = min(1, sway[par[i]] + np.linalg.norm(P[i] - P[par[i]]) / spec.get('sway_len', 6.0))
    rng = np.random.default_rng(seed + 1000)
    if conif:
        cards, mid, rad = pine_cards(rng, spec, sk, P, centres, tips, ncards)
    else:
        cards, mid, rad = maple_cards(rng, spec, sk, P, centres, ncards)
    pos_c = np.array([c['centre'] for c in cards])
    T = turn_value(rng, pos_c, mid, rad, kind)
    for c, t in zip(cards, T):
        c['t'] = float(np.clip(t + rng.normal(0, .02), 0, 1)); c['lum'] = rng.uniform(.95, 1.05)
    ao = occlusion([dict(base=c['centre'] - c['spine'] * c['size'] * .45, spine=c['spine'], size=c['size'] * .9) for c in cards])
    size = [r[ch[min(1, len(ch) - 1)]] * (1 + .25 * min(cum[ch[-1]] - cum[ch[0]], 8)) for ch, _ in chains]
    size[0] = 1e9
    rank = sorted(range(len(chains)), key=lambda i: -size[i])
    ph = rng.uniform(0, 6.28); limbphase = rng.random(len(chains))
    # spread the far picks evenly through the crown
    key = rng.random(len(cards))
    cell = np.floor(pos_c / 1.5).astype(int); seen = {}; rk = np.zeros(len(cards))
    for i in np.argsort(key):
        k = tuple(cell[i]); seen[k] = seen.get(k, 0) + 1; rk[i] = seen[k] + key[i] * .9
    pickorder = np.argsort(rk)
    mean = 1.0 if conif or HYBRID else np.mean([ATLAS[kind][k]['mean_linear'] for k in ATLAS[kind]], 0)
    mats = [dict(name=f"bark_{spec['bark']}", albedo=f"../textures/bark_{spec['bark']}_albedo.png", normal=f"../textures/bark_{spec['bark']}_normal.png", rough=.9),
            dict(name=f'leaf_{kind}', albedo=f'../textures/{kind}_albedo.png', normal=f'../textures/{kind}_normal.png', rough=.7, cut=True)]
    d = f'{OUT2}/{name}_1'; os.makedirs(d, exist_ok=True)
    tris = []; areas = []
    full_area = sum(area_of(*(lambda q: (q[0], q[3]))(quad_of(c, kind, 1, 0))) for c in cards)
    count = {0: len(cards), 1: 420, 2: 260}
    near = cKDTree(np.array([c['centre'] for c in cards]))
    for lod in (0, 1, 2):
        wood = Mesh(); used = {}; uswy = {}; spent = 0
        for ci in rank:
            ch, parent = chains[ci]
            if len(ch) < 2 or (parent >= 0 and parent not in used): continue
            pp, rr, s = chain_plan(ch, P, r, par, lod, H, ch[0] == 0)
            if ci:
                ok = (near.query(pp)[0] < .6) | (rr > .07)
                last = int(np.nonzero(ok)[0].max()) if ok.any() else 0
                if last < 1: continue
                pp, rr = pp[:last + 1], rr[:last + 1]
            cost = 2 * s * (len(pp) - 1)
            if ci and spent + cost > wood_plan[lod]: continue
            spent += cost; used[ci] = pp
            uswy[ci] = np.interp(np.linspace(0, 1, len(pp)) * (1 if ci == 0 else min(1, len(pp) / max(len(ch), 2) * 1.5)), np.linspace(0, 1, len(ch)), sway[ch])
            tube(wood, pp, rr, s, H, 1, uswy[ci], limbphase[ci], ph, ch[0] == 0)
        if lod == 0:
            wp = []; ws = []
            for ci, pp in used.items():
                for j, (a, b) in enumerate(zip(pp[:-1], pp[1:])):
                    k = max(2, int(np.linalg.norm(b - a) / .12) + 1); t = np.linspace(0, 1, k)
                    wp.append(a + (b - a) * t[:, None]); ws.append(uswy[ci][j] + (uswy[ci][j + 1] - uswy[ci][j]) * t)
            wp = np.concatenate(wp); ws = np.concatenate(ws); tree = cKDTree(wp)
            foot = np.array([quad_of(c, kind, 1, 0)[0][0] for c in cards])
            dist, j = tree.query(foot)
            for i, c in enumerate(cards): c['sway'] = float(ws[j[i]])
            # no connector twigs (they read as wires): slide loose sprays in towards the wood instead
            for i in np.nonzero(dist > .42)[0]:
                cards[i]['centre'] = cards[i]['centre'] + (wp[j[i]] - foot[i]) * (1 - .42 / dist[i])
            near = cKDTree(np.array([c['centre'] for c in cards]))
            pos_c = np.array([c['centre'] for c in cards])
        wood.done()
        wood.aux[:, 0] = .35 + .65 * ao(wood.pos.astype(float))
        nc = min(count[lod], len(cards), (CAP[lod] - wood.tris) // (4 if lod < 2 else 2))
        chosen = [cards[i] for i in pickorder[:nc]]
        # keep the same leaf area at every level
        base_area = sum(area_of(q[0], q[3]) for q in (quad_of(c, kind, 1, lod) for c in chosen))
        scale = 1.0 if lod == 0 else math.sqrt(full_area / base_area) * (.95 if lod == 1 else .9)
        leaves = Mesh(); total = 0
        for c in chosen:
            pos, uv, h, idx = quad_of(c, kind, scale, lod)
            total += area_of(pos, idx)
            q = (pos - mid) / rad
            kn = nz(pos - (centres[c['c']] - UP * .5))
            face = c['nrm'] if np.dot(c['nrm'], q.mean(0)) > 0 else -c['nrm']
            N = nz(nz(q / rad) * .45 + kn * .55 + UP * .35 + face * .12)
            side = nz(np.cross(c['spine'], c['nrm'])) * (-1 if c['flip'] else 1)
            Tn = nz(side - N * (N @ side)[:, None])
            wsign = np.where((np.cross(N, Tn) @ c['spine']) > 0, 1.0, -1.0)
            occ = ao(pos)
            # the heart of the crown is darker, whatever the voxel estimate says
            occ = np.clip(occ * np.clip(.35 + .8 * np.linalg.norm(q, axis=1), .4, 1), .15, 1)
            if HYBRID:
                occ = .5 + .5 * occ     # today's textures are already shaded inside the spray
            col = np.clip(ramp(kind, c['t']) * c['lum'] / mean / (1.4 if HYBRID else 1), 0, 1)
            m = len(pos)
            leaves.add(idx, pos=pos, nrm=N, tan=np.c_[Tn, wsign], uv=uv, wind=np.c_[np.clip(pos[:, 1] / H, 0, 1) ** 2, np.full(m, c['sway'])],
                       flut=np.c_[np.full(m, c['phase']), h], aux=np.c_[occ, np.full(m, c['t'])], col=np.c_[np.tile(col, (m, 1)), np.ones(m)])
        leaves.done()
        leaves.pos[:, 1] = np.where(leaves.pos[:, 1] < .3, .3 - (.3 - leaves.pos[:, 1]) * .1, leaves.pos[:, 1])
        write_glb(f'{d}/lod{lod}.glb', [(wood, mats[0]), (leaves, mats[1])])
        tris.append({'total': wood.tris + leaves.tris, 'bark': wood.tris, 'leaves': leaves.tris, 'cards': len(chosen)})
        areas.append(round(total))
        if lod == 0:
            allp = np.concatenate([wood.pos, leaves.pos]); top = float(allp[:, 1].max())
            low_leaf = float(np.percentile(leaves.pos[:, 1], 1))
            crown = float(np.percentile(np.hypot(leaves.pos[:, 0], leaves.pos[:, 2]), 97))
            bounds = {'min': allp.min(0).round(3).tolist(), 'max': allp.max(0).round(3).tolist()}
            sizes = np.array([c['size'] for c in cards])
    frac = ATLAS['leaf_width_frac' if kind == 'maple' else 'needle_len_frac']
    what = 'leaf width' if kind == 'maple' else 'needle length'
    dims = [round(float(frac[i] * np.percentile(sizes, q) * 100), 1) for i, q in ((0, 10), (1, 50), (2, 90))]
    info = {'name': f'{name}_1', 'species': spec['species'], 'height': round(top, 2), 'crown_radius': round(crown, 2), 'stems': 1,
            'triangles': tris, 'leaf_card_area_m2': areas, 'card_side_m': round(float(np.median(sizes)), 2),
            f"{what.replace(' ', '_')}_cm_p10_p50_p90": dims, 'lowest_leaf_m': round(low_leaf, 2), 'bounds': bounds,
            'leaf_atlas': kind, 'ramp': f'textures/{kind}_ramp.png', 'caps': CAP, 'no_impostor': True}
    json.dump(info, open(f'{d}/tree.json', 'w'), indent=1)
    print(f"{name}_1 H {top:.1f} R {crown:.1f} " + ' '.join(f"L{i} {t['total']} (bark {t['bark']}, {t['cards']} cards, {a} m2)" for i, (t, a) in enumerate(zip(tris, areas)))
          + f' | card {np.median(sizes):.2f} m, {what} cm p10/50/90 {dims}')


def today_budget():
    """today's Canopy trees (port) scaled to the same height: 1.3x their card area."""
    sys.path.insert(0, HERE)
    import check_area
    for name, i, h in (('sugar_maple_1', 4, 14.0), ('white_pine_1', 3, 20.1)):
        a, top = check_area.area(os.path.join(HERE,'..','today',f'today_{i}','lod0.glb'))
        print(f'today for {name}: height {top:.1f} m, card area {a:.0f} m2, at {h} m {a * (h / top) ** 2:.0f} m2, 1.3x = {1.3 * a * (h / top) ** 2:.0f} m2')


write_ramps()
today_budget()
build('sugar_maple', 'maple', 11, 800, 1.085, (2900, 900, 140))
build('white_pine', 'pine', 7, 950, 1.6, (2900, 800, 130))
