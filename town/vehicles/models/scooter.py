"""Motor scooter: step-through, small wheels, soft round body in two colours. Parks at the racks where the bicycles stand."""
from _moto import *
NAME = 'scooter'; COLORS = [('mint and cream', '#8fb8a6', '#e6e0cf'), ('red', '#a32c28', '#e6e0cf'), ('cream', '#ddd3b8', '#6b4a34'), ('black', '#1c1d20', '#a9adaf'), ('sky blue', '#7ea3bd', '#e9e7df')]
CLAIM = dict(like='a 50 to 125 cm3 motor scooter', length=(1.70, 1.95), width=(.66, .80), height=(1.05, 1.32), wheelbase=(1.22, 1.35), source='usual small scooters: 1.75 to 1.90 m long, 0.68 to 0.74 m wide, seat 0.76 to 0.79 m high, 1.25 to 1.33 m wheelbase')
B = dict(kind='scooter', wb=1.28, rf=.222, rr=.222, wf=.095, wr=.10, head=63, offset=.035, fork=.30, headtube=.14, lock=42, travel=.07, pivot=(0, -.27, .28), stand=(0, -.36, .20), stand_axis=(1, 0, 0), stand_lim=[0, 100], rider=(0, -.365, .775), pillion=((0, -.70, .79), (.12, -.93, .77), (.20, -.52, .315)), hand=(.305, .235, 1.00), foot=(.13, .06, .305), pose='upright', exhaust=[dict(point=[.18, -.86, .25], dir=[0, -1, .05])], lean=40, clear=.13, lid=((0, -.12, .74), (1, 0, 0), [-75, 0]),
    boxes=[('front', (-.20, .22, 0), (.20, .95, .82)), ('floor', (-.20, -.20, .12), (.20, .22, .32)), ('body', (-.22, -1.02, 0), (.22, -.12, .80)), ('bars', (-.38, .15, .80), (.38, .45, 1.10))])
T_ = ('carpaint', 'trim')
def build(V, lod, B, P):
    b, s, f, w, st, ld = (V.m(n, lod) for n in ('body', 'steer', 'fork_lower', 'swing', 'stand', 'lid')); F, R, hd, side, lo, hi = (P[k] for k in ('F', 'R', 'hd', 'side', 'lo', 'hi')); n = (10, 5, 3)[lod]; pv = v(*B['pivot'])
    wheel(V, 'wheel_f', F, B['rf'], B['wf'], .152, lod, rimc='#a9adaf', discs=(-1,), dr=.10, hub=.04, dx=.055); wheel(V, 'wheel_r', R, B['rr'], B['wr'], .152, lod, rimc='#a9adaf', discs=(), hub=.05); fork(V, lod, P, B, x=.070, r=.016, lowc='#a9adaf')
    # front mudguard, turns with the wheel
    r_ = B['rf'] + .022; pr = [(-.062, r_ - .055), (-.062, r_ - .02), (-.045, r_ + .002), (-.018, r_ + .010), (.018, r_ + .010), (.045, r_ + .002), (.062, r_ - .02), (.062, r_ - .055)] if lod == 0 else [(-.06, r_ - .04), (0, r_ + .01), (.06, r_ - .04)]; k = (18, 6, 2)[lod]; turned(s, F, pr, k, *P_, inside=(0, 0), arc=(212, 346)); turned(s, F, [(x * .97, q - .003) for x, q in pr], k, 'plastic', DARK, inside=(0, 9), arc=(212, 346)) if lod < 2 else None
    # leg shield: one curved plate from the floor to the bars, with thickness
    rows = [(.20, .235, .30, .0), (.215, .275, .36, .015), (.235, .40, .42, .03), (.255, .55, .43, .035), (.27, .70, .40, .035), (.265, .82, .30, .025), (.255, .885, .17, .01)]
    rows = curve(np.array(rows), 3) if lod == 0 else (rows[::2] if lod == 1 else rows[::3]); C = (13, 7, 4)[lod]; Fo, Ba = [], []
    for y, z, w_, c in rows: t = np.linspace(-1, 1, C); Fo.append([v(w_ / 2 * q, y + .05 + .11 * (1 - abs(q) ** 2.2) - .02 * abs(q), z) for q in t]); Ba.append([v(w_ / 2 * q, y + .022 + .02 * (1 - abs(q) ** 2.2) - .02 * abs(q), z) for q in t])
    quads(b, Fo, *P_, close=False, inside=v(0, -2, .6)); quads(b, Ba, 'plastic', '#3a3c3e' if lod else '#46484a', close=False, inside=v(0, 3, .6))
    ring = lambda A: [q for q in A[0]] + [r[-1] for r in A[1:]] + [q for q in A[-1][::-1][1:]] + [r[0] for r in A[::-1][1:-1]]; quads(b, [ring(Fo), ring(Ba)], *T_, inside=v(0, .25, .55), smooth=False) if lod < 2 else None
    # head tube cover and small box inside the shield
    if lod < 2: skin(b, [(.27, .56, .30, .34), (.20, .56, .26, .30), (.185, .56, .22, .26)], 'plastic', '#3a3c3e', lod, 14, 5, 1)
    if lod == 0: rbox(b, -.09, .09, .176, .186, .52, .66, .02, 'plastic', '#2b2d2f', along='y'); turned(b, v(.0, .186, .485), [(0, .013), (-.006, .013), (-.007, .004)], 10, 'metal', ALU, axis=Y, inside=(9, 0)); pipe(b, curve([v(-.02, .19, .70), v(-.02, .165, .70), v(-.02, .155, .685), v(-.02, .17, .67)], 3), .004, 6, 'chrome', '#b9bdbf')
    # nose over the fork
    N_ = [(.42, .215, .385, .60), (.50, .205, .375, .585), (.62, .175, .355, .505), (.74, .14, .345, .455), (.83, .10, .33, .415)]; N_ = curve(np.array(N_), 2) if lod == 0 else N_[::(2 if lod == 1 else 4)]; loft(b, [[v(w_ / 2 * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), (y0 + y1) / 2 + (y1 - y0) / 2 * math.copysign(abs(math.sin(a)) ** .8, math.sin(a)), z) for a in [2 * math.pi * (i + .5) / (16, 8, 4)[lod] for i in range((16, 8, 4)[lod])]] for z, w_, y0, y1 in N_], *P_) if lod < 2 else None
    # floor
    skin(b, [(.33, .30, .24, .10), (.24, .265, .30, .075), (.0, .262, .36, .07), (-.17, .262, .36, .075), (-.24, .28, .33, .11)], *P_, lod, 16, 5, 2)
    if lod < 2:
        b.box(-.15, .15, -.17, .19, .2975, .3005, 'rubber', '#1b1c1e', 'd')
        if lod == 0: [b.box(-.14 + i * .04, -.12 + i * .04, -.155, .175, .3005, .3045, 'rubber', '#2a2b2d', 'd') for i in range(8)]
    # body: soft drop from under the seat to the tail, wide at the bottom, open over the wheel
    rows = [(-.14, .29, .30, .72), (-.19, .285, .36, .725), (-.32, .31, .40, .725), (-.46, .37, .415, .725), (-.62, .43, .42, .725), (-.80, .485, .40, .72), (-.93, .53, .33, .71), (-1.00, .57, .23, .70), (-1.02, .60, .12, .685)]
    A = curve(np.array(rows), 3) if lod == 0 else np.array(rows)[::2] if lod == 1 else np.array(rows)[[0, 4, 8]]; m_ = (9, 5, 3)[lod]; Rr, Rl = [], []
    for y, zb, W, zt in A: q = np.linspace(0, 1, m_); H = zt - zb; X_ = [W / 2 * (.88 + .12 * math.sin(math.pi * min(1, t * 1.25))) * (1 - .42 * max(0, t - .45) ** 1.6 / .55 ** 1.6) for t in q]; Rr.append([v(x, y, zb + H * t) for x, t in zip(X_, q)]); Rl.append([v(-x, y, zb + H * t) for x, t in zip(X_, q)])
    for Q in (Rr, Rl): quads(b, Q, *P_, close=False, inside=v(0, -.6, .5))
    quads(b, [[a, c] for a, c in zip([r[-1] for r in Rr], [r[-1] for r in Rl])], 'plastic', '#26282a', close=False, inside=v(0, -.6, 0)); f0 = [q for q in Rr[0]] + [q for q in Rl[0][::-1]]; face(b, f0, Y, *P_); f1 = [q for q in Rr[-1]] + [q for q in Rl[-1][::-1]]; face(b, f1, -Y, *P_)
    if lod == 0:
        for Q in (Rr, Rl): sx = 1 if Q is Rr else -1; strip = [[r[0] + X * sx * .003 - Z * .006, r[0] + X * sx * .006 + Z * .004, r[0] + X * sx * .003 + Z * .014] for r in Q]; quads(b, strip, *T_, close=False, inside=v(0, -.6, .5)); inn = [[r[0] - X * sx * .01 + Z * .0, r[0] - X * sx * .012 + Z * .12] for r in Q]; quads(b, inn, 'plastic', DARK, close=False, inside=v(sx * 9, -.6, .5))
        for sx in (1, -1): [face(b, [v(sx * .2105, -.52 - i * .03 + a, .52 + h) for a, h in ((-.007, -.03), (.007, -.03), (-.004, .03), (-.018, .03))], X * sx, 'plastic', '#141516') for i in range(6)]
    # seat on its lid
    skin(ld, [(-.105, .735, .17, .04), (-.15, .742, .24, .065), (-.28, .742, .295, .075), (-.42, .742, .315, .075), (-.56, .752, .305, .085), (-.72, .756, .27, .085), (-.86, .752, .20, .075), (-.90, .75, .13, .045)], 'fabric', '#2a2624', lod, 16, 3.2, 2)
    if lod == 0: skin(ld, [(-.12, .717, .19, .012), (-.28, .706, .30, .012), (-.56, .711, .31, .012), (-.86, .715, .20, .012)], *T_, 0, 14, 4, 2)
    if lod < 2: L = [v(.10, -.82, .74), v(.12, -.90, .765), v(.07, -.985, .775), v(-.07, -.985, .775), v(-.12, -.90, .765), v(-.10, -.82, .74)]; pipe(b, curve(L, 3) if lod == 0 else L, .010, (8, 4)[lod], 'chrome', '#b9bdbf')
    # head on the bars: lamp, clock, bars
    c = hi + hd * .05; skin(s, [(.415, .985, .15, .13), (.39, .985, .195, .165), (.32, .985, .21, .165), (.24, .985, .19, .12), (.20, .98, .12, .07)], *P_, lod, 18, 2.6, 2); lamp(V, s, 'steer', 'head', v(0, .425, .985), (0, 1, -.02), .066, lod, bucket=P_, depth=.05)
    if lod < 2: rod(s, hi - hd * .02, v(0, .33, .93), .024, n, 'metal', '#5c6064')
    if lod == 0: o = unit(v(0, -.55, 1)); q = v(0, .245, 1.052); turned(s, q, [(-.03, .05), (.006, .047), (.008, .042), (.002, .040)], 22, 'chrome', '#b9bdbf', axis=o, inside=(-.02, .02)); disc(s, q + o * .0025, .041, o, 20, 'paint', '#ece8da'); u_ = np.cross(X, o) * -1; u_ = u_ if u_[2] > 0 else -u_; [face(s, [q + o * .0035 + (X * math.sin(t) + u_ * math.cos(t)) * r0 + (X * math.cos(t) - u_ * math.sin(t)) * h for r0, h in ((.030, -.001), (.037, -.001), (.037, .001), (.030, .001))], o, 'paint', '#26282a') for t in np.linspace(-2.2, 2.2, 9)]; t = -2.2; face(s, [q + o * .004 + (X * math.sin(t) + u_ * math.cos(t)) * r0 + (X * math.cos(t) - u_ * math.sin(t)) * h for r0, h in ((-.006, -.0014), (.030, -.0005), (.030, .0005), (-.006, .0014))], o, 'paint', '#b8322a')
    bars(V, lod, B, (0, .285, .995), (.355, .22, 1.00), (-.005, .0), .035, color='#a9adaf', gripc='#2a2624', ml=.18)
    # lamps on the body
    for e in (1, -1):
        for y, z, x, o in ((.345, .66, .135, (e * .5, 1, 0)), (-.945, .635, .135, (e * .6, -1, 0))):
            if lod < 2: lamp(V, b, 'body', 'turn', v(e * x, y, z), o, .030, lod, depth=.03, ring='chrome', lens=False)
    if lod == 0: skin(b, [(-1.00, .655, .13, .07), (-1.035, .655, .125, .072), (-1.05, .655, .10, .05)], 'lamp', LAMP['tail'], 0, 14, 3.4, 1); V.lamps += [dict(kind=k_, point=[0, -1.05, .655], dir=[0, -1, 0], part='body') for k_ in ('tail', 'brake')]
    else: b.box(-.06, .06, -1.045, -1.0, .62, .69, 'lamp', LAMP['tail'], 'b' if lod == 1 else 'udlrb')
    if lod < 2:
        L = [v(0, -.99, .56), v(0, -1.02, .47), v(0, -1.05, .36)]; loft(b, [[q + X * a + Y * h for a, h in ((-.07, 0), (.07, 0), (.06, .012), (-.06, .012))] for q in L], 'plastic', '#1b1c1e', smooth=False); plate(V, b, (0, -1.045, .455), (0, -.96, .22), lod, '00-M2')
    # engine and swing arm on the left, one shock
    if lod < 2:
        skin(w, [(-.24, .265, .16, .13), (-.34, .245, .20, .17), (-.42, .24, .17, .15)], 'metal', '#7f8386', lod, 14, 4, 1); skin(w, [(-.27, .255, .055, .15), (-.40, .25, .075, .19), (-.62, .235, .075, .17), (-.70, .23, .065, .13), (-.73, .23, .04, .08)], 'metal', '#8f9396', lod, 16, 3.4, 2, x=-.115); rod(w, R - X * .11, R + X * .075, .013, n, 'metal', STEEL)
        if lod == 0: [rod(w, v(-.152, y, z), v(-.158, y, z), .006, 6, 'metal', '#3c3f42') for y, z in ((-.36, .325), (-.50, .325), (-.64, .30), (-.36, .175), (-.50, .165), (-.64, .165))]; fins(w, v(.03, -.23, .27), v(0, 1, .12), .13, .14, 6, .016, lod)
        spring(b, v(-.115, -.70, .30), v(-.115, -.66, .56), .026, .005, 6, lod); a = [v(.05, -.20, .22), v(.10, -.24, .165), v(.13, -.40, .16), v(.135, -.52, .19)]; pipe(w, curve(a, 3) if lod == 0 else a, .014, n, 'metal', '#5a4a40'); muffler(w, v(.135, -.48, .185), v(.15, -.86, .255), .047, lod, 'metal', '#2b2d2f')
        if lod == 0: skin(w, [(-.56, .275, .02, .05), (-.60, .278, .02, .07), (-.78, .30, .02, .07), (-.81, .305, .02, .05)], 'chrome', '#b9bdbf', 0, 8, 4, 1, x=.193)
        for e in (1, -1): rod(st, v(e * .06, -.36, .20), v(e * .11, -.55, .125), .010, (7, 3)[lod], 'metal', '#1b1c1e')
        rod(st, v(-.06, -.36, .20), v(.06, -.36, .20), .010, (7, 3)[lod], 'metal', '#1b1c1e')
        G = B['rr'] + .03; turned(b, R + Z * .0, [(-.075, G), (.075, G)], (12, 5)[lod], 'plastic', DARK, inside=(0, 9), arc=(195, 350))
    else: rod(w, pv, R - X * .10, .06, 3, 'metal', '#7f8386')
def vehicle(): return make(NAME, __doc__.strip(), B, build, ('steer', 'fork_lower', 'wheel_f', 'swing', 'wheel_r', 'stand', 'lid'))
