"""Round 2 sprays: many small leaves (maple) and real needle bundles (white pine).
1024 px atlas of 4 x 512 tiles per species. usage: geo/run.sh py flora/src/leaves2.py OUT2/textures"""
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

OUT = sys.argv[1]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'leaves.py')).read().replace('\nmain()\n', '\n')
exec(src)

LEAF_PX = 80          # leaf length on the 1024 canvas; width = 1.2 x this
NEEDLE_PX = (48, 82)  # white pine needle length on the 1024 canvas


def blob(rng, cx=512, cy=505, rx=430, ry=460):
    ph = rng.uniform(0, 6.28, 3)
    def inside(x, y):
        a = math.atan2((y - cy) / ry, (x - cx) / rx)
        r = 1 + .14 * math.sin(3 * a + ph[0]) + .10 * math.sin(5 * a + ph[1]) + .07 * math.sin(9 * a + ph[2])
        return math.hypot((x - cx) / rx, (y - cy) / ry) < r * .95
    return inside


def maple_tile(rng, tpls, widths):
    cv = Canvas()
    twigcol = np.array([66, 50, 40])
    main = qbez((512, 1016), (512 + rng.uniform(-80, 80), 700), (512 + rng.uniform(-60, 60), 200), 24)
    twigs = [main]
    for i in range(9):
        k = int((.08 + .8 * i / 9) * 23)
        o = main[k]
        a = (1 if i % 2 else -1) * rng.uniform(.7, 1.25)
        d = np.array([math.sin(a), -math.cos(a)])
        L = rng.uniform(220, 380) * (1 - .3 * i / 9)
        twigs.append(qbez(o, o + d * L * .55, o + d * L + np.array([0, -60]), 10))
    for i, t in enumerate(twigs):
        cv.line(t, np.linspace(10 if i == 0 else 5, 2, len(t)), twigcol)
    wood = np.concatenate(twigs)
    inside = blob(rng)
    pts = []
    for _ in range(9000):
        if len(pts) >= 165: break
        p = np.array([rng.uniform(40, 984), rng.uniform(20, 960)])
        if not inside(*p): continue
        if pts and np.min(np.linalg.norm(np.array(pts) - p, axis=1)) < LEAF_PX * .56: continue
        pts.append(p)
    for i, p in enumerate(rng.permutation(np.array(pts))):
        q = wood[np.argmin(np.linalg.norm(wood - p, axis=1))]
        d = p - q
        ang = math.atan2(d[0], -d[1]) + rng.uniform(-.9, .9)
        ang = math.atan2(math.sin(ang), math.cos(ang) - .25)
        L = LEAF_PX * rng.uniform(.85, 1.15)
        base = p - np.array([math.sin(ang), -math.cos(ang)]) * L * .45
        cv.line([q, base], [2.2, 1.8], twigcol * 1.2)
        sq = [1, 1]; sq[rng.integers(2)] = rng.uniform(.7, 1.0)
        # small variation only: the zone colour comes from the tree, not the atlas
        lum = rng.uniform(.9, 1.08); hue = rng.uniform(-.035, .035)
        cv.leaf(tpls[rng.integers(len(tpls))], base, ang, L, sq, rng.normal(0, .3, 2), .8 + .3 * i / len(pts),
                np.array([lum * (1 + hue), lum, lum * (1 - hue)]))
        widths.append(1.2 * L * sq[0] / 1024)   # leaf width as a fraction of the card side
    return cv


def bundle_tuft(cv, rng, p, ang, shade, spread, lengths, n=9):
    """a soft star of five-needle bundles; the gaps between bundles stay open."""
    for b in range(n):
        a = ang + (b / (n - 1) - .5) * 2 * spread + rng.normal(0, .12)
        base = np.array(p) + rng.normal(0, 4, 2)
        L = rng.uniform(*NEEDLE_PX)
        col = np.array([108, 140, 96]) * shade * rng.uniform(.82, 1.2)
        for k in range(5):
            aa = a + (k - 2) * .065 + rng.normal(0, .02)
            d = np.array([math.sin(aa), -math.cos(aa)])
            p2 = base + d * L + np.array([0, rng.uniform(0, 9)])
            cv.line([base, base + d * L * .55, p2], [4.6, 2.6], col * rng.uniform(.9, 1.12))
            lengths.append(L / 1024)


def spaced(rng, cands, gap, n):
    out = []
    for i in rng.permutation(len(cands)):
        p = cands[i][0]
        if all(np.linalg.norm(p - q[0]) > gap for q in out):
            out.append(cands[i])
        if len(out) >= n:
            break
    return out


def pine_tile(rng, lengths, side):
    """top: a fan of shoots. side: a bough seen edge on, image up = out along the limb, image right = sky."""
    cv = Canvas()
    main = qbez((470 if side else 512, 1016), (420 if side else 512 + rng.uniform(-60, 60), 640), (500 + rng.uniform(-40, 40), 130), 30)
    twigs = [main]
    for i in range(13):
        k = int((.05 + .85 * i / 13) * 29)
        o = main[k]
        if side:
            up = i % 4 != 3
            a = rng.uniform(.6, 1.25) if up else -rng.uniform(.9, 1.4)
            L = rng.uniform(180, 390 if up else 200) * (1 - .35 * i / 13)
            lift = np.array([L * .22 if up else -10, -L * .25])
        else:
            a = (1 if i % 2 else -1) * rng.uniform(.7, 1.2)
            L = rng.uniform(250, 440) * (1 - .4 * i / 13)
            lift = np.array([0, -70])
        d = np.array([math.sin(a), -math.cos(a)])
        twigs.append(qbez(o, o + d * L * .55, o + d * L + lift, 10))
    for i, t in enumerate(twigs):
        cv.line(t, np.linspace(10 if i == 0 else 5, 2, len(t)), np.array([92, 72, 56]))
    ends = []; mids = []
    for t in twigs:
        e = t[-1] - t[-3]
        ends.append((t[-1], math.atan2(e[0], -e[1])))
        for u in (.4, .62, .82):
            k = int(u * (len(t) - 1)); e = t[k + 1] - t[k]
            a = math.atan2(e[0], -e[1]) + rng.choice([-1, 1]) * rng.uniform(.4, 1.0)
            mids.append((t[k] + np.array([math.sin(a), -math.cos(a)]) * 34, a))
    tufts = spaced(rng, ends + mids, 56, 70)
    for i, (p, a) in enumerate(tufts):
        if side:
            a = a * .6 + .55 * .4      # shoots turn up towards the light
        bundle_tuft(cv, rng, p, a, .68 + .5 * i / len(tufts), 1.3 if not side else 1.0, lengths, 15)
    cv.t = cv.a * .3
    return cv


def save(name, tiles):
    W = 2048
    col = np.zeros((W, W, 3)); al = np.zeros((W, W)); nm = np.zeros((W, W, 3)); tr = np.zeros((W, W)); nm[..., 2] = 1
    meta = {}
    for idx, (key, cv) in enumerate(tiles):
        for arr in (cv.a, cv.t):
            arr[:8] = 0; arr[-4:] = 0; arr[:, :8] = 0; arr[:, -8:] = 0
        cx, cy = idx % 2, idx // 2
        down = lambda x: np.array(Image.fromarray(x.astype(np.float32), 'F').resize((1024, 1024), Image.BOX))
        sl = (slice(cy * 1024, cy * 1024 + 1024), slice(cx * 1024, cx * 1024 + 1024))
        A = down(cv.a); al[sl] = A
        col[sl] = np.dstack([down(cv.col[..., i] * cv.a) for i in range(3)]) / np.maximum(A[..., None], 1e-4)
        n = np.dstack([down(cv.n[..., i]) for i in range(3)])
        nm[sl] = n / np.maximum(np.linalg.norm(n, axis=2)[..., None], 1e-4)
        tr[sl] = down(cv.t)
        ys, xs = np.nonzero(cv.a > .35)
        meta[key] = {'cell': [cx, cy], 'box': [xs.min() / 1024, xs.max() / 1024, 1 - ys.max() / 1024, 1 - ys.min() / 1024],
                     'cover': round(float((cv.a > .35).mean()), 3),
                     'mean_linear': [round(float(x), 4) for x in (((col[sl] / 255) ** 2.2)[A > .5]).mean(0)]}
    solid = al > .5
    _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
    col = np.where(solid[..., None], col, col[iy, ix]); nm = np.where(solid[..., None], nm, nm[iy, ix])
    Image.fromarray(np.dstack([col, al * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/{name}_albedo.png')
    Image.fromarray(((nm * .5 + .5) * 255).clip(0, 255).astype(np.uint8), 'RGB').save(f'{OUT}/{name}_normal.png')
    Image.fromarray((tr * 255).clip(0, 255).astype(np.uint8), 'L').save(f'{OUT}/{name}_translucency.png')
    return meta


rng = np.random.default_rng(12)
tpls = [leaf_template('sugar', rng) for _ in range(6)]
widths = []; needles = []
meta = {'maple': save('maple', [(f'm{i}', maple_tile(rng, tpls, widths)) for i in range(4)]),
        'pine': save('pine', [('top0', pine_tile(rng, needles, False)), ('top1', pine_tile(rng, needles, False)),
                              ('side0', pine_tile(rng, needles, True)), ('side1', pine_tile(rng, needles, True))])}
meta['leaf_width_frac'] = [float(np.percentile(widths, p)) for p in (10, 50, 90)]
meta['needle_len_frac'] = [float(np.percentile(needles, p)) for p in (10, 50, 90)]
json.dump(meta, open(f'{OUT}/atlas.json', 'w'), indent=1)
for k in ('maple', 'pine'):
    print(k, {t: v['cover'] for t, v in meta[k].items()})
print('leaf width / card side p10 p50 p90', [round(x, 3) for x in meta['leaf_width_frac']])
