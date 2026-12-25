"""Make the two leaf atlases (broadleaf, conifer): albedo+alpha, normal (tangent space,
OpenGL +Y up in the image), translucency. Also atlas.json with a tight 3-row outline per tile.
Broadleaf albedo is pale and neutral: the leaf colour comes from vertex colour.
usage: geo/run.sh py flora/src/leaves.py OUTDIR"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
from scipy.optimize import linprog

OUT = sys.argv[1]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../geo/lib'))
import places
PH = places.MODELS + '/PolyHaven'
C = 1024          # tile work size, saved at 512
S = 200           # leaf template size


def mirror(right, left_jit=None):
    """right half outline from base to tip -> closed polygon."""
    left = [(-x, y) for x, y in right[::-1][1:-1]]
    return right + left


def serrate(poly, rng, amp, n=4):
    out = []
    P = np.array(poly, float)
    cen = P.mean(0)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        L = np.linalg.norm(b - a)
        k = max(1, int(L / 0.045))
        nrm = np.array([b[1] - a[1], a[0] - b[0]]) / (L + 1e-9)
        if np.dot(nrm, (a + b) / 2 - cen) < 0:
            nrm = -nrm
        for j in range(k):
            t = j / k
            out.append(a + (b - a) * t + nrm * (amp if j % 2 else -amp * 0.4) * rng.uniform(0.3, 1.2) * (k > 1))
    return out


def ovate(w, tipw=0.06, peak=0.4, asym=0.0, n=14):
    pts = []
    for i in range(n + 1):
        t = i / n
        y = 0.1 + 0.9 * t
        k = math.log(0.5) / math.log(peak)
        x = w * math.sin(math.pi * t ** k) ** 0.85
        x *= 1 - 0.35 * max(0, t - 0.75) / 0.25
        pts.append((x, y))
    right = pts
    left = [(-x * (1 - asym), y + asym * 0.05 * (x > 0.1)) for x, y in pts[::-1][1:-1]]
    return right + left


def shapes(kind, rng):
    j = lambda p: [(x * rng.uniform(.93, 1.07), y + rng.uniform(-.012, .012)) for x, y in p]
    if kind == 'sugar':
        r = [(0, .16), (.20, .12), (.34, .20), (.24, .30), (.21, .40), (.36, .44), (.52, .60), (.38, .60),
             (.40, .70), (.25, .66), (.13, .62), (.14, .76), (.22, .80), (.09, .82), (0, 1.0)]
        poly = serrate(j(mirror(r)), rng, .008)
        veins = [(0, 1.0), (.50, .60), (-.50, .60), (.32, .22), (-.32, .22)]
        return poly, veins, 'palm'
    if kind == 'red':
        r = [(0, .14), (.16, .16), (.34, .30), (.24, .36), (.46, .58), (.32, .58), (.34, .68), (.17, .64),
             (.19, .78), (.10, .80), (0, 1.0)]
        return serrate(j(mirror(r)), rng, .022), [(0, 1.0), (.45, .58), (-.45, .58), (.3, .3), (-.3, .3)], 'palm'
    if kind == 'redoak':
        r = [(0, .08), (.07, .18), (.27, .24), (.29, .33), (.12, .36), (.10, .40), (.40, .46), (.45, .58),
             (.25, .55), (.13, .57), (.35, .70), (.34, .81), (.19, .76), (.11, .77), (.18, .91), (0, 1.0)]
        return serrate(j(mirror(r)), rng, .010), [(0, 1.0), (.3, .3), (-.3, .3), (.43, .57), (-.43, .57), (.33, .8), (-.33, .8)], 'pin'
    if kind == 'whiteoak':
        r = [(0, .08), (.05, .2), (.19, .26), (.24, .33), (.20, .38), (.10, .41), (.20, .46), (.36, .53), (.37, .62),
             (.27, .65), (.13, .63), (.20, .69), (.31, .77), (.29, .85), (.19, .86), (.10, .84), (.15, .93), (.08, .99), (0, 1.0)]
        return j(mirror(r)), [(0, 1.0), (.22, .32), (-.22, .32), (.36, .6), (-.36, .6), (.29, .82), (-.29, .82)], 'pin'
    if kind == 'birch':
        return serrate(ovate(.33 * rng.uniform(.9, 1.1), peak=.36), rng, .014), [(0, 1)] + [(s * .28, y) for y in (.4, .55, .7, .82) for s in (1, -1)], 'pin'
    if kind == 'elm':
        return serrate(ovate(.27 * rng.uniform(.9, 1.1), peak=.45, asym=.12), rng, .016), [(0, 1)] + [(s * .24, y) for y in (.34, .46, .58, .70, .82) for s in (1, -1)], 'pin'
    if kind == 'crab':
        return serrate(ovate(.28 * rng.uniform(.9, 1.15), peak=.45), rng, .006), [(0, 1)] + [(s * .2, y) for y in (.42, .6, .76) for s in (1, -1)], 'pin'
    raise ValueError(kind)


def leaf_template(kind, rng):
    """RGBA albedo (pale neutral), height, translucency."""
    B = S * 4
    poly, veins, mode = shapes(kind, rng)
    px = lambda p: (B / 2 + p[0] * B * .92, B * .97 - p[1] * B * .92)
    mask = Image.new('L', (B, B), 0)
    d = ImageDraw.Draw(mask)
    d.polygon([px(p) for p in poly], fill=255)
    vm = Image.new('L', (B, B), 0)
    dv = ImageDraw.Draw(vm)
    base = (0, .16 if mode == 'palm' else .1)
    for i, v in enumerate(veins):
        if mode == 'palm':
            dv.line([px(base), px((v[0] * .97, v[1] * .99))], fill=255, width=int(B * .011))
            for t in (.4, .62, .8):
                a = np.array(base) + (np.array(v) - base) * t
                for s in (-1, 1):
                    dr = np.array(v) - base
                    dr = dr / np.linalg.norm(dr)
                    q = a + (dr * .8 + s * np.array([-dr[1], dr[0]]) * .6) * .11 * (1.1 - t)* 1.6
                    dv.line([px(a), px(q)], fill=170, width=int(B * .005))
        else:
            if i == 0:
                dv.line([px(base), px(v)], fill=255, width=int(B * .014))
            else:
                dv.line([px((0, max(.1, v[1] - .17))), px((v[0] * .95, v[1]))], fill=210, width=int(B * .007))
    mask = mask.resize((S, S), Image.LANCZOS)
    vm = vm.resize((S, S), Image.LANCZOS)
    m = np.array(mask, float) / 255
    v = np.array(vm, float) / 255 * m
    def noise(sig):
        n = ndimage.gaussian_filter(rng.standard_normal((S, S)), sig)
        return n / (n.std() + 1e-9)
    lum = 1 + .05 * noise(9) + .035 * noise(2)
    rgb = np.ones((S, S, 3)) * np.array([205, 205, 205]) * lum[..., None]
    rgb += v[..., None] * np.array([16, 18, 6])
    # margin browning and spots
    inner = ndimage.distance_transform_edt(m > .5)
    edge = np.clip(1 - inner / (S * .06), 0, 1) * np.clip(noise(14), 0, 2) * .5
    spots = np.clip(noise(3.0) - 1.9, 0, 1) * np.clip(noise(20) + .3, 0, 1)
    brown = np.clip(edge + spots * 1.4, 0, 1)[..., None]
    rgb = rgb * (1 - brown) + rgb * np.array([.66, .52, .40]) * brown
    H = -ndimage.gaussian_filter(v, 1.2) * 2.0 + ndimage.gaussian_filter(noise(6), 1) * .35
    H += ((np.arange(S) - S / 2) / S) ** 2 * 22 * rng.uniform(-1, 1)  # fold about midrib
    tr = m * (.85 - .5 * v - .35 * brown[..., 0])
    return np.dstack([np.clip(rgb, 0, 255), m * 255]), H, tr


class Canvas:
    def __init__(s):
        s.col = np.zeros((C, C, 3))
        s.a = np.zeros((C, C))
        s.n = np.zeros((C, C, 3)); s.n[..., 2] = 1
        s.t = np.zeros((C, C))

    def over(s, x0, y0, col, a, n, t):
        h, w = a.shape
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(C, x0 + w), min(C, y0 + h)
        if xb <= xa or yb <= ya:
            return
        sl = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
        dl = (slice(ya, yb), slice(xa, xb))
        al = a[sl][..., None]
        s.col[dl] = s.col[dl] * (1 - al) + col[sl] * al
        s.n[dl] = s.n[dl] * (1 - al) + n[sl] * al
        s.t[dl] = s.t[dl] * (1 - al[..., 0]) + t[sl] * al[..., 0]
        s.a[dl] = a[sl] + s.a[dl] * (1 - a[sl])

    def line(s, pts, widths, colour):
        ss = 2
        pts = np.array(pts, float)
        lo = pts.min(0) - max(widths) - 2
        hi = pts.max(0) + max(widths) + 2
        W, H = (np.ceil(hi - lo)).astype(int)
        im = Image.new('L', (W * ss, H * ss), 0)
        d = ImageDraw.Draw(im)
        for i in range(len(pts) - 1):
            w = max(1, int(widths[i] * ss))
            d.line([tuple((pts[i] - lo) * ss), tuple((pts[i + 1] - lo) * ss)], fill=255, width=w)
            r = w / 2
            q = (pts[i + 1] - lo) * ss
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=255)
        a = np.array(im.resize((W, H), Image.LANCZOS), float) / 255
        col = np.ones((H, W, 3)) * colour
        n = np.zeros((H, W, 3)); n[..., 2] = 1
        s.over(int(lo[0]), int(lo[1]), col, a, n, np.zeros((H, W)))

    def leaf(s, tpl, at, ang, length, squash, tilt, shade, tint):
        """ang: image-space direction of the tip, radians, 0 = up, positive = clockwise."""
        rgba, H, tr = tpl
        k = length / (S * .80)
        base = np.array([S / 2, S * .97 - .10 * S * .92])
        ca, sa = math.cos(ang), math.sin(ang)
        M = np.array([[ca, -sa], [sa, ca]]) @ np.diag([squash[0] * k, squash[1] * k])
        corners = (np.array([[0, 0], [S, 0], [0, S], [S, S]]) - base) @ M.T + np.array(at)
        lo = np.floor(corners.min(0)).astype(int); hi = np.ceil(corners.max(0)).astype(int)
        W, Hh = hi - lo
        Mi = np.linalg.inv(M)
        off = base + Mi @ (lo - np.array(at))
        data = (Mi[0, 0], Mi[0, 1], off[0], Mi[1, 0], Mi[1, 1], off[1])
        def warp(a):
            return np.array(Image.fromarray(a.astype(np.float32), 'F').transform((int(W), int(Hh)), Image.AFFINE, data, resample=Image.BILINEAR))
        A = rgba[..., 3] / 255
        a = np.clip(warp(A), 0, 1)
        col = np.dstack([warp(rgba[..., i] * A) for i in range(3)]) / np.maximum(a[..., None], 1e-3)
        h = warp(H * k)
        gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.0))
        # image y points down; normal map y points up
        n = np.dstack([-gx * 1.6 + tilt[0], gy * 1.6 + tilt[1], np.ones_like(h)])
        n /= np.linalg.norm(n, axis=2)[..., None]
        s.over(int(lo[0]), int(lo[1]), np.clip(col * shade * tint, 0, 255), a, n, np.clip(warp(tr), 0, 1))


def qbez(a, b, c, n=10):
    t = np.linspace(0, 1, n)[:, None]
    a, b, c = map(np.array, (a, b, c))
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c


def broad_tile(kind, rng, leaf_px, count, petiole, spread=1.0):
    cv = Canvas()
    tpls = [leaf_template(kind, rng) for _ in range(5)]
    twigcol = np.array([74, 56, 44])
    main = qbez((512, 1010), (512 + rng.uniform(-90, 90), 700), (512 + rng.uniform(-70, 70), 270 + rng.uniform(-30, 40)), 16)
    twigs = [(main, 11)]
    nside = 7
    for i in range(nside):
        t = .14 + .72 * (i + rng.uniform(0, .6)) / nside
        k = int(t * 15)
        o = main[k]
        d = main[k + 1] - main[k]; d /= np.linalg.norm(d)
        side = 1 if i % 2 else -1
        a = side * rng.uniform(.65, 1.2)
        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        d2 = R @ d
        L = rng.uniform(190, 330) * spread * (1 - .35 * t)
        end = o + d2 * L + np.array([0, -30])
        twigs.append((qbez(o, o + d2 * L * .55 + np.array([0, 20]), end, 8), 6))
    for pts, w in twigs:
        cv.line(pts, np.linspace(w, 3, len(pts)), twigcol)
    sites = []
    for pts, w in twigs:
        for _ in range(count // len(twigs) + 1):
            u = rng.uniform(.25, 1.0) ** .7
            k = min(len(pts) - 2, int(u * (len(pts) - 1)))
            d = pts[k + 1] - pts[k]
            ang = math.atan2(d[0], -d[1])
            sites.append((pts[k], ang + rng.choice([-1, 1]) * rng.uniform(.3, 1.5)))
        d = pts[-1] - pts[-2]
        for da in (-.5, .05, .6):
            sites.append((pts[-1], math.atan2(d[0], -d[1]) + da + rng.uniform(-.2, .2)))
    rng.shuffle(sites)
    for i, (p, ang) in enumerate(sites):
        depth = i / len(sites)
        L = leaf_px * rng.uniform(.72, 1.15)
        pl = petiole * L * rng.uniform(.6, 1.3)
        q = np.array(p) + np.array([math.sin(ang), -math.cos(ang)]) * pl
        la = ang + rng.uniform(-.45, .45)
        la = math.atan2(math.sin(la), math.cos(la) - .18)
        tipq = q + np.array([math.sin(la), -math.cos(la)]) * L
        if not (20 < tipq[0] < C - 20 and 20 < tipq[1] < C - 12):
            L *= .65
        cv.line([p, q], [3.2, 2.6], twigcol * 1.15)
        sq = [1, 1]
        sq[rng.integers(2)] = rng.uniform(.5, 1.0)
        r = rng.random()
        tint = np.array([1, 1, 1.0])
        if r < .16: tint = np.array([1.10, .93, .75])       # warmer
        elif r < .30: tint = np.array([.88, 1.07, .90])     # greener
        elif r < .34: tint = np.array([.72, .58, .48])      # brown leaf
        elif r < .46: tint = np.array([1.14, 1.12, .9])     # lighter
        cv.leaf(tpls[rng.integers(len(tpls))], q, la, L, sq, rng.normal(0, .33, 2), .74 + .34 * depth, tint)
    return cv


def pine_tile(rng):
    cv = Canvas()
    main = qbez((512, 1015), (512 + rng.uniform(-70, 70), 720), (512 + rng.uniform(-60, 60), 330), 16)
    twigs = [(main, 16)]
    for i in range(7):
        k = int((.1 + .75 * i / 7) * 15)
        o = main[k]
        a = (1 if i % 2 else -1) * rng.uniform(.6, 1.15)
        d = np.array([math.sin(a), -math.cos(a)])
        L = rng.uniform(150, 300)
        twigs.append((qbez(o, o + d * L * .5, o + d * L + np.array([0, -55]), 8), 9))
    tufts = []
    for pts, w in twigs:
        cv.line(pts, np.linspace(w, 5, len(pts)), np.array([86, 68, 52]))
        d = pts[-1] - pts[-2]
        base = math.atan2(d[0], -d[1])
        tufts.append((pts[-1], base, 125))
        for u in (.45, .72):
            k = int(u * (len(pts) - 1))
            d = pts[k + 1] - pts[k]
            tufts.append((pts[k], math.atan2(d[0], -d[1]), 75))
    rng.shuffle(tufts)
    for i, (p, ang, n) in enumerate(tufts):
        shade = .7 + .42 * i / len(tufts)
        for _ in range(n):
            a = ang + rng.normal(0, .62)
            L = rng.uniform(95, 190)
            d = np.array([math.sin(a), -math.cos(a)])
            a2 = a + rng.normal(0, .16)
            d2 = np.array([math.sin(a2), -math.cos(a2)])
            p0 = np.array(p) + rng.normal(0, 6, 2)
            p1 = p0 + d * L * .55
            p2 = p1 + d2 * L * .45 + np.array([0, rng.uniform(0, 18)])
            c = np.array([106, 128, 78]) * shade * rng.uniform(.82, 1.2)
            if rng.random() < .025: c = np.array([168, 132, 68]) * shade
            cv.line([p0, p1, p2], [5.2, 4.2], c)
    cv.t = cv.a * .35
    return cv


def fir_parts():
    rgb = np.array(Image.open(f'{PH}/fir_tree_01/textures/fir_tree_01_twig_diff_2k.png').convert('RGB'), float)
    al = np.array(Image.open(f'{PH}/fir_tree_01/textures/fir_tree_01_twig_alpha_2k.png').convert('L'), float) / 255
    nm = Image.open(f'{PH}/fir_tree_01/textures/fir_tree_01_twig_nor_gl_2k.png')
    nm = np.array(nm.convert('RGB'), float) / 255 * 2 - 1
    big = ndimage.binary_dilation(al > .5, iterations=4)
    big[:, :330] = False
    lab, n = ndimage.label(big)
    boxes = ndimage.find_objects(lab)
    parts = []
    for i, sl in enumerate(boxes):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h > 250 and w > 220 and h < 1100 and w < 900 and h > w * .75:
            a = al[sl] * (lab[sl] == i + 1)
            parts.append((rgb[sl], a, nm[sl]))
    parts.sort(key=lambda p: -p[1].sum())
    print('fir sprays found', len(parts), [p[1].shape for p in parts[:6]])
    return parts[:5]


def paste_part(cv, part, at, ang, length, shade, squash):
    rgb, a, nm = part
    h, w = a.shape
    k = length / h
    size = (max(2, int(w * k * squash)), max(2, int(length)))
    def rs(x, mode='F'):
        return Image.fromarray(x.astype(np.float32), 'F').resize(size, Image.LANCZOS)
    pad = int(length * 1.05)
    def place(x, fill):
        im = Image.new('F', (size[0] + 2 * pad, size[1] * 2), fill)
        im.paste(rs(x), (pad, 0))
        return np.array(im.rotate(-math.degrees(ang), center=(pad + size[0] / 2, size[1]), resample=Image.BILINEAR, fillcolor=fill,
                                  expand=False))
    A = np.clip(place(a, 0), 0, 1)
    col = np.dstack([place(rgb[..., i] * a, 0) for i in range(3)]) / np.maximum(A[..., None], 1e-3)
    n = np.dstack([place(nm[..., 0], 0), place(nm[..., 1], 0), place(nm[..., 2], 1)])
    x0 = int(at[0] - (pad + size[0] / 2)); y0 = int(at[1] - size[1])
    cv.over(x0, y0, np.clip(col * shade, 0, 255), A, n, A * .3)


def hemlock_tile(parts, rng):
    cv = Canvas()
    main = qbez((512, 1015), (512 + rng.uniform(-50, 50), 700), (512 + rng.uniform(-50, 50), 320), 16)
    cv.line(main, np.linspace(14, 4, 16), np.array([72, 56, 44]))
    items = []
    for i in range(18):
        k = int((.06 + .82 * i / 18) * 15)
        a = (1 if i % 2 else -1) * rng.uniform(.65, 1.15)
        items.append((main[k], a, rng.uniform(330, 450) * (1 - .35 * i / 18)))
    for a in (-.45, .45, 0):
        items.append((main[-1], a, rng.uniform(250, 330)))
    order = rng.permutation(len(items))
    for j, i in enumerate(order):
        at, a, L = items[i]
        paste_part(cv, parts[rng.integers(len(parts))], at, a, L, (1.0 + .45 * j / len(items)) * np.array([.92, 1.0, .93]), rng.uniform(.95, 1.25))
    return cv


def outline(a):
    """tight 3-row outline: rows (y, xl, xr) in tile units, y up, covering all alpha."""
    ys, xs = np.nonzero(a > .35)
    y0, y1 = ys.min(), ys.max()
    rows = np.arange(y0, y1 + 1)
    xl = np.full(len(rows), np.nan); xr = xl.copy()
    for i, y in enumerate(rows):
        x = xs[ys == y]
        if len(x):
            xl[i], xr[i] = x.min(), x.max()
    ok = ~np.isnan(xl)
    rows, xl, xr = rows[ok], xl[ok], xr[ok]
    best = None
    for fm in np.linspace(.25, .75, 11):
        ym = y0 + (y1 - y0) * fm
        B = np.zeros((len(rows), 3))
        for i, y in enumerate(rows):
            if y <= ym:
                t = (y - y0) / max(ym - y0, 1); B[i] = (1 - t, t, 0)
            else:
                t = (y - ym) / max(y1 - ym, 1); B[i] = (0, 1 - t, t)
        cost = B.sum(0)
        rr = linprog(cost, A_ub=-B, b_ub=-(xr + 2), bounds=[(0, C)] * 3).x
        rl = linprog(-cost, A_ub=B, b_ub=(xl - 2), bounds=[(0, C)] * 3).x
        area = cost @ rr - cost @ rl
        if best is None or area < best[0]:
            best = (area, [y0, ym, y1], rl, rr)
    _, yy, rl, rr = best
    # image y down -> tile v up
    return [[1 - yy[i] / C, rl[i] / C, rr[i] / C] for i in (2, 1, 0)], float((a > .35).sum() / max(best[0], 1))


def save_atlas(name, tiles):
    W = 2048
    col = np.zeros((W, W, 3)); al = np.zeros((W, W)); nm = np.zeros((W, W, 3)); tr = np.zeros((W, W))
    nm[..., 2] = 1
    meta = {}
    for idx, (key, cv) in enumerate(tiles):
        # keep a clean gutter
        g = 10
        for arr in (cv.a, cv.t):
            arr[:g] = 0; arr[-4:] = 0; arr[:, :g] = 0; arr[:, -g:] = 0
        cx, cy = idx % 4, idx // 4
        def down(x):
            return np.array(Image.fromarray(x.astype(np.float32), 'F').resize((512, 512), Image.BOX))
        sl = (slice(cy * 512, cy * 512 + 512), slice(cx * 512, cx * 512 + 512))
        A = down(cv.a)
        al[sl] = A
        col[sl] = np.dstack([down(cv.col[..., i] * cv.a) for i in range(3)]) / np.maximum(A[..., None], 1e-4)
        n = np.dstack([down(cv.n[..., i]) for i in range(3)])
        nm[sl] = n / np.maximum(np.linalg.norm(n, axis=2)[..., None], 1e-4)
        tr[sl] = down(cv.t)
        rows, fill = outline(cv.a)
        meta[key] = {'cell': [cx, cy], 'rows': rows, 'fill': round(fill, 3),
                     'cover': round(float((A > .35).mean()), 3),
                     'mean_linear': [round(float(x), 4) for x in (((col[sl] / 255) ** 2.2)[A > .5]).mean(0)]}
    # bleed colour into transparent texels so mips do not darken the edges
    solid = al > .5
    _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
    col = np.where(solid[..., None], col, col[iy, ix])
    nm = np.where(solid[..., None], nm, nm[iy, ix])
    Image.fromarray(np.dstack([col, al * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(f'{OUT}/{name}_albedo.png')
    Image.fromarray(((nm * .5 + .5) * 255).clip(0, 255).astype(np.uint8), 'RGB').save(f'{OUT}/{name}_normal.png')
    Image.fromarray((tr * 255).clip(0, 255).astype(np.uint8), 'L').save(f'{OUT}/{name}_translucency.png')
    return meta


def main():
    only = sys.argv[2] if len(sys.argv) > 2 else 'both'
    try:
        meta = json.load(open(f'{OUT}/atlas.json'))
    except FileNotFoundError:
        meta = {}
    rng = np.random.default_rng(7)
    if only in ('both', 'broad'):
        T = []
        for i in range(3): T.append((f'sugar{i}', broad_tile('sugar', rng, 150, 58, .45)))
        for i, k in enumerate(['redoak', 'redoak', 'whiteoak']): T.append((f'oak{i}', broad_tile(k, rng, 180, 42, .22)))
        for i in range(2): T.append((f'birch{i}', broad_tile('birch', rng, 108, 140, .35)))
        for i in range(3): T.append((f'red{i}', broad_tile('red', rng, 130, 90, .5)))
        for i in range(3): T.append((f'elm{i}', broad_tile('elm', rng, 118, 140, .1)))
        for i in range(2): T.append((f'crab{i}', broad_tile('crab', rng, 102, 150, .3)))
        meta['broadleaf'] = save_atlas('broadleaf', T)
    if only in ('both', 'conifer'):
        parts = fir_parts()
        T = [(f'pine{i}', pine_tile(rng)) for i in range(4)] + [(f'hemlock{i}', hemlock_tile(parts, rng)) for i in range(4)]
        meta['conifer'] = save_atlas('conifer', T)
    json.dump(meta, open(f'{OUT}/atlas.json', 'w'), indent=1)
    for a in meta:
        print(a, {k: (v['cover'], v['fill']) for k, v in meta[a].items()})


main()
