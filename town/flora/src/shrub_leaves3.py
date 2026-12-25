"""One small sheet for the shrubs (1024 x 1024): clipped boxwood, rhododendron rosettes, dried hydrangea heads and leaves,
bare twigs. Burning bush and the loose evergreen use the tree sheets. Draws with leaves3.py.
usage: geo/run.sh py flora/src/shrub_leaves3.py OUT3/textures"""
import sys, os, json, math
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import leaves3 as L
from leaves3 import Tile, R3, qbez, pick_tint, C

OUT = sys.argv[1]
_shapes = L.shapes


def shapes(kind, rng):
    if kind == 'box': return L.ovate(.27 * rng.uniform(.9, 1.1), peak=.5), [(0, 1)], 'pin'
    if kind == 'rhodo': return L.ovate(.155 * rng.uniform(.9, 1.1), peak=.55), [(0, 1)] + [(s * .13, y) for y in (.3, .42, .54, .66, .78) for s in (1, -1)], 'pin'
    if kind == 'hydra': return L.serrate(L.ovate(.33 * rng.uniform(.9, 1.1), peak=.42), rng, .018), [(0, 1)] + [(s * .28, y) for y in (.36, .5, .64, .78) for s in (1, -1)], 'pin'
    if kind == 'floret':     # four round petals about the middle of the template
        return [(.45 * (.50 + .50 * abs(math.cos(2 * t)) ** .7) * math.cos(t), .55 + .45 * (.50 + .50 * abs(math.cos(2 * t)) ** .7) * math.sin(t)) for t in np.linspace(0, 6.283, 49)[:-1]], [(0, 1)], 'pin'
    return _shapes(kind, rng)


L.shapes = shapes
L.VAR.update(box=[((1, 1, 1), .6), ((.75, .82, .8), .2), ((1.25, 1.2, .8), .2)], rhodo=[((1, 1, 1), .6), ((.72, .84, .9), .25), ((1.3, 1.25, .7), .15)],
             hydra=[((1, 1, 1), .45), ((1.15, .8, .7), .25), ((.7, .95, .8), .2), ((.6, .45, .5), .1)], floret=[((1, 1, 1), .5), ((1.0, .82, .78), .25), ((.78, .72, .66), .15), ((.95, 1.08, .85), .1)])
L.BASE.update(box=(196, 214, 186), rhodo=(190, 210, 184), hydra=(236, 220, 190), floret=(232, 214, 196))


def boxwood(seed):
    """a clipped surface: hundreds of small shiny leaves in little upright shoots, ragged edge."""
    rng = np.random.default_rng(seed); cv = Tile(); tp = [L.leaf_template('box', rng) for _ in range(5)]; todo = []
    free, lit = L.lumps_and_gaps(np.random.default_rng(seed + 9), 8, 46, .74, .5)
    for _ in range(150):
        a = rng.uniform(0, 6.283); r = 400 * math.sqrt(rng.random()) * (1 + .10 * math.sin(5 * a) + .07 * math.sin(8 * a + 1)); p = np.array([512 + math.cos(a) * r, 512 + math.sin(a) * r])
        if not free(p): continue
        out = math.atan2(p[0] - 512, 620 - p[1]) * .6 + rng.normal(0, .5); d = rng.random()
        for k in range(9): todo.append((d + k * .03, p + np.array([math.sin(out), -math.cos(out)]) * (k * 9 - 30), out + (1 if k % 2 else -1) * rng.uniform(.5, 1.2) * (k < 8), k, lit(p)))
    todo.sort(key=lambda t: t[0])
    for j, (_, p, a, k, b) in enumerate(todo):
        f = j / len(todo); cv.leaf3(tp[rng.integers(5)], p, R3(a, rng.normal(.2, .45), rng.normal(0, .5)), rng.uniform(52, 74), (.45 + .55 * f ** .8) * (.80 + .035 * k) * b, pick_tint('box', rng), .40)
    return cv


def rhododendron(seed):
    """whorls of long leathery leaves around fat buds, seen from outside the bush."""
    rng = np.random.default_rng(seed); cv = Tile(); tp = [L.leaf_template('rhodo', rng) for _ in range(5)]
    spots = [(300, 330), (700, 280), (520, 560), (250, 720), (770, 690)]; order = rng.permutation(5)
    for i, s in enumerate(spots): cv.line([(512, 1010), (np.array(s) + 512) / 2 + rng.normal(0, 30, 2), s], [12, 9, 7], np.array((92, 78, 60)))
    for j, i in enumerate(order):
        c = np.array(spots[i]) + rng.normal(0, 18, 2); a0 = rng.uniform(0, 6.28); n = 9
        for ring, (m, ln, sh) in enumerate(((n, 285, .66), (6, 215, 1.0))):
            for k in range(m):
                a = a0 + ring * .4 + k * 6.283 / m + rng.normal(0, .12); down = math.cos(a) < -.2; R = R3(a, rng.uniform(.35, .85), rng.normal(0, .35)); ln_ = ln * rng.uniform(.85, 1.12)
                t = np.array([R[0, 1], -R[1, 1]]) * ln_; at = c + (np.clip(c + t, 20, 1000) - c - t); cv.leaf3(tp[rng.integers(5)], at, R, ln_, sh * (.74 + .07 * j) * (.82 if down else 1), pick_tint('rhodo', rng), .5)
        cv.leaf3(tp[0], c + np.array([0, 22]), R3(.1, .3, 0), 62, 1.1, np.array((1.15, 1.2, .75)), .4)
    return cv


def head(seed, flat):
    """a dried mophead: a dome of papery four-petalled florets, darker below and between."""
    rng = np.random.default_rng(seed); cv = Tile(); tp = [L.leaf_template('floret', rng) for _ in range(5)]; pts = []
    cv.line([(512, 1010), (512, 640)], [26, 22], np.array((120, 100, 72)))
    for _ in range(6000):
        a = rng.uniform(0, 6.283); r = math.sqrt(rng.random()); p = np.array([math.cos(a) * r, math.sin(a) * r])
        if len(pts) < 135 and (not pts or np.min(np.linalg.norm(np.array(pts) - p, axis=1)) > .118): pts.append(p)
    pts = sorted(pts, key=lambda p: -np.linalg.norm(p) + rng.normal(0, .12))
    for p in pts:
        r = min(np.linalg.norm(p), .98); z = math.sqrt(1 - r * r); a = math.atan2(p[0], -p[1]); q = np.array([512 + p[0] * 410, 430 + p[1] * 410 * flat]); q = q + rng.normal(0, 8, 2)
        R = R3(a, -r * 1.05 + rng.normal(0, .25), rng.normal(0, .25)); l = rng.uniform(118, 150); mid = np.array([R[0, 1], -R[1, 1]]) * l * .5
        cv.leaf3(tp[rng.integers(5)], np.clip(q - mid, 70, 950), R, l, np.clip((.55 + .45 * z) * (1.0 - .32 * p[1]), .3, 1.15), pick_tint('floret', rng), .42)
    return cv


def big_leaves(seed, n):
    """hydrangea: opposite pairs of broad toothed leaves, going yellow and brown."""
    rng = np.random.default_rng(seed); cv = Tile(); tp = [L.leaf_template('hydra', rng) for _ in range(5)]; main = qbez((512, 1010), (520, 700), (500 + rng.uniform(-60, 60), 330), 20); cv.line(main, np.linspace(16, 8, 20), np.array((128, 104, 74))); todo = []
    for i in range(n):
        p = main[4 + int(15 * i / max(1, n - 1))]
        for s in (-1, 1): todo.append((rng.random() * .4 + i * .3, p, s * rng.uniform(.7, 1.45) * (1 - .35 * i / n)))
    todo.append((n, main[-1], rng.normal(0, .3)))
    for j, (_, p, a) in enumerate(sorted(todo, key=lambda t: t[0])):
        R = R3(a, rng.uniform(.1, .7), rng.normal(0, .45)); l = rng.uniform(350, 440); t = np.array([R[0, 1], -R[1, 1]]) * l; p = p + (np.clip(p + t, 40, 984) - p - t); cv.leaf3(tp[rng.integers(5)], p, R, l, .66 + .34 * j / len(todo), pick_tint('hydra', rng), .45)
    return cv


def twigs(seed, n, w, far):
    """a fan of bare twigs with buds, drawn 2 to 1 upright: x is squeezed to half when saved."""
    rng = np.random.default_rng(seed); cv = Tile(); col = np.array((176, 150, 128))
    def shoot(p, a, l, w, depth):
        pts = [np.array(p, float)]
        for _ in range(9): a += rng.normal(0, .07) - a * .035; pts.append(pts[-1] + np.array([math.sin(a) * 1.9, -math.cos(a)]) * l / 9)
        pts = np.array(pts); keep = (pts[:, 0] > 30) & (pts[:, 0] < 994) & (pts[:, 1] > 16); pts = pts[:max(2, int(np.argmin(keep)) if not keep.all() else len(pts))]
        cv.line(pts, np.linspace(w, max(w * .5, 13 if not far else 26), len(pts)), col * rng.uniform(.72, 1.15))
        for k, q in enumerate(pts[1:]):
            if not far and k % 3 == 1: cv.line([q, q + np.array([rng.choice([-1, 1]) * 10, -7])], [7, 5], np.array((128, 96, 78)))
            if depth and rng.random() < (.62 if depth == 2 else .34) * (.8 if far else 1): shoot(q, a + rng.choice([-1, 1]) * rng.uniform(.35, .75), l * rng.uniform(.35, .62) * (1.1 - k / 12), w * .62, depth - 1)
    for i in range(n): shoot((512 + rng.normal(0, 12), 1006), (i - (n - 1) / 2) * .62 / max(1, n - 1) + rng.normal(0, .05), rng.uniform(760, 980), w, 2)
    return cv


# name -> (function, arguments, place on the sheet x, y, w, h in pixels, turn upside down?)
TILES = {'box': (boxwood, (1,), (0, 0, 512, 512)), 'rhodo': (rhododendron, (2,), (512, 0, 512, 512)),
         'head_a': (head, (3, .86), (0, 512, 256, 256)), 'head_b': (head, (4, .74), (256, 512, 256, 256)), 'hydra_a': (big_leaves, (5, 3), (0, 768, 256, 256)), 'hydra_b': (big_leaves, (6, 2), (256, 768, 256, 256)),
         'twig': (twigs, (7, 4, 24, False), (512, 512, 256, 512)), 'twig_far': (twigs, (8, 5, 42, True), (768, 512, 256, 512))}


def make(key):
    fn, a, _ = TILES[key]; cv = fn(*a)
    for m in (cv.a, cv.t): m[:10] = 0; m[-4:] = 0; m[:, :10] = 0; m[:, -10:] = 0
    return key, cv.col.astype(np.float32), cv.a.astype(np.float32), cv.n.astype(np.float32), cv.t.astype(np.float32)


if __name__ == '__main__':
    W = 1024; col = np.zeros((W, W, 3)); al = np.zeros((W, W)); nm = np.zeros((W, W, 3)); tr = np.zeros((W, W)); nm[..., 2] = 1; meta = {}
    with ProcessPoolExecutor(4) as pool:
        for key, c, a, n, t in pool.map(make, TILES):
            x, y, w, h = TILES[key][2]; sl = (slice(y, y + h), slice(x, x + w)); down = lambda q: np.array(Image.fromarray(q, 'F').resize((w, h), Image.BOX))
            A = down(a); al[sl] = A; col[sl] = np.dstack([down(c[..., j] * a) for j in range(3)]) / np.maximum(A[..., None], 1e-4)
            m = np.dstack([down(n[..., j].copy()) for j in range(3)]); nm[sl] = m / np.maximum(np.linalg.norm(m, axis=2)[..., None], 1e-4); tr[sl] = down(t)
            ys, xs = np.nonzero(A > .4); x0, x1, y0, y1 = xs.min() - 1, xs.max() + 2, ys.min() - 1, ys.max() + 2
            meta[key] = {'uv': [(x + x0) / W, (x + x1) / W, (y + y0) / W, (y + y1) / W], 'aspect': float((x1 - x0) / (y1 - y0)), 'fill': round(float((A > .5).sum() / (x1 - x0) / (y1 - y0)), 3),
                         'mean_linear': [round(float(q), 4) for q in (((col[sl] / 255) ** 2.2)[A > .5]).mean(0)]}
    solid = al > .5; _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
    col = np.where(solid[..., None], col, col[iy, ix]); nm = np.where(solid[..., None], nm, nm[iy, ix])
    Image.fromarray(np.dstack([col, al * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/shrub3_albedo.png')
    Image.fromarray(((nm * .5 + .5) * 255).clip(0, 255).astype(np.uint8), 'RGB').save(f'{OUT}/shrub3_normal.png')
    Image.fromarray((tr * 255).clip(0, 255).astype(np.uint8), 'L').save(f'{OUT}/shrub3_translucency.png')
    json.dump(meta, open(f'{OUT}/shrub3.json', 'w'), indent=1); print({k: (v['fill'], round(v['aspect'], 2)) for k, v in meta.items()})
