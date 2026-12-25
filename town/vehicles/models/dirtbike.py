"""Dirt bike: tall, thin, long springs, knobbly tyres. Lives on the power-line trails and behind the farms."""
from _moto import *
NAME = 'dirtbike'; COLORS = [('yellow', '#d8b21e', '#26282a'), ('red', '#b52a24', '#eceae4'), ('blue', '#23508f', '#eceae4'), ('green', '#3f8a35', '#1c1d1f'), ('white, old', '#d5d3c8', '#4a5a6a')]
CLAIM = dict(like='a 250 cm3 off-road motorcycle with lamps', length=(2.05, 2.25), width=(.78, .92), height=(1.15, 1.45), wheelbase=(1.40, 1.52), source='usual 250 enduro machines: 2.1 to 2.2 m long, 0.80 to 0.84 m wide, 1.2 to 1.28 m high at the bars (mirrors stand 0.15 to 0.2 m higher), seat 0.89 to 0.95 m, 1.42 to 1.48 m wheelbase')
B = dict(wb=1.46, rf=.347, rr=.335, wf=.085, wr=.12, head=62.5, offset=.04, fork=.62, headtube=.19, lock=44, travel=.27, pivot=(0, -.20, .43), stand=(-.10, -.10, .38), stand_axis=(1, 0, 0), stand_lim=[0, 100], rider=(0, -.20, .915), hand=(.345, .235, 1.205), foot=(.21, -.10, .375), exhaust=[dict(point=[.15, -.80, .76], dir=[0, -1, .15])], lean=48, clear=.32, parked=14,
    boxes=[('front', (-.12, .40, 0), (.12, 1.2, .80)), ('middle', (-.22, -.40, .30), (.22, .40, 1.0)), ('rear', (-.15, -1.15, 0), (.15, -.40, .98)), ('bars', (-.43, .15, .95), (.43, .50, 1.25))])
T_ = ('carpaint', 'trim')
def slab(m, L, w, slot, color, up=X):
    """Flat curved plate through the pairs of edge points L, w thick."""
    A = [p for p, _ in L]; C = [q for _, q in L]; o = [np.asarray(up, float) * w / 2] * len(L); quads(m, [[a + d for a, d in zip(A, o)], [c + d for c, d in zip(C, o)], [c - d for c, d in zip(C, o)], [a - d for a, d in zip(A, o)], [a + d for a, d in zip(A, o)]], slot, color, close=False, smooth=False, inside=np.mean(A + C, 0)); [face(m, [a + o[0], c + o[0], c - o[0], a - o[0]], np.asarray(a) + c - L[k][0] - L[k][1], slot, color) for a, c, k in ((A[0], C[0], 1), (A[-1], C[-1], -2))]
def build(V, lod, B, P):
    b, s, f, w, st = (V.m(n, lod) for n in ('body', 'steer', 'fork_lower', 'swing', 'stand')); F, R, hd, side, lo, hi = (P[k] for k in ('F', 'R', 'hd', 'side', 'lo', 'hi')); n = (8, 5, 3)[lod]; pv = v(*B['pivot']); fr = ('metal', '#c9ccca')
    wheel(V, 'wheel_f', F, B['rf'], B['wf'], .272, lod, 'wire', '#9da1a3', discs=(-1,), dr=.12, knobs=True, hub=.03, dx=.055); wheel(V, 'wheel_r', R, B['rr'], B['wr'], .235, lod, 'wire', '#9da1a3', discs=(1,), dr=.11, knobs=True, hub=.036); fork(V, lod, P, B, x=.085, r=.0195, gaiter=True, lowc='#a9adaf')
    T = lambda pts, r, q=2: pipe(b, curve(pts, q) if lod == 0 and len(pts) > 2 else pts, r, n, *fr, caps=False)
    if lod < 2:
        rod(b, lo - hd * .012, hi + hd * .008, .033, (14, 6)[lod], *fr); T([hi - hd * .05, v(0, .16, .87), v(0, -.10, .80)], .024); T([lo + hd * .03, v(0, .30, .58), v(0, .235, .40)], .021)
        for e in (1, -1): T([v(e * .02, .245, .43), v(e * .09, .19, .355), v(e * .10, -.08, .345), v(e * .10, -.20, .40), v(e * .09, -.19, .60), v(e * .05, -.12, .80)], .0145); T([v(e * .06, -.08, .80), v(e * .08, -.40, .845), v(e * .06, -.72, .885)], .0115); T([v(e * .095, -.20, .55), v(e * .075, -.50, .85)], .010)
    # one cylinder
    e0, d = v(0, .095, .53), unit(v(0, .12, 1)); u = unit(np.cross(X, d)); u = u if u[1] > 0 else -u; skin(b, [(-.18, .44, .15, .14), (-.13, .45, .20, .19), (.02, .44, .23, .21), (.14, .44, .21, .18), (.19, .44, .15, .12)], 'metal', '#6f7375', lod, 14, 4, 1)
    if lod < 2:
        fins(b, e0, d, .17, .18, 7, .019, lod, '#7f8386', '#5c6064', grow=.08); q = e0 + d * .132; loft(b, [[q + X * a + u * c + d * h for a, c in ((-.075, -.075), (-.075, .075), (.075, .075), (.075, -.075))] for h in (0, .075)], 'metal', '#8f9396', smooth=False)
        for e in (1, -1): turned(b, v(0, .06, .43), [(e * .10, .10), (e * .135, .096), (e * .148, .08), (e * .15, 0)], (22, 8)[lod], 'metal', '#a08a4a' if e > 0 and lod == 0 else '#8f9396', inside=(0, 0))
        if lod == 0: [rod(b, v(e * .13, .06 + .086 * math.cos(t), .43 + .086 * math.sin(t)), v(e * .142, .06 + .086 * math.cos(t), .43 + .086 * math.sin(t)), .005, 6, 'metal', '#3c3f42') for t in np.arange(7) * 2 * math.pi / 7 for e in (1, -1)]; rod(b, q - u * .07 + d * .03, q - u * .17 + d * .035, .024, 9, 'metal', '#5c6064')
        skin(b, [(-.08, .69, .13, .15), (-.18, .70, .15, .17), (-.27, .72, .13, .12)], 'plastic', '#17181a', lod, 10, 5, 1)
    # exhaust: out in front, round on the right, up under the seat
    L = [v(.03, .20, .72), v(.05, .27, .69), v(.10, .24, .60), v(.135, .10, .575), v(.14, -.08, .62), v(.13, -.28, .71)]; pipe(b, curve(L, 3) if lod == 0 else L[::(2, 1, 2)[lod]] if lod == 1 else [L[0], L[2], L[5]], .018, (10, 5, 3)[lod], 'metal', '#7b6450', caps=False); muffler(b, v(.13, -.26, .70), v(.15, -.78, .755), .050, lod, 'metal', '#a9adaf')
    if lod == 0: slab(b, [(v(.150, .16, .60), v(.150, .15, .56)), (v(.163, .0, .63), v(.163, .0, .575)), (v(.160, -.16, .69), v(.160, -.16, .635))], .003, 'metal', '#5c6064')
    # tank, shrouds, seat, side plates, rear mudguard
    skin(b, [(.36, .90, .10, .09), (.31, .90, .19, .19), (.20, .90, .235, .22), (.06, .885, .205, .17), (-.03, .87, .15, .11), (-.06, .865, .10, .07)], *P_, lod, 18, 3.2, 2)
    skin(b, [(.12, .955, .11, .03), (.06, .945, .15, .055), (-.05, .912, .19, .075), (-.20, .888, .215, .07), (-.40, .895, .205, .07), (-.62, .915, .175, .065), (-.74, .925, .12, .04)], 'fabric', '#1d1e20', lod, 14, 3.6, 2)
    if lod == 0: turned(b, v(0, .20, 1.008), [(0, .032), (.014, .032), (.018, .026), (.018, 0)], 14, 'plastic', '#17181a', axis=Z, inside=(0, 0))
    for e in (1, -1):
        N = unit(v(e, .15, .1))
        if lod < 2: slab(b, [(v(e * .100, .08, .93), v(e * .095, .10, .76)), (v(e * .15, .25, .96), v(e * .15, .24, .67)), (v(e * .165, .37, .94), v(e * .16, .36, .70)), (v(e * .16, .43, .90), v(e * .155, .42, .76))], .005, *P_, up=N); slab(b, [(v(e * .105, -.16, .85), v(e * .125, -.18, .60)), (v(e * .118, -.34, .87), v(e * .135, -.32, .64)), (v(e * .10, -.58, .90), v(e * .11, -.50, .80))], .005, *T_, up=N)
        if lod == 0: slab(b, [(v(e * .1555, .27, .87), v(e * .1555, .27, .83)), (v(e * .1665, .37, .87), v(e * .1665, .37, .83))], .004, *T_, up=N); rbox(b, *sorted((e * .080, e * .112)), .215, .34, .68, .90, .01, 'metal', '#3c3f42', along='z')
    G = [v(0, -.50, .855), v(0, -.72, .90), v(0, -.95, .955), v(0, -1.10, .965)]; G = curve(G, 3) if lod == 0 else G if lod == 1 else G[::3]
    wd = np.interp([q[1] for q in G], [-1.1, -.95, -.5], [.10, .155, .16]); loft(b, [[q + X * a * w_ / 2 + Z * h for a, h in (((-1, -.03), (-.75, -.004), (0, .006), (.75, -.004), (1, -.03), (.72, -.012), (0, -.002), (-.72, -.012)) if lod < 2 else ((-1, 0), (1, 0), (0, -.02)))] for q, w_ in zip(G, wd)], *P_)
    if lod == 0: skin(b, [(-1.0, .925, .09, .05), (-1.05, .925, .085, .05), (-1.065, .925, .06, .035)], 'lamp', LAMP['tail'], 0, 12, 4, 1); V.lamps += [dict(kind=k_, point=[0, -1.065, .925], dir=[0, -1, 0], part='body') for k_ in ('tail', 'brake')]
    elif lod == 1: b.box(-.045, .045, -1.06, -1.0, .90, .95, 'lamp', LAMP['tail'])
    if lod < 2: signals(V, b, 'body', (.05, -.90, .90), (0, -1, 0), lod, .05, .022); loft(b, [[q + X * a + Y * h for a, h in ((-.06, 0), (.06, 0), (.05, .008), (-.05, .008))] for q in (v(0, -1.0, .91), v(0, -1.03, .84), v(0, -1.05, .75))], 'plastic', '#17181a', smooth=False); plate(V, b, (0, -1.045, .815), (0, -.96, .25), lod, '00-M3')
    # front mudguard under the yoke, number plate with a lamp
    G = [v(0, 1.13, .755), v(0, 1.00, .80), v(0, .78, .815), v(0, .55, .765), v(0, .40, .69)]; G = curve(G, 3) if lod == 0 else G[::(2, 2, 4)[lod]]; wd = np.interp([q[1] for q in G], [.40, .55, .95, 1.13], [.10, .13, .135, .07]); loft(s, [[q + X * a * w_ / 2 + Z * h for a, h in (((-1, -.03), (-.75, -.004), (0, .01), (.75, -.004), (1, -.03), (.72, -.012), (0, .002), (-.72, -.012)) if lod < 2 else ((-1, 0), (1, 0), (0, -.02)))] for q, w_ in zip(G, wd)], *P_)
    lp = [(-.10, 1.09), (-.115, 1.0), (-.10, .86), (-.06, .80), (.06, .80), (.10, .86), (.115, 1.0), (.10, 1.09)]; hy = lambda z: .555 - .32 * (z - .80); loft(s, [[v(x * k_, hy(z) + o, .945 + (z - .945) * k_) for x, z in lp] for k_, o in (((1, -.05), (1, 0), (.90, .022)) if lod == 0 else ((1, -.04), (.95, .02)))], *T_, smooth=False); lamp(V, s, 'steer', 'head', v(0, hy(.93) + .034, .93), (0, 1, -.03), .062, lod, bucket=T_, depth=.05)
    if lod < 2: signals(V, s, 'steer', (.09, .50, .93), (0, 1, 0), lod, .055, .022)
    c = (0, .325, 1.10); bars(V, lod, B, c, (.405, .22, 1.205), (-.01, .085), .045, color='#a9adaf', ml=.14, r=.013)
    if lod == 0: rod(s, v(-.10, .318, 1.165), v(.10, .318, 1.165), .016, 10, 'fabric', '#26282a'); [rod(s, v(e * .035, .325, 1.045), v(e * .035, .325, 1.10), .013, 8, 'metal', ALU) for e in (1, -1)]; rbox(s, -.05, .05, .36, .40, 1.07, 1.12, .01, 'plastic', '#17181a', along='x'); caliper(f, F, .10, -1, .055, 0, 160); pipe(s, curve([v(.18, .30, 1.19), v(.10, .50, 1.13), v(-.05, .54, .92), v(-.10, .60, .60)], 4), .004, 5, 'rubber', '#101112'); [rbox(s, *sorted((e * .30, e * .42)), .275, .285, 1.17, 1.24, .02, 'plastic', '#26282a', along='y') for e in (1, -1)]
    # swing arm, single shock, chain, pegs, bash plate
    for e in (1, -1):
        q = R + X * e * .085; a = pv + X * e * .075
        if lod < 2: loft(w, [[a + v(i * .012, 0, j * .03) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))], [q + v(i * .012, -.04, j * .02) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]], 'metal', '#a9adaf', smooth=False); rod(w, R + X * e * .06, R + X * e * .104, .013, n, 'metal', STEEL); rod(b, v(e * .09, -.10, .365), v(e * .235, -.10, .365), .012, (7, 4)[lod], 'metal', '#5c6064')
        elif e == 1: rod(w, pv, R, .045, 3, 'metal', '#a9adaf')
    if lod < 2: rod(w, pv - X * .09, pv + X * .09, .024, n, 'metal', '#a9adaf'); spring(b, v(0, -.235, .47), v(0, -.20, .77), .034, .007, 6, lod, '#c99a2a'); caliper(w, R, .092, 1, .072, lod, 60)
    chain(V, lod, B, pv + v(0, .085, .0), R, .026, .105, -.070)
    if lod == 0: rbox(b, -.09, .09, -.10, .20, .322, .334, .005, 'metal', '#8d9193', along='x'); pipe(b, curve([v(.155, .02, .40), v(.175, .10, .47), v(.185, .16, .56)], 3), .008, 6, 'metal', ALU); rod(b, v(-.15, -.02, .385), v(-.16, .09, .39), .006, 6, 'metal', ALU); rod(b, v(-.16, .09, .39), v(-.21, .09, .39), .008, 7, 'rubber', '#17181a')
    if lod < 2: a = v(-.10, -.10, .38); pipe(st, [a, v(-.13, -.46, .33)], .010, (7, 4)[lod], 'metal', '#1b1c1e'); st.box(-.155, -.11, -.49, -.45, .32, .33, 'metal', '#1b1c1e') if lod == 0 else None
def vehicle(): return make(NAME, __doc__.strip(), B, build)
