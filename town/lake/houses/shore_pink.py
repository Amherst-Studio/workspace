"""Pale pink house, after the description in LAKE.md: two storeys, nearly square, red hipped roof with an aerial, many windows to the lake, glass-sided deck over a dark screened store."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shore import *
NAME = 'shore_pink'; SCHEME = 1; W, L = 4.8, 9.2; RING = [(-W, 0), (W, 0), (W, L), (-W, L)]
PINK, WHITE, RED, BLOCK = '#ecdad2', '#f3f1ea', '#8e3a30', '#b3aea3'; F0, F1, EAVE = 1.25, 4.05, 6.6
def build(b, lod, m, P):
    k = K(NAME); near = lod == 0; r = roof(m, RING, 'hip', EAVE, 27, .5, 'roof_asphalt', RED, 'clapboard', PINK, trim=WHITE, lod=lod); rz = r['ridge_z']; A = [(Wall('s', 0, 0), W), (Wall('e', W, L / 2), L / 2), (Wall('n', 0, L), W), (Wall('w', -W, L / 2), L / 2)]; s, e, n, w = (a[0] for a in A)
    BOT = k.low(-W, W, 0, L)
    for q, h in A:
        q.quad(m, -h, h, F0 - .16, EAVE, 'clapboard', PINK); q.quad(m, -h, h, BOT, F0 - .16, 'block', BLOCK)
        if near: trim_board(m, q, -h, h, F0 - .2, F0 - .02, WHITE, .03); trim_board(m, q, -h + .14, h - .14, EAVE - .24, EAVE - .03, WHITE); [trim_board(m, q, a, a + .14, F0 - .02, EAVE - .03, WHITE) for a in (-h, h - .14)]
    # to the lake: wide windows and a glass door below, a full row above
    s.piece(m, P, lod, 'door_patio', -.1, F0, 1.8, 2.03, 1.15, 1.08); [s.piece(m, P, lod, 'win_dh_pair', x, F0 + .55, 1.8, 1.42, 1.06, 1.15) for x in (-3.2, 3.0)]; [s.piece(m, P, lod, 'win_dh_pair', x, F1 + .55, 1.8, 1.42, 1.0, 1.14) for x in (-3.5, -1.17, 1.17, 3.5)]
    # small roof between the floors
    z1, z0, d = F1 + .16, F1 - .2, 1.0; T = [(-W - .1, 0, z1), (-W - .1, -d, z0), (W + .1, -d, z0), (W + .1, 0, z1)]; m.poly(T, 'roof_asphalt', RED); m.poly([(x, y, z - .11) for x, y, z in T][::-1], 'paint', WHITE); [m.poly([(*p[:2], p[2] - .11), (*q[:2], q[2] - .11), q, p], 'paint', WHITE) for p, q in zip(T, T[1:])]
    if near: [bar(m, (x, -.03, z0 - .62), (x, -.88, z0 - .1), .07, .09, WHITE, 'paint') for x in (-W + .1, -1.45, 1.35, W - .1)]
    for q in (e, w):
        for z in (F0 + .75, F1 + .62):
            for t in (-3., 0, 3.): (q.piece(m, P, lod, 'win_dh_1x1', t, z, .92, 1.42) if not (q is w and t == 0 and z < 3) else None)
    n.piece(m, P, lod, 'door_half_glass', BOT, F0, .95, 2.05); [n.piece(m, P, lod, 'win_dh_1x1', t, z, .92, 1.42) for t, z in ((1.6, F0 + .75), (-3.2, F1 + .62), (0, F1 + .62), (3.2, F1 + .62))]
    slab(m, .8, 2.2, L + .02, L + 1.3, F0 - .16, F0 - .02, 'wood', '#a39885', True)
    # deck with glass sides, dark screens under it, low stone wall
    z = F0 - .05; dy = -3.2; wd = '#a39885'; slab(m, -W, W, dy, -.02, z - .06, z, 'wood', wd, True); lo = k.low(-W, W, dy, dy)
    for a, c in (((-W + .1, dy + .12), (W - .1, dy + .12)), ((W - .1, dy + .12), (W - .1, -.02)), ((-W + .1, -.02), (-W + .1, dy + .12))): m.poly([(*a, lo), (*c, lo), (*c, z - .1), (*a, z - .1)], 'wood', '#24282a')
    if near:
        for x in [-W + .08 + i * (2 * W - .16) / 5 for i in range(6)]: k.post(m, x, dy + .07, lo, z - .066, .13, 'wood', wd)
        bar(m, (-W, dy, z - .16), (W, dy, z - .16), .05, .2, WHITE, 'paint'); [bar(m, (x, -.02, z - .16), (x, dy, z - .16), .05, .2, WHITE, 'paint') for x in (-W, W)]
        for p, q in (((-W, -.03), (-W, dy)), ((-W, dy), (W - 1.5, dy)), ((W, dy), (W, -.03))): k.rail(m, p, q, z, 'glass', '#e8e6df')
        k.stair(m, W - .75, dy - .03, (0, -1), z, 1.2, wd); k.stair(m, 1.5, L + 1.33, (0, 1), z, 1.2, wd, False)
        an = '#7c8286'; bar(m, (.6, 5, rz - .5), (.6, 5, rz + 1.9), .04, .04, an, 'metal'); bar(m, (-.1, 5, rz + 1.7), (1.3, 5, rz + 1.7), .025, .025, an, 'metal'); [bar(m, (x, 5 - l, rz + 1.73), (x, 5 + l, rz + 1.73), .015, .015, an, 'metal') for x, l in ((-.05, .22), (.2, .28), (.45, .34), (.75, .4), (1.02, .46), (1.25, .52))]
    else: [m.poly([(*c, z + .1), (*d_, z + .1), (*d_, z + .95), (*c, z + .95)], 'glass', '#a9bcc0') for p, q in (((-W, 0), (-W, dy)), ((-W, dy), (W - 1.5, dy)), ((W, dy), (W, 0))) for c, d_ in ((p, q), (q, p))]
    import random; R = random.Random(4); x = -W - 1.2
    while x < W - 2.2:                                                                                   # wall of field stones before the deck
        l = R.uniform(.45, .8) if near else 3.; h = R.uniform(.42, .56); g = k.g(x, dy - 1.4); c = R.choice(['#8f8b82', '#a19b8e', '#7d7a74', '#98907f']); slab(m, x, min(x + l - .015, W - 2.2), dy - 1.6 - R.uniform(0, .08), dy - 1.15 + R.uniform(0, .06), g - .4, g + h, 'stone', c); x += l
