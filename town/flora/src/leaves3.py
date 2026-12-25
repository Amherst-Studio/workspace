"""Round 3 leaf atlases: one for all broadleaf trees, one for all conifers (2048 px, 4 tiles of 512 across).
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
        s.over(int(lo[0]), int(lo[1]), np.clip(col * shade * tint, 0, 255), a, n, np.clip(warp(tr) * 1.2, 0, 1))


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


def lumps_and_gaps(rng, n, size, low=.80, span=.42):
    """seen from 15 m a tile is some 30 px wide: single leaves blur, and only gaps and light or dark lumps this large are left.
    returns open(p): p is not in a gap, and lit(p): brightness of the lump p belongs to."""
    a = rng.uniform(0, 6.28) + np.arange(n) * 2.4; d = 470 * np.sqrt((np.arange(n) + .8) / n)
    hole = np.c_[512 + np.cos(a) * d, 490 + np.sin(a) * d] + rng.normal(0, 25, (n, 2)); rad = size * rng.uniform(.75, 1.25, n)
    f = ndimage.gaussian_filter(rng.normal(0, 1, (64, 64)), 5.5); f = np.argsort(np.argsort(f.ravel())).reshape(64, 64) / 4095
    return lambda p: bool((np.linalg.norm(hole - p, axis=1) > rad).all()), lambda p: low + span * f[int(np.clip(p[1], 0, 1023)) // 16, int(np.clip(p[0], 0, 1023)) // 16]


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


def spray(kind, seed, leaf_px, gap, rx, ry, rough, bough=False, under=.68, droop=-40, twig=(66, 50, 40), hang=.25, tilt=.62, gaps=9, size=74):
    """a twig end full of leaves. gap = least distance between leaf middles, in leaf lengths."""
    rng = np.random.default_rng(seed)
    cv = Tile(); tpls = [leaf_template(kind, rng) for _ in range(5)]
    tw = twig_set(rng, 11 if bough else 6, 400 if bough else 330, droop)
    wood_lines(cv, tw, twig, 8 if bough else 10)
    wood = np.concatenate(tw); inside = outline_blob(rng, rx, ry, rough); free, lit = lumps_and_gaps(np.random.default_rng(seed + 100), gaps, size, *((.66, .62) if bough else ()))
    pts = []
    for _ in range(14000):
        p = np.array([rng.uniform(30, 994), rng.uniform(20, 980)])
        if not inside(p) or not free(p) or (pts and np.min(np.linalg.norm(np.array(pts) - p, axis=1)) < leaf_px * gap): continue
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
        cv.leaf3(tpls[rng.integers(5)], base, R, L, shade * lit(pts[i]), pick_tint(kind, rng), .42)
    return cv


def star(kind, seed, leaf_px, nodes, per, twig=(84, 70, 60)):
    """oak: leaves crowd in stars at the shoot ends."""
    rng = np.random.default_rng(seed)
    cv = Tile(); tpls = [leaf_template(kind, rng) for _ in range(5)]
    tw = twig_set(rng, nodes, 360, -30); wood_lines(cv, tw, twig, 12)
    lit = lumps_and_gaps(np.random.default_rng(seed + 100), 6, 70)[1]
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
        cv.leaf3(tpls[rng.integers(5)], at, R, L, (.58 + .42 * f ** .7) * lit(sp), pick_tint(kind, rng), .42)
    return cv


def ranks(kind, seed, leaf_px, n, step, bough=False, twig=(70, 56, 46)):
    """elm: leaves in two rows along arching twigs."""
    rng = np.random.default_rng(seed)
    cv = Tile(); tpls = [leaf_template(kind, rng) for _ in range(5)]
    tw = twig_set(rng, n, 440, 60); wood_lines(cv, tw, twig, 9)
    todo = []; free, lit = lumps_and_gaps(np.random.default_rng(seed + 100), *((13, 84, .66, .62) if bough else (6, 60)))
    for t in tw:
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t, axis=0), axis=1))]
        lift = rng.random() * .5
        for j, s in enumerate(np.arange(leaf_px * .5, L[-1] + 1, leaf_px * step)):
            p = np.array([np.interp(s, L, t[:, i]) for i in (0, 1)]); q = np.array([np.interp(min(s + 5, L[-1]), L, t[:, i]) for i in (0, 1)]) - np.array([np.interp(s - 5, L, t[:, i]) for i in (0, 1)])
            for side in ((-1, 1) if bough else ((1 if j % 2 else -1),) * 1 + ((rng.choice([-1, 1]),) if rng.random() < .75 else ())):
                todo.append((rng.random() * .5 + lift, p + rng.normal(0, 6, 2), math.atan2(q[0], -q[1]) + side * rng.uniform(.5, 1.15)))
        todo.append((1, t[-1], math.atan2(t[-1][0] - t[-3][0], -(t[-1][1] - t[-3][1]))))
    todo = sorted((t for t in todo if free(t[1])), key=lambda t: t[0])
    for j, (_, p, ang) in enumerate(todo):
        f = j / (len(todo) - 1)
        R = R3(ang, rng.normal(0, .5), rng.normal(0, .6)); L = leaf_px * rng.uniform(.75, 1.15)
        tip = p + np.array([R[0, 1], -R[1, 1]]) * L; p = p + (np.clip(tip, 20, 1004) - tip)
        cv.leaf3(tpls[rng.integers(5)], p, R, L, (.60 + .40 * f ** .7) * lit(p), pick_tint(kind, rng), .42)
    return cv


# ---------------------------------------------------------------- needles
class Needles:
    """conifer tiles: thousands of thin strokes, drawn back to front at twice the work size."""
    K = 2

    def __init__(s, rng):
        W = C * s.K; s.rng = rng
        s.im = [Image.new('RGB', (W, W)), Image.new('L', (W, W), 0), Image.new('RGB', (W, W), (128, 128, 255)), Image.new('L', (W, W), 0)]
        s.d = [ImageDraw.Draw(i) for i in s.im]

    def stroke(s, a, b, w, col, tilt=(0, 0), tr=130):
        q = [tuple(np.array(a) * s.K), tuple(np.array(b) * s.K)]; w = max(1, int(round(w * s.K)))
        n = np.array([tilt[0], tilt[1], 1.0]); n = n / np.linalg.norm(n) * 127 + 128
        for d, f in zip(s.d, (tuple(int(np.clip(c, 0, 255)) for c in col), 255, tuple(int(c) for c in n), tr)): d.line(q, fill=f, width=w)

    def twig(s, pts, w0, w1, col=(92, 74, 58)):
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])): s.stroke(a, b, w0 + (w1 - w0) * i / len(pts), col, tr=0)

    def shade(s, p, r, k):
        """soft shadow of the next tuft on everything behind it."""
        x, y = np.array(p) * s.K; r = r * s.K; box = [int(max(0, x - r)), int(max(0, y - r)), int(min(C * s.K, x + r)), int(min(C * s.K, y + r))]
        if box[2] <= box[0] or box[3] <= box[1]: return
        a = np.array(s.im[0].crop(box), float); yy, xx = np.mgrid[box[1]:box[3], box[0]:box[2]]
        m = np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1); a *= 1 - k * (m * m * (3 - 2 * m))[..., None]
        s.im[0].paste(Image.fromarray(a.astype(np.uint8)), box[:2])

    def done(s):
        a = np.array(s.im[1], float) / 255; f = lambda x: np.array(Image.fromarray(x.astype(np.float32), 'F').resize((C, C), Image.BOX))
        s.a = f(a); k = np.maximum(s.a[..., None], 1e-4)
        s.col = np.dstack([f(np.array(s.im[0], float)[..., i] * a) for i in range(3)]) / k
        s.n = np.dstack([f((np.array(s.im[2], float)[..., i] - 128) / 127) for i in range(3)]); s.t = f(np.array(s.im[3], float) / 255 * a)
        return s


GREENS = [((1, 1, 1), .62), ((1.12, 1.06, .8), .2), ((.82, .9, .95), .13), ((1.45, 1.0, .5), .05)]


def green(rng, base, far=False):
    w = np.array([g[1] for g in GREENS]) * [1, 1, 1, not far]      # no browned tufts on the far tile: they would grow to a metre
    return np.array(base) * np.array(GREENS[rng.choice(4, p=w / w.sum())][0])


def pine(seed, needle, n, gap, per=70, far=False):
    """white pine: soft brushes of long needles at the end of every shoot, all sweeping outwards and up."""
    rng = np.random.default_rng(seed); cv = Needles(rng); tw = twig_set(rng, n, 330, -120)
    for i, t in enumerate(tw): cv.twig(t, 9 if i == 0 else 5, 3)
    spots = []
    for t in tw:
        for k in range(len(t) - 1, 1, -1):
            v = t[k] - t[k - 2]; a = math.atan2(v[0], -v[1]); end = k == len(t) - 1
            for side in ((0,) if end else (-1, 1)):
                b = a + side * rng.uniform(.4, .9); p = t[k] + np.array([math.sin(b), -math.cos(b)]) * (0 if end else needle * .45)
                if all(np.linalg.norm(p - q[0]) > gap for q in spots) and p[1] > needle * .7 and needle * .75 < p[0] < 1024 - needle * .75: spots.append((p, b, end))
    order = sorted(range(len(spots)), key=lambda i: rng.random() + .3 * spots[i][2])
    for j, i in enumerate(order):
        p, a, _ = spots[i]; f = j / max(1, len(order) - 1); base = green(rng, (188, 205, 168), far); cv.shade(p - np.array([0, needle * .3]), needle * 1.1, .42)
        cv.stroke(p - np.array([math.sin(a), -math.cos(a)]) * needle * .5, p, 4, (110, 88, 66), tr=0)
        for q in range(per):
            u = q / per; b = a + rng.normal(0, .62) * (1.15 - .5 * u); o = p - np.array([math.sin(a), -math.cos(a)]) * needle * .55 * (1 - u) * rng.random()
            L = needle * rng.uniform(.75, 1.1); d = np.array([math.sin(b), -math.cos(b)]); m = o + d * L * .55; e = o + d * L + np.array([0, rng.uniform(0, 7)])
            c = base * (.52 + .30 * f + .24 * u) * rng.uniform(.86, 1.1); tl = (d[1] * .5 * rng.uniform(-1, 1) + d[0] * .3, d[0] * .5 * rng.uniform(-1, 1) - d[1] * .3)
            cv.stroke(o, m, 3.4, c, tl); cv.stroke(m, e, 2.5, c * 1.06, tl)
    return cv.done()


def hemlock(seed, needle, n, reach, sub, far=False):
    """hemlock: flat ferny sprays of short needles, tips nodding."""
    rng = np.random.default_rng(seed); cv = Needles(rng)
    main = qbez((512, 1012), (512 + rng.uniform(-60, 60), 600), (512 + rng.uniform(-150, 150), 60), 40); sh = [(main, 0)]
    for i in range(n):
        t = .06 + .88 * i / n; k = int(t * 39); v = main[min(k + 1, 39)] - main[max(k - 1, 0)]; a0 = math.atan2(v[0], -v[1]); s = 1 if i % 2 else -1
        a = a0 + s * rng.uniform(.75, 1.1); d = np.array([math.sin(a), -math.cos(a)]); L = reach * (1.05 - .8 * t) * rng.uniform(.75, 1.1)
        side = qbez(main[k], main[k] + d * L * .6, main[k] + d * L + np.array([s * 6, L * .10]), 16); sh.append((side, .3))
        for j in range(sub):
            u = .15 + .75 * j / sub; q = int(u * 15); b = a + (1 if j % 2 else -1) * rng.uniform(.6, .95); e = np.array([math.sin(b), -math.cos(b)]); l = L * .42 * (1.15 - u) * rng.uniform(.7, 1.1)
            sh.append((qbez(side[q], side[q] + e * l * .6, side[q] + e * l + np.array([0, l * .12]), 8), .5))
    sh.sort(key=lambda x: x[1] + rng.random() * .8)
    for i, (t, _) in enumerate(sh):
        f = i / len(sh); base = green(rng, (176, 200, 160), far); cv.shade(t[len(t) // 2], max(40, np.linalg.norm(t[-1] - t[0]) * .5), .34)
        cv.twig(t, 6 if len(t) > 20 else 3, 2)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t, axis=0), axis=1))]
        for s in np.arange(4, L[-1], 4.2):
            p = np.array([np.interp(s, L, t[:, 0]), np.interp(s, L, t[:, 1])]); v = np.array([np.interp(min(s + 4, L[-1]), L, t[:, k]) - np.interp(s - 4, L, t[:, k]) for k in (0, 1)]); a = math.atan2(v[0], -v[1])
            for side in (-1, 1):
                b = a + side * rng.uniform(.8, 1.25); e = np.array([math.sin(b), -math.cos(b)]); tip = s / L[-1]
                cv.stroke(p, p + e * needle * rng.uniform(.75, 1.1) * (1 - .35 * tip), 3.6, base * (.56 + .28 * f + .26 * tip) * rng.uniform(.88, 1.1), (side * .25 + rng.normal(0, .15), rng.normal(0, .2)))
    return cv.done()


def strips(seed, kind):
    """far level: two whole boughs seen from the side, 2 to 1. Upper half: one bough, foot at the left, tip at the right.
    Lower half: a tier seen end on, both ends free. Light tufts on top, dark ones below, so that a tier still reads at 60 m."""
    rng = np.random.default_rng(seed); cv = Needles(rng); pine_ = kind == 'pine'
    for half in (0, 1):
        y0 = half * 512; mid = y0 + (330 if pine_ else 215); xs = np.linspace(8 if half == 0 else 76, 944 if half == 0 else 948, 40); u = (xs - xs[0]) / (xs[-1] - xs[0])
        rise = (-70 * u ** 2 if half == 0 else -50 * (2 * u - 1) ** 2) if pine_ else (95 * u ** 2 if half == 0 else 120 * (2 * u - 1) ** 2)
        limb = np.c_[xs, mid + rise + 8 * np.sin(u * 9 + seed)]; cv.twig(limb, 15 if half == 0 else 9, 4)
        full = np.clip(np.minimum(u * 3.2 - .35, (1 - u) * 3.4 + .10), 0, 1) if half == 0 else np.clip(np.minimum(u, 1 - u) * 3.6 + .12, 0, 1)      # bare wood at the foot
        tufts = []; up = 235 if pine_ else 85; down = 60 if pine_ else 170; m = 7 if pine_ else 9
        for c in range(m):                # a bough is a string of clumps of uneven size and height, with notches of sky between
            k0 = np.clip((c + rng.uniform(.25, .75)) / m * (.80 if half == 0 else .92) + (.16 if half == 0 else .04), .05, .97); f = np.interp(k0, u, full); big = (rng.uniform(.38, .62) if c % 2 else rng.uniform(.85, 1.15)) if pine_ else rng.uniform(.55, 1.0) if c % 2 else rng.uniform(.8, 1.15)
            cx = np.interp(k0, u, limb[:, 0]); cy = np.interp(k0, u, limb[:, 1]) + rng.normal(0, 16); rx = (62 if pine_ else 74) * big * (1 if pine_ else .95); depth = rng.random() * .35
            for _ in range(int((24 if pine_ else 46) * big)):
                a = rng.uniform(0, 6.283); q = rng.random() ** .6; h = .5 - .5 * math.sin(a) * q; e = (up if math.sin(a) < 0 else down) * max(f, .25) * big * .92
                tufts.append((h * .5 + rng.random() * .4 + depth, cx + math.cos(a) * q * rx, cy + math.sin(a) * q * e, h, k0))
        for _, x, y, h, k in sorted(tufts):
            side = (k * 2 - 1) if half else .75; base = green(rng, (188, 205, 168) if pine_ else (176, 200, 160), True) * (.60 + .46 * h) * rng.uniform(.88, 1.12)
            a = side * (.9 if pine_ else 1.5) + rng.normal(0, .5); L = rng.uniform(44, 62) if pine_ else 40; p = np.array([x, y]); cv.shade(p + np.array([0, 18]), 40, .20)
            for q in range(34 if pine_ else 30):
                if pine_: b = a + rng.normal(0, .75); o = p
                else: t = q / 30; o = p + np.array([math.sin(a), -math.cos(a) + .4]) * 58 * (t - .5); b = a + rng.choice([-1, 1]) * rng.uniform(.7, 1.2)
                l = L * rng.uniform(.7, 1.1) * (1 if pine_ else .55); e = o + np.array([math.sin(b), -math.cos(b)]) * l
                if y0 + 14 < e[1] < y0 + 498 and y0 + 14 < o[1] < y0 + 498: cv.stroke(o, e, 5.2 if pine_ else 5.8, base * rng.uniform(.86, 1.12), (math.sin(b) * .4, (h - .5) * -.8))
    return cv.done()


# ---------------------------------------------------------------- the two sheets
# name -> (function, arguments, leaf length as a share of the tile)
BROAD = {
    'sugar_a': (spray, dict(kind='sugar', seed=1, leaf_px=168, gap=.42, size=98, rx=440, ry=460, rough=.22)),
    'sugar_b': (spray, dict(kind='sugar', seed=2, leaf_px=158, gap=.43, size=98, rx=470, ry=430, rough=.30)),
    'sugar_far': (spray, dict(kind='sugar', seed=3, leaf_px=108, gap=.44, gaps=13, size=94, rx=465, ry=465, rough=.24, bough=True)),
    'red_a': (spray, dict(kind='red', seed=4, leaf_px=155, gap=.43, size=96, rx=440, ry=460, rough=.28)),
    'red_b': (spray, dict(kind='red', seed=5, leaf_px=146, gap=.44, size=95, rx=470, ry=430, rough=.32)),
    'red_far': (spray, dict(kind='red', seed=6, leaf_px=100, gap=.45, gaps=13, size=92, rx=465, ry=465, rough=.26, bough=True)),
    'oak_a': (star, dict(kind='redoak', seed=7, leaf_px=185, nodes=5, per=5)),
    'oak_b': (star, dict(kind='redoak', seed=8, leaf_px=178, nodes=5, per=5)),
    'oak_far': (spray, dict(kind='redoak', seed=9, leaf_px=130, gap=.44, gaps=13, size=92, rx=465, ry=465, rough=.26, bough=True)),
    'birch_a': (spray, dict(kind='birch', seed=10, leaf_px=122, gap=.47, rx=430, ry=465, rough=.34, droop=60, hang=.6)),
    'birch_b': (spray, dict(kind='birch', seed=11, leaf_px=116, gap=.48, rx=465, ry=430, rough=.38, droop=60, hang=.6)),
    'birch_far': (spray, dict(kind='birch', seed=12, leaf_px=86, gap=.46, gaps=13, size=84, rx=465, ry=465, rough=.28, bough=True, hang=.6)),
    'elm_a': (ranks, dict(kind='elm', seed=13, leaf_px=165, n=8, step=.36)),
    'elm_b': (ranks, dict(kind='elm', seed=14, leaf_px=150, n=9, step=.38)),
    'elm_far': (ranks, dict(kind='elm', seed=15, leaf_px=105, n=14, step=.40, bough=True)),
}
CONE = {
    'pine_a': (pine, dict(seed=21, needle=104, n=8, gap=62)),
    'pine_b': (pine, dict(seed=22, needle=98, n=9, gap=60)),
    'pine_strip': (strips, dict(seed=23, kind='pine')),
    'pine_far': (pine, dict(seed=24, needle=74, n=14, gap=46, per=50, far=True)),
    'hemlock_a': (hemlock, dict(seed=25, needle=19, n=15, reach=430, sub=7)),
    'hemlock_b': (hemlock, dict(seed=26, needle=18, n=17, reach=420, sub=7)),
    'hemlock_strip': (strips, dict(seed=27, kind='hemlock')),
    'hemlock_far': (hemlock, dict(seed=28, needle=17, n=22, reach=450, sub=9, far=True)),
}
SHEETS = {'broadleaf3': (BROAD, 4), 'conifer3': (CONE, 2)}      # tiles, rows of 512 px


def make(job):
    key, fn, kw = job
    cv = fn(**kw)
    for arr in (cv.a, cv.t):
        arr[:10] = 0; arr[-4:] = 0; arr[:, :10] = 0; arr[:, -10:] = 0
    return key, cv.col.astype(np.float32), cv.a.astype(np.float32), cv.n.astype(np.float32), cv.t.astype(np.float32)


def save(name, spec, rows, pool):
    W = 2048; T = 512; Y = rows * T
    col = np.zeros((Y, W, 3)); al = np.zeros((Y, W)); nm = np.zeros((Y, W, 3)); tr = np.zeros((Y, W)); nm[..., 2] = 1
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
        meta[key] = {'cell': [cx, cy], 'rows': rows, 'box': box, 'fill': round(float((A > .5).sum() / T ** 2 / ((x1 - x0) * (y1 - y0))), 3),
                     'leaf': spec[key][1].get('leaf_px', spec[key][1].get('needle', 0)) / 1024,
                     'mean_linear': [round(float(x), 4) for x in (((col[sl] / 255) ** 2.2)[A > .5]).mean(0)]}
        if key.endswith('_strip'):         # two cards in one cell
            for half, tag in enumerate('ab'):
                B = np.zeros_like(A, bool); B[half * T // 2:(half + 1) * T // 2] = A[half * T // 2:(half + 1) * T // 2] > .4; ys, xs = np.nonzero(B)
                x0, x1 = np.percentile(xs, (.1, 99.9)) / T; y0, y1 = np.percentile(ys, (.1, 99.9)) / T
                meta[key + '_' + tag] = dict(meta[key], box=[float(x0), float(x1), float(1 - y1), float(1 - y0)], fill=round(float(B.sum() / T ** 2 / ((x1 - x0) * (y1 - y0))), 3),
                                             mean_linear=[round(float(x), 4) for x in (((col[sl] / 255) ** 2.2)[B]).mean(0)])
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
        meta = {name: save(name, spec, rows, pool) for name, (spec, rows) in SHEETS.items()}
    json.dump(meta, open(f'{OUT}/atlas3.json', 'w'), indent=1)
    for n, m in meta.items(): print(n, {k: v['fill'] for k, v in m.items()})
