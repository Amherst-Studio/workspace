"""Seamless surface textures for the material slots: ./run.sh py tex/make.py
Writes tex/<slot>.png (grey, mean 0.5, overlays on the face colour), tex/<slot>_detail.png (HDRP detail map:
R albedo grey, G normal Y, B smoothness, A normal X) and tex/scale.json (metres covered by one square texture).
u runs along the wall (image right), v runs up (image up). Store and import as linear data (not sRGB)."""
import os, json, zlib
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
N = 1024


class Tile:
    """One square tile of S metres. U,V are the pixel centres in metres; row 0 is the top."""
    def __init__(s, name, S):
        s.S = S
        s.px = S / N
        s.rng = np.random.default_rng(zlib.crc32(name.encode()))
        c = (np.arange(N) + .5) * s.px
        s.U, s.V = np.meshgrid(c, c[::-1])

    def noise(s, su, sv=None):
        """Periodic Gaussian-filtered noise, std 1. su, sv: blur sigma in metres along u and v."""
        sv = su if sv is None else sv
        fu = np.fft.rfftfreq(N)
        fv = np.fft.fftfreq(N)[:, None]
        k = np.exp(-2 * np.pi ** 2 * ((su / s.px * fu) ** 2 + (sv / s.px * fv) ** 2))
        k[0, 0] = 0
        a = np.fft.irfft2(np.fft.rfft2(s.rng.standard_normal((N, N))) * k, s=(N, N))
        return a / a.std()

    def cover(s, d, half):
        """Antialiased mask of |d| < half (d, half in metres). Lines thinner than a pixel fade, not flicker."""
        return np.clip((half - np.abs(d)) / s.px + .5, 0, 1)


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def near(x, period):
    """Signed distance to the nearest multiple of period."""
    return (x + period / 2) % period - period / 2


def widths(rng, S, lo, hi):
    """Random widths in about [lo, hi] that add up to exactly S."""
    w = []
    while sum(w) < S:
        w.append(rng.uniform(lo, hi))
    if len(w) > 1 and sum(w) - S > w[-1] / 2:
        w.pop()
    return np.array(w) * S / sum(w)


def pieces(u, S, w, shift):
    """For positions u in a course cut into widths w starting at shift: (piece index, from left edge, to right edge)."""
    e = np.concatenate(([0], np.cumsum(w)))
    x = (u - shift) % S
    i = np.clip(np.searchsorted(e, x, side='right') - 1, 0, len(w) - 1)
    return i, x - e[i], e[i + 1] - x


def clapboard():
    t = Tile('clapboard', 3.0)
    p, n = .10, 30
    V = t.V + .043
    k = np.floor(V / p).astype(int) % n
    f = V % p                                       # height above this board's butt edge
    g = np.full((N, N), .515)
    h = .012 * (1 - f / p)                          # each board leans out towards its butt
    prev = []
    joint = np.zeros((N, N))
    tone = np.zeros((N, N))
    for c in range(n):
        m = k == c
        for _ in range(200):                        # joints staggered from the course below
            a = t.rng.uniform(0, t.S)
            J = [a, (a + t.rng.uniform(1.3, 1.7)) % t.S]
            if all(abs(near(x - y, t.S)) > .35 for x in J for y in prev):
                break
        prev = J
        lo, hi = sorted(J)
        u = t.U[m]
        joint[m] = np.maximum(t.cover(u - lo, .0022), t.cover(u - hi, .0022))
        tn = t.rng.normal(0, .012, 2)
        tone[m] = tn[((u >= lo) & (u < hi)).astype(int)]
    grain = t.noise(.09, .0018)
    g += tone + .016 * grain + .010 * t.noise(.25, .25)
    g += .05 * t.cover(f - .004, .003)              # lit lower edge
    g -= .24 * ramp(f, p - .022, p - .004)          # shadow of the butt above
    g -= .14 * joint
    h += .0002 * grain - .002 * joint
    return t, g, h, .5 - .1 * joint


def wall_shingle():
    t = Tile('wall_shingle', 2.6)
    p, n = .13, 20
    V = t.V + .031
    W = [widths(t.rng, t.S, .085, .19) for _ in range(n)]
    sh = [t.rng.uniform(0, t.S) for _ in range(n)]
    off = [t.rng.uniform(0, .010, len(w)) for w in W]
    k = np.floor(V / p).astype(int)
    f = V - k * p
    o = np.zeros((N, N))
    for c in range(n):
        m = k % n == c
        o[m] = off[c][pieces(t.U[m], t.S, W[c], sh[c])[0]]
    k = np.where(f < o, k - 1, k)                   # ragged butt line: below it we see the course under
    g = np.zeros((N, N))
    gap = np.zeros((N, N))
    f2 = np.zeros((N, N))
    top = np.zeros((N, N))
    for c in range(n):
        m = k % n == c
        u = t.U[m]
        i, a, b = pieces(u, t.S, W[c], sh[c])
        j = pieces(u, t.S, W[(c + 1) % n], sh[(c + 1) % n])[0]
        v = V[m] - k[m] * p
        f2[m] = v - off[c][i]
        top[m] = p + off[(c + 1) % n][j] - v        # distance up to the butt above
        g[m] = .515 + t.rng.normal(0, .035, len(W[c]))[i]
        gap[m] = t.cover(np.minimum(a, b), .0028)
    grain = t.noise(.0025, .06)
    g += .028 * grain + .012 * t.noise(.15)
    g -= .18 * ramp(-top, -.024, -.004)
    g += .04 * t.cover(f2 - .004, .003)
    g -= .17 * gap
    h = .011 * np.clip(1 - f2 / p, 0, 1) + .0005 * grain - .004 * gap
    return t, g, h, .5 - .08 * gap


def board_batten():
    t = Tile('board_batten', 2.4)
    p = .30
    U = t.U + .085
    d = near(U, p)                                  # 0 on a batten
    board = np.floor(U / p).astype(int) % 8
    bat = t.cover(d, .025)
    grain = t.noise(.0022, .12)
    g = .5 + t.rng.normal(0, .014, 8)[board] + .022 * grain + .010 * t.noise(.2)
    g += .05 * bat
    g -= .15 * t.cover(d - .033, .008)              # shadow on the right of each batten
    g += .06 * t.cover(d + .022, .003) - .05 * t.cover(d + .028, .002)
    h = .018 * ramp(-np.abs(d), -.029, -.022) + .0003 * grain
    return t, g, h, np.full((N, N), .5)


def brick():
    t = Tile('brick', 2.7)
    pu, pv, joint = .225, .075, .010
    V = t.V + .031
    U = t.U + .047
    k = np.floor(V / pv).astype(int) % 36
    U = U + (k % 2) * pu / 2
    U = U + .0007 * t.noise(.02)
    V = V + .0007 * t.noise(.02)
    i = np.floor(U / pu).astype(int) % 12
    du = pu / 2 - np.abs(U % pu - pu / 2)           # distance to the nearest joint centre line
    dv = pv / 2 - np.abs(V % pv - pv / 2)
    face = np.clip((np.minimum(du, dv) - joint / 2) / t.px + .5, 0, 1)
    tone = t.rng.normal(0, .034, (36, 12))
    dark = t.rng.random((36, 12))
    tone = tone - .075 * (dark < .08) + .05 * (dark > .95)
    speck = t.noise(.0035)
    blotch = t.noise(.025)
    br = .475 + tone[k, i] + .022 * speck + .016 * blotch
    mortar = .655 + .025 * t.noise(.004) + .012 * t.noise(.3)
    g = mortar * (1 - face) + br * face
    g -= .07 * t.cover(V % pv - (pv - joint / 2 - .002), .003)     # brick above shades the top of the bed joint
    edge = ramp(np.minimum(du, dv), joint / 2 - .002, joint / 2 + .005)
    h = .006 * edge + face * (.0007 * speck + .0006 * blotch)
    return t, g, h, .5 - .1 * (1 - face) + .03 * face * blotch


def stone():
    t = Tile('stone', 3.0)
    H = widths(t.rng, t.S, .22, .36)
    base = np.concatenate(([0], np.cumsum(H)))
    V = (t.V + .09) % t.S
    U = t.U + .004 * t.noise(.05)
    V = (V + .003 * t.noise(.05)) % t.S
    c = np.clip(np.searchsorted(base, V, side='right') - 1, 0, len(H) - 1)
    g = np.zeros((N, N))
    d = np.zeros((N, N))
    prev = []
    for r in range(len(H)):
        m = c == r
        for _ in range(300):
            w = widths(t.rng, t.S, .38, .85)
            sh = t.rng.uniform(0, t.S)
            J = (sh + np.cumsum(w)) % t.S
            if all(abs(near(x - y, t.S)) > .12 for x in J for y in prev):
                break
        prev = J
        i, a, b = pieces(U[m], t.S, w, sh)
        g[m] = .485 + t.rng.normal(0, .045, len(w))[i]
        d[m] = np.minimum(np.minimum(a, b), np.minimum(V[m] - base[r], base[r + 1] - V[m]))
    face = np.clip((d - .006) / t.px + .5, 0, 1)
    tex = t.noise(.012)
    fine = t.noise(.003)
    g += .025 * tex + .018 * fine + .020 * t.noise(.09)
    g = g * face + (.62 + .015 * fine) * (1 - face)
    h = .010 * ramp(d, .004, .03) + face * (.0025 * tex + .0005 * fine)
    return t, g, h, .5 - .06 * (1 - face)


def stucco():
    t = Tile('stucco', 2.0)
    a = t.noise(.004)
    b = t.noise(.012)
    c = t.noise(.22)
    g = .5 + .022 * a + .016 * b + .018 * c
    h = .0012 * a + .0014 * b
    return t, g, h, .5 - .02 * a


def concrete():
    t = Tile('concrete', 2.4)
    p = .15
    V = t.V + .052
    k = np.floor(V / p).astype(int) % 16
    fin = near(V, p)                                # board joint leaves a thin ridge
    grain = t.noise(.14, .004)
    g = .505 + t.rng.normal(0, .017, 16)[k] + .010 * grain
    g -= .055 * t.cover(fin, .003)
    g += .035 * t.cover(fin - .005, .0025)
    g += .026 * t.noise(.20) + .012 * t.noise(.004)
    streak = np.clip(t.noise(.018, .35) - .6, 0, 2.5)
    g -= .028 * streak
    pit = np.clip(t.noise(.004) - 2.4, 0, 1.5)
    g -= .06 * pit
    du = near(t.U - .6, 1.2)
    dv = near(t.V - .375, .6)
    r = np.hypot(du, dv)
    hole = np.clip((.016 - r) / t.px + .5, 0, 1)
    ring = t.cover(r - .023, .006)
    drip = np.exp(-(du / .012) ** 2) * ((dv < -.015) & (dv > -.25)) * np.clip(1 + (dv + .015) / .235, 0, 1)
    g -= .19 * hole + .04 * ring + .05 * drip
    h = .0016 * t.cover(fin, .004) + .0004 * grain - .001 * pit - .009 * hole + .0006 * ring
    return t, g, h, .5 - .05 * streak / 2.5


def block():
    t = Tile('block', 2.4)
    pu, pv = .4, .2
    V = t.V + .065
    k = np.floor(V / pv).astype(int) % 12
    U = t.U + .093 + (k % 2) * pu / 2
    i = np.floor(U / pu).astype(int) % 6
    d = np.minimum(pu / 2 - np.abs(U % pu - pu / 2), pv / 2 - np.abs(V % pv - pv / 2))
    face = np.clip((d - .005) / t.px + .5, 0, 1)
    por = t.noise(.0035)
    mid = t.noise(.015)
    g = .495 + t.rng.normal(0, .020, (12, 6))[k, i] + .030 * por + .014 * mid
    g = g * face + (.55 + .015 * por) * (1 - face)
    g -= .09 * t.cover(V % pv - (pv - .007), .003)
    h = .005 * ramp(d, .002, .010) + face * .0008 * por
    return t, g, h, np.full((N, N), .5)


def metal_panel():
    t = Tile('metal_panel', 2.4)
    U = t.U + .11
    d = near(U, .30)
    rib = ramp(-np.abs(d), -.032, -.016)
    can = t.noise(.09, .5)
    g = .5 + .012 * can + .006 * t.noise(.004)
    g += .07 * t.cover(d + .023, .007) - .11 * t.cover(d - .025, .008)
    g += .02 * t.cover(d, .014)
    for x in (.10, .20):                            # two shallow stiffening beads between ribs
        g += .022 * t.cover(near(U - x, .30) + .004, .004) - .022 * t.cover(near(U - x, .30) - .004, .004)
    h = .022 * rib + .0025 * (ramp(-np.abs(near(U - .10, .3)), -.012, 0) + ramp(-np.abs(near(U - .20, .3)), -.012, 0)) + .0006 * can
    return t, g, h, .5 + .02 * can


def shingle_roof(t, p, n, W, sh, spread, gapw, butt, shadow, thick, grit, gritsize, patch):
    """Lapped roofing: courses of exposure p, each cut into pieces W[c]; v runs up the slope."""
    V = t.V + p * .37
    k = np.floor(V / p).astype(int) % n
    f = V % p
    g = np.zeros((N, N))
    gap = np.zeros((N, N))
    lift = np.zeros((N, N))
    for c in range(n):
        m = k == c
        i, a, b = pieces(t.U[m], t.S, W[c], sh[c])
        g[m] = .515 + t.rng.normal(0, spread, len(W[c]))[i]
        gap[m] = t.cover(np.minimum(a, b), gapw)
        lift[m] = t.rng.uniform(.8, 1.25, len(W[c]))[i]
    grain = t.noise(gritsize)
    g += grit * grain + patch * t.noise(.12)
    g -= shadow * ramp(f, p - .024, p - .004)
    g += .035 * t.cover(f - .004, .003)
    g -= butt * gap
    h = thick * lift * (1 - f / p) * (1 - gap) + .0006 * grain
    return g, h, gap


def roof_asphalt():
    t = Tile('roof_asphalt', 2.24)
    W = [np.full(7, .32) for _ in range(16)]
    sh = [.053 + (c % 2) * .16 for c in range(16)]
    g, h, gap = shingle_roof(t, .14, 16, W, sh, .045, .0055, .17, .15, .007, .032, .0024, .012)
    return t, g, h, .5 - .05 * gap


def roof_slate():
    t = Tile('roof_slate', 2.4)
    W = [widths(t.rng, t.S, .22, .34) for _ in range(12)]
    sh = [.04 + (c % 2) * .14 + t.rng.uniform(-.04, .04) for c in range(12)]
    g, h, gap = shingle_roof(t, .20, 12, W, sh, .055, .0030, .17, .15, .009, .010, .004, .022)
    cleft = t.noise(.05, .012)
    g += .014 * cleft
    h += .0006 * cleft
    return t, g, h, .5 + .05 * t.noise(.06) * (1 - gap)


def roof_seam():
    t = Tile('roof_seam', 1.8)
    U = t.U + .17
    d = near(U, .45)
    can = t.noise(.07, .35)
    g = .5 + .010 * can + .006 * t.noise(.004)
    g += .11 * t.cover(d + .006, .006) - .13 * t.cover(d - .022, .013)
    h = .030 * ramp(-np.abs(d), -.014, -.004) + .0008 * can
    return t, g, h, .5 + .03 * can


def roof_membrane():
    t = Tile('roof_membrane', 4.0)
    U = t.U + .63
    d = near(U, 2.0)
    warp = t.noise(.11) + .3 * t.noise(.03)
    pud = ramp(warp, 1.15, 1.35)
    rim = np.exp(-((warp - 1.2) / .10) ** 2)
    fine = t.noise(.005)
    g = .505 + .012 * fine + .022 * t.noise(.35)
    g += .05 * t.cover(d - .045, .045)              # welded lap strip
    g -= .12 * t.cover(d - .094, .007)
    g -= .022 * pud + .030 * rim
    h = .003 * t.cover(d - .045, .045) + .0003 * fine
    return t, g, h, .5 + .17 * pud


def wood():
    t = Tile('wood', 2.8)
    p, n = .14, 20
    V = t.V + .047
    k = np.floor(V / p).astype(int) % n
    f = V % p
    gap = t.cover(near(V, p), .0035)
    end = np.zeros((N, N))
    tone = np.zeros((N, N))
    g1 = t.noise(.11, .0022)
    g2 = t.noise(.35, .006)
    for c in range(n):
        m = k == c
        a = t.rng.uniform(0, t.S)
        u = t.U[m]
        end[m] = t.cover(near(u - a, t.S), .0028)
        tone[m] = t.rng.normal(0, .030)
    g = .515 + tone + .020 * g1 + .016 * g2
    du = near(t.U, t.S)
    knot = np.zeros((N, N))
    for _ in range(14):
        a, c = t.rng.uniform(0, t.S), t.rng.integers(n)
        v = c * p + t.rng.uniform(.04, .10)
        r = np.hypot(near(t.U - a, t.S) / 2.2, near(V - v, t.S))
        knot = np.maximum(knot, np.clip((.011 - r) / .004, 0, 1))
    g -= .11 * knot
    cut = np.maximum(gap, end)
    g = g * (1 - cut) + .30 * cut
    h = .005 * (1 - cut) + .0004 * g1 + .0010 * np.sin(np.pi * f / p)
    return t, g, h, .5 - .1 * cut


MAKERS = [clapboard, wall_shingle, board_batten, brick, stone, stucco, concrete, block, metal_panel,
          roof_asphalt, roof_slate, roof_seam, roof_membrane, wood]


def byte(a):
    return np.clip(a * 255 + .5, 0, 255).astype(np.uint8)


def detail(t, g, h, smooth):
    soft = lambda a: (2 * a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 6
    h = soft(soft(h))
    du = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * t.px)
    dv = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * t.px)        # row 0 is the top, so v grows upwards
    L = np.sqrt(du * du + dv * dv + 1)
    return np.dstack((byte(g), byte(.5 - .5 * dv / L), byte(smooth), byte(.5 - .5 * du / L)))


def seam(a):
    """Step across the wrap divided by the 99th percentile step between neighbouring lines, per axis (rows, cols)."""
    a = a.astype(float)
    out = []
    for ax in (0, 1):
        b = np.moveaxis(a, ax, 0).reshape(N, -1)
        inner = np.abs(np.diff(b, axis=0)).mean(1)
        out.append(np.abs(b[0] - b[-1]).mean() / max(np.percentile(inner, 99), 1e-6))
    return out


if __name__ == '__main__':
    scale = {}
    worst = 0
    for f in MAKERS:
        name = f.__name__
        t, g, h, sm = f()
        g = np.clip(g - g.mean() + .5, 0, 1)
        d = detail(t, g, h, np.clip(sm, 0, 1))
        grey = byte(g)
        Image.fromarray(grey).save(f'{HERE}/{name}.png')
        Image.fromarray(d, 'RGBA').save(f'{HERE}/{name}_detail.png')
        scale[name] = t.S
        r = seam(grey) + seam(d)
        worst = max(worst, *r)
        print(f'{name:14s} S={t.S:<5} mean {grey.mean()/255:.3f} std {g.std():.3f} p1 {np.percentile(g,1):.2f} p99 {np.percentile(g,99):.2f}'
              f' | wrap/p99 step: grey rows {r[0]:.2f} cols {r[1]:.2f}, detail rows {r[2]:.2f} cols {r[3]:.2f}')
    json.dump(scale, open(f'{HERE}/scale.json', 'w'), indent=1)
    print(f'worst wrap ratio {worst:.2f}', 'ok' if worst <= 1.0 else 'CHECK')
