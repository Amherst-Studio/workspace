"""Round 3 leaf atlases: one for all broadleaf trees, one for all conifers (2048 px, 4 x 4 tiles of 512).
Every leaf is a real leaf outline turned in three dimensions, with soft shade from the leaves above it.
Broadleaf albedo is pale: the autumn colour comes from the vertex colour, the atlas only carries the
difference from leaf to leaf. usage: geo/run.sh py flora/src/leaves3.py OUT3/textures [preview.png]"""
import sys, os, json, math
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = sys.argv[1]
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'leaves.py')).read().replace('\nmain()\n', '\n')
exec(_src)            # leaf outlines, leaf_template, Canvas, qbez (C = 1024 px work tile, S = 200 px leaf)


def R3(ang, pitch, roll):
    """leaf plane (x right, y tip, z to viewer): roll about the midrib, pitch the tip, turn in the image."""
    ca, sa = math.cos(ang), math.sin(ang); cp, sp = math.cos(pitch), math.sin(pitch); cr, sr = math.cos(roll), math.sin(roll)
    Ry = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Rz = np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]])      # positive = clockwise, 0 = up
    return Rz @ Rx @ Ry


class Tile(Canvas):
    def shadow(s, x0, y0, a, strength, drop):
        """darken what is already painted under a new leaf: soft and slightly offset."""
        pad = 14
        b = ndimage.gaussian_filter(np.pad(a, pad), 6.0)
        h, w = b.shape; X, Y = x0 - pad + drop[0], y0 - pad + drop[1]
        xa, ya, xb, yb = max(0, X), max(0, Y), min(C, X + w), min(C, Y + h)
        if xb <= xa or yb <= ya: return
        k = 1 - strength * b[ya - Y:yb - Y, xa - X:xb - X]
        s.col[ya:yb, xa:xb] *= k[..., None]

    def leaf3(s, tpl, at, R, length, shade, tint, strength=.5):
        rgba, H, tr = tpl
        k = length / (S * .80)
        base = np.array([S / 2, S * .97 - .10 * S * .92])
        # template image (x right, y down) -> leaf plane (y up) -> turned -> image (y down)
        M = np.array([[R[0, 0], -R[0, 1]], [-R[1, 0], R[1, 1]]]) * k
        if abs(np.linalg.det(M)) < .02 * k * k: return
        corners = (np.array([[0, 0], [S, 0], [0, S], [S, S]]) - base) @ M.T + np.array(at)
        lo = np.floor(corners.min(0)).astype(int); hi = np.ceil(corners.max(0)).astype(int)
        W, Hh = hi - lo
        Mi = np.linalg.inv(M); off = base + Mi @ (lo - np.array(at))
        data = (Mi[0, 0], Mi[0, 1], off[0], Mi[1, 0], Mi[1, 1], off[1])
        warp = lambda a: np.array(Image.fromarray(a.astype(np.float32), 'F').transform((int(W), int(Hh)), Image.AFFINE, data, resample=Image.BILINEAR))
        A = rgba[..., 3] / 255
        a = np.clip(warp(A), 0, 1)
        col = np.dstack([warp(rgba[..., i] * A) for i in range(3)]) / np.maximum(a[..., None], 1e-3)
        gy, gx = np.gradient(ndimage.gaussian_filter(H, 1.0))
        ln = np.dstack([-gx * 1.3, gy * 1.3, np.ones_like(H)])
        back = R[2, 2] < 0
        n = ln @ R.T
        if back:
            n = -n; col = col * np.array([.80, .82, .90]) + 14
        n = np.dstack([warp(n[..., i]) for i in range(3)])
        n[..., 2] = np.maximum(n[..., 2], .25); n /= np.linalg.norm(n, axis=2)[..., None]
        s.shadow(int(lo[0]), int(lo[1]), a, strength, (3, 7))
        s.over(int(lo[0]), int(lo[1]), np.clip(col * shade * tint, 0, 255), a, n, np.clip(warp(tr), 0, 1))


# difference from leaf to leaf, multiplied with the tree's own colour: (rgb, weight)
VAR = {
    'sugar': [((1, 1, 1), .46), ((1.04, 1.38, 1.1), .22), ((.96, .66, .9), .16), ((.80, 1.30, 1.3), .08), ((.66, .55, .8), .08)],
    'red': [((1, 1, 1), .5), ((.80, .75, 1), .2), ((1.08, 1.6, 1), .16), ((.95, 2.0, 1.2), .06), ((.62, .7, .9), .08)],
    'redoak': [((1, 1, 1), .44), ((1.1, .74, .85), .2), ((.76, .86, 1), .18), ((.86, 1.35, 1.1), .10), ((1.12, 1.14, 1.1), .08)],
    'birch': [((1, 1, 1), .58), ((1.05, .86, .8), .16), ((.78, 1.05, 1.2), .18), ((.72, .58, .7), .08)],
    'elm': [((1, 1, 1), .52), ((1.02, .82, .9), .18), ((.72, 1.0, 1.2), .2), ((.68, .52, .7), .10)],
}
BASE = {'sugar': (244, 210, 200), 'red': (244, 190, 200), 'redoak': (240, 208, 200), 'birch': (246, 222, 200), 'elm': (246, 224, 200)}


def pick_tint(kind, rng):
    v = VAR[kind]; w = np.array([x[1] for x in v])
    t = np.array(v[rng.choice(len(v), p=w / w.sum())][0], float)
    return t ** .5 * np.array(BASE[kind]) / 205 * rng.uniform(.93, 1.07)       # ** .5: sRGB is near a square root


def outline_blob(rng, rx, ry, rough):
    ph = rng.uniform(0, 6.28, 4)
    def inside(p):
        x, y = (p[0] - 512) / rx, (p[1] - 500) / ry
        a = math.atan2(y, x)
        r = 1 + rough * (.5 * math.sin(3 * a + ph[0]) + .4 * math.sin(5 * a + ph[1]) + .4 * math.sin(8 * a + ph[2]) + .3 * math.sin(13 * a + ph[3]))
        return math.hypot(x, y) < r * .93
    return inside


def twig_set(rng, n, reach, droop):
    main = qbez((512, 1012), (512 + rng.uniform(-90, 90), 690), (512 + rng.uniform(-90, 90), 180), 26)
    tw = [main]
    for i in range(n):
        k = int((.12 + .74 * (i + rng.uniform(0, .5)) / n) * 25)
        o = main[k]; a = (1 if i % 2 else -1) * rng.uniform(.6, 1.15); d = np.array([math.sin(a), -math.cos(a)])
        L = reach * rng.uniform(.7, 1.1) * (1 - .35 * i / n)
        tw.append(qbez(o, o + d * L * .55, o + d * L + np.array([0, droop]), 12))
    return tw


def wood_lines(cv, tw, colour, w0=10):
    for i, t in enumerate(tw): cv.line(t, np.linspace(w0 if i == 0 else w0 * .5, 2, len(t)), np.array(colour))


def spray(kind, seed, leaf_px, gap, rx, ry, rough, bough=False, under=.60, droop=-40, twig=(66, 50, 40), hang=.25, tilt=.62):
    """a twig end full of leaves. gap = least distance between leaf middles, in leaf lengths."""
    rng = np.random.default_rng(seed)
    cv = Tile(); tpls = [leaf_template(kind, rng) for _ in range(5)]
    tw = twig_set(rng, 11 if bough else 6, 400 if bough else 330, droop)
    wood_lines(cv, tw, twig, 8 if bough else 10)
    wood = np.concatenate(tw); inside = outline_blob(rng, rx, ry, rough)
    pts = []
    for _ in range(14000):
        p = np.array([rng.uniform(30, 994), rng.uniform(20, 980)])
        if not inside(p) or (pts and np.min(np.linalg.norm(np.array(pts) - p, axis=1)) < leaf_px * gap): continue
        pts.append(p)
    pts = np.array(pts)
    depth = rng.random(len(pts))
    lumps = rng.uniform(150, 870, (7, 2))            # a bough is several twig ends: some stand forward
    if bough: depth = depth * .55 + .45 * np.exp(-(np.linalg.norm(pts[:, None] - lumps, axis=2).min(1) / 120) ** 2)
    order = np.argsort(depth)
    for j, i in enumerate(order):
        f = j / max(len(order) - 1, 1); p = pts[i]
        q = wood[np.argmin(np.linalg.norm(wood - p, axis=1))]; d = p - q
        ang = math.atan2(d[0], -d[1]) + rng.uniform(-.8, .8)
        ang = math.atan2(math.sin(ang), math.cos(ang) - hang)
        R = R3(ang, rng.normal(0, tilt), rng.normal(0, tilt))
        L = leaf_px * rng.uniform(.78, 1.16)
        t = np.array([R[0, 1], -R[1, 1]]) * L; m = L * .42
        p = np.clip(p, 14 + m, 1008 - m); base = p - t * .45
        if f > .25: cv.line([q, base], [2.4, 1.8], np.array(twig) * 1.5)
        shade = under + (1.0 - under) * f ** .7
        cv.leaf3(tpls[rng.integers(5)], base, R, L, shade, pick_tint(kind, rng), .42)
    return cv


def star(kind, seed, leaf_px, nodes, per, twig=(84, 70, 60)):
    """oak: leaves crowd in stars at the shoot ends."""
    rng = np.random.default_rng(seed)
    cv = Tile(); tpls = [leaf_template(kind, rng) for _ in range(5)]
    tw = twig_set(rng, nodes, 360, -30); wood_lines(cv, tw, twig, 12)
    spots = [t[-1] for t in tw] + [t[len(t) // 2] for t in tw[1:]] + [tw[0][12]]
    todo = []
    for c, sp in enumerate(spots):
        n = per if c < len(tw) else per - 2
        a0 = rng.uniform(0, 6.28)
        for k in range(n): todo.append((rng.random() + .25 * (c < len(tw)), sp, a0 + k * 6.283 / n + rng.normal(0, .25)))
    todo.sort(key=lambda t: t[0])
    for j, (_, sp, ang) in enumerate(todo):
        f = j / (len(todo) - 1)
        ang = math.atan2(math.sin(ang), math.cos(ang) - .15)
        R = R3(ang, rng.normal(.25, .5), rng.normal(0, .55)); L = leaf_px * rng.uniform(.8, 1.15)
        tip = sp + np.array([R[0, 1], -R[1, 1]]) * L
        lim = np.clip(tip, 24, 1000); at = sp + (lim - tip)
        cv.line([sp, at], [3, 3], np.array(twig) * 1.2)
        cv.leaf3(tpls[rng.integers(5)], at, R, L, .58 + .42 * f ** .7, pick_tint(kind, rng), .42)
    return cv


def ranks(kind, seed, leaf_px, n, step, bough=False, twig=(70, 56, 46)):
    """elm: leaves in two rows along arching twigs."""
    rng = np.random.default_rng(seed)
    cv = Tile(); tpls = [leaf_template(kind, rng) for _ in range(5)]
    tw = twig_set(rng, n, 440, 60); wood_lines(cv, tw, twig, 9)
    todo = []
    for t in tw:
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t, axis=0), axis=1))]
        lift = rng.random() * .5
        for j, s in enumerate(np.arange(leaf_px * .5, L[-1] + 1, leaf_px * step)):
            p = np.array([np.interp(s, L, t[:, i]) for i in (0, 1)]); q = np.array([np.interp(min(s + 5, L[-1]), L, t[:, i]) for i in (0, 1)]) - np.array([np.interp(s - 5, L, t[:, i]) for i in (0, 1)])
            for side in ((-1, 1) if bough else ((1 if j % 2 else -1),) * 1 + ((rng.choice([-1, 1]),) if rng.random() < .75 else ())):
                todo.append((rng.random() * .5 + lift, p + rng.normal(0, 6, 2), math.atan2(q[0], -q[1]) + side * rng.uniform(.5, 1.15)))
        todo.append((1, t[-1], math.atan2(t[-1][0] - t[-3][0], -(t[-1][1] - t[-3][1]))))
    todo.sort(key=lambda t: t[0])
    for j, (_, p, ang) in enumerate(todo):
        f = j / (len(todo) - 1)
        R = R3(ang, rng.normal(0, .5), rng.normal(0, .6)); L = leaf_px * rng.uniform(.75, 1.15)
        tip = p + np.array([R[0, 1], -R[1, 1]]) * L; p = p + (np.clip(tip, 20, 1004) - tip)
        cv.leaf3(tpls[rng.integers(5)], p, R, L, .60 + .40 * f ** .7, pick_tint(kind, rng), .42)
    return cv


# ---------------------------------------------------------------- the two sheets
# name -> (function, arguments, leaf length as a share of the tile)
BROAD = {
    'sugar_a': (spray, dict(kind='sugar', seed=1, leaf_px=205, gap=.40, rx=440, ry=460, rough=.22)),
    'sugar_b': (spray, dict(kind='sugar', seed=2, leaf_px=190, gap=.41, rx=470, ry=430, rough=.30)),
    'sugar_far': (spray, dict(kind='sugar', seed=3, leaf_px=118, gap=.42, rx=465, ry=465, rough=.24, bough=True)),
    'red_a': (spray, dict(kind='red', seed=4, leaf_px=185, gap=.42, rx=440, ry=460, rough=.28)),
    'red_b': (spray, dict(kind='red', seed=5, leaf_px=170, gap=.43, rx=470, ry=430, rough=.32)),
    'red_far': (spray, dict(kind='red', seed=6, leaf_px=112, gap=.43, rx=465, ry=465, rough=.26, bough=True)),
    'oak_a': (star, dict(kind='redoak', seed=7, leaf_px=250, nodes=4, per=5)),
    'oak_b': (star, dict(kind='redoak', seed=8, leaf_px=235, nodes=5, per=5)),
    'oak_far': (spray, dict(kind='redoak', seed=9, leaf_px=150, gap=.42, rx=465, ry=465, rough=.26, bough=True)),
    'birch_a': (spray, dict(kind='birch', seed=10, leaf_px=122, gap=.47, rx=430, ry=465, rough=.34, droop=60, hang=.6)),
    'birch_b': (spray, dict(kind='birch', seed=11, leaf_px=116, gap=.48, rx=465, ry=430, rough=.38, droop=60, hang=.6)),
    'birch_far': (spray, dict(kind='birch', seed=12, leaf_px=86, gap=.46, rx=465, ry=465, rough=.28, bough=True, hang=.6)),
    'elm_a': (ranks, dict(kind='elm', seed=13, leaf_px=165, n=8, step=.36)),
    'elm_b': (ranks, dict(kind='elm', seed=14, leaf_px=150, n=9, step=.38)),
    'elm_far': (ranks, dict(kind='elm', seed=15, leaf_px=105, n=14, step=.40, bough=True)),
}
SHEETS = {'broadleaf3': BROAD}


def make(job):
    key, fn, kw = job
    cv = fn(**kw)
    for arr in (cv.a, cv.t):
        arr[:10] = 0; arr[-4:] = 0; arr[:, :10] = 0; arr[:, -10:] = 0
    return key, cv.col.astype(np.float32), cv.a.astype(np.float32), cv.n.astype(np.float32), cv.t.astype(np.float32)


def save(name, spec, pool):
    W = 2048; T = 512
    col = np.zeros((W, W, 3)); al = np.zeros((W, W)); nm = np.zeros((W, W, 3)); tr = np.zeros((W, W)); nm[..., 2] = 1
    down = lambda x: np.array(Image.fromarray(x, 'F').resize((T, T), Image.BOX))
    meta = {}
    for i, (key, c, a, n, t) in enumerate(pool.map(make, [(k, f, kw) for k, (f, kw) in spec.items()])):
        cx, cy = i % 4, i // 4; sl = (slice(cy * T, cy * T + T), slice(cx * T, cx * T + T))
        A = down(a); al[sl] = A
        col[sl] = np.dstack([down(c[..., j] * a) for j in range(3)]) / np.maximum(A[..., None], 1e-4)
        m = np.dstack([down(n[..., j].copy()) for j in range(3)]); nm[sl] = m / np.maximum(np.linalg.norm(m, axis=2)[..., None], 1e-4)
        tr[sl] = down(t)
        ys, xs = np.nonzero(A > .4)
        # leave the ragged last 1% outside the card
        x0, x1 = np.percentile(xs, (.25, 99.75)) / T; y0, y1 = np.percentile(ys, (.25, 99.9)) / T
        box = [float(x0), float(x1), float(1 - y1), float(1 - y0)]
        meta[key] = {'cell': [cx, cy], 'box': box, 'fill': round(float((A > .5).sum() / T ** 2 / ((x1 - x0) * (y1 - y0))), 3),
                     'leaf': spec[key][1].get('leaf_px', 0) / 1024,
                     'mean_linear': [round(float(x), 4) for x in (((col[sl] / 255) ** 2.2)[A > .5]).mean(0)]}
    solid = al > .5
    # carry leaf colour into the clear texels so that mips do not darken the edge
    _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
    col = np.where(solid[..., None], col, col[iy, ix]); nm = np.where(solid[..., None], nm, nm[iy, ix])
    Image.fromarray(np.dstack([col, al * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/{name}_albedo.png')
    Image.fromarray(((nm * .5 + .5) * 255).clip(0, 255).astype(np.uint8), 'RGB').save(f'{OUT}/{name}_normal.png')
    Image.fromarray((tr * 255).clip(0, 255).astype(np.uint8), 'L').save(f'{OUT}/{name}_translucency.png')
    return meta


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        meta = {name: save(name, spec, pool) for name, spec in SHEETS.items()}
    json.dump(meta, open(f'{OUT}/atlas3.json', 'w'), indent=1)
    for n, m in meta.items(): print(n, {k: v['fill'] for k, v in m.items()})
