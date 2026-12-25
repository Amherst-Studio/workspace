"""Street motorcycle: an upright twin of the 1990s with cast wheels, one round lamp and a long seat. Goes to work all year but January."""
from _moto import *
NAME = 'motorcycle'; COLORS = [('dark blue', '#1f3458', '#c9ccca'), ('black', '#18191b', '#8e9294'), ('burgundy', '#5c1a20', '#c9b98a'), ('silver', '#9a9ea1', '#2c2e31'), ('green', '#23412f', '#c9b98a')]
CLAIM = dict(like='a middle-weight standard motorcycle, 500 to 750 cm3 twin', length=(2.05, 2.25), width=(.72, .90), height=(1.05, 1.30), wheelbase=(1.40, 1.50), source='usual standards of the 1990s: 2.1 to 2.2 m long, 0.75 to 0.80 m wide, seat 0.78 to 0.80 m high, 1.43 to 1.47 m wheelbase')
B = dict(wb=1.45, rf=.315, rr=.318, wf=.115, wr=.145, head=63.5, offset=.045, fork=.50, headtube=.17, lock=38, travel=.12, pivot=(0, -.235, .375), stand=(-.13, -.10, .27), stand_axis=(1, 0, 0), stand_lim=[0, 95], rider=(0, -.23, .79), pillion=((0, -.56, .835), (.13, -.72, .80), (.25, -.42, .43)), hand=(.325, .285, 1.035), foot=(.25, -.10, .335), exhaust=[dict(point=[s * .20, -.93, .40], dir=[0, -1, .1]) for s in (1, -1)], lean=44, clear=.16,
    boxes=[('front', (-.14, .42, 0), (.14, 1.2, .72)), ('middle', (-.26, -.45, .15), (.26, .50, .98)), ('rear', (-.22, -1.2, 0), (.22, -.45, .90)), ('bars', (-.42, .18, .90), (.42, .52, 1.12))])
TANK = [(.405, .885, .11, .09), (.37, .885, .21, .16), (.27, .885, .295, .215), (.13, .88, .315, .225), (.0, .855, .255, .185), (-.075, .835, .18, .12), (-.10, .825, .12, .07)]
def build(V, lod, B, P):
    b, s, f, w, st = (V.m(n, lod) for n in ('body', 'steer', 'fork_lower', 'swing', 'stand')); F, R, hd, side, lo, hi = (P[k] for k in ('F', 'R', 'hd', 'side', 'lo', 'hi')); n = (8, 5, 3)[lod]; pv = v(*B['pivot']); fr = ('metal', '#1b1c1e')
    wheel(V, 'wheel_f', F, B['rf'], B['wf'], .232, lod, rimc='#2b2e31', dr=.15); wheel(V, 'wheel_r', R, B['rr'], B['wr'], .230, lod, rimc='#2b2e31', discs=(1,), dr=.13); fork(V, lod, P, B, x=.098)
    # frame
    T = lambda pts, r, q=2: pipe(b, curve(pts, q) if lod == 0 and len(pts) > 2 else pts, r, n, *fr, caps=False)
    if lod < 2:
        rod(b, lo - hd * .012, hi + hd * .008, .034, (14, 6)[lod], *fr); T([hi - hd * .05, v(0, .20, .80), v(0, -.10, .745)], .026)
        for e in (1, -1): T([lo + v(e * .02, -.02, .03), v(e * .10, .33, .52), v(e * .12, .28, .26), v(e * .125, .18, .20), v(e * .125, -.12, .20), v(e * .125, -.225, .30), v(e * .12, -.24, .46), v(e * .10, -.19, .73)], .0165); T([v(e * .10, .02, .745), v(e * .12, -.30, .735), v(e * .10, -.74, .775)], .0125); T([v(e * .12, -.235, .45), v(e * .115, -.50, .748)], .011)
    # engine: crankcase, two finned cylinders leaning forward, head and cover, side covers
    e0, d = v(0, .085, .44), unit(v(0, .22, 1)); skin(b, [(-.215, .36, .20, .16), (-.18, .365, .25, .22), (-.02, .35, .29, .26), (.12, .345, .30, .24), (.22, .34, .24, .18)], 'metal', '#7f8386', lod, 14, 4.5, 1)
    if lod < 2:
        fins(b, e0, d, .33, .205, 8, .0225, lod, grow=.05); h0 = e0 + d * .18; loft(b, [[h0 + X * a + unit(np.cross(X, d)) * c + d * h for a, c in ((-.17, -.095), (-.17, .095), (.17, .095), (.17, -.095))] for h in (0, .055)], 'metal', '#8f9396', smooth=False)
        q = h0 + d * .055; u = unit(np.cross(X, d)); loft(b, [[q + X * a + u * c + d * h for c, h in ((-.085, 0), (-.085, .022), (-.055, .042), (.055, .042), (.085, .022), (.085, 0))] for a in (-.155, .155)], 'metal', '#a9adaf', smooth=False)
        for e in (1, -1):
            turned(b, v(0, .07, .345), [(e * .13, .115), (e * .168, .112), (e * .185, .095), (e * .19, 0)], (24, 8)[lod], 'metal', '#9da1a3', inside=(0, 0)); turned(b, v(0, -.12, .37), [(e * .11, .09), (e * .15, .088), (e * .162, .07), (e * .165, 0)], (20, 7)[lod], 'metal', '#8f9396', inside=(0, 0))
            if lod == 0: turned(b, v(0, .07, .345), [(e * .186, .06), (e * .194, .056), (e * .196, 0)], 20, 'metal', '#5c6064', inside=(0, 0)); [rod(b, v(e * .165, .07 + .10 * math.cos(t), .345 + .10 * math.sin(t)), v(e * .178, .07 + .10 * math.cos(t), .345 + .10 * math.sin(t)), .0055, 5, 'metal', '#3c3f42') for t in np.arange(7) * 2 * math.pi / 7]
        # carburettors, air box, oil cooler, coil
        for e in (1, -1): a = e0 + d * .20 + X * e * .075; rod(b, a - u * .09 * (1 if u[1] > 0 else -1), a - u * .19 * (1 if u[1] > 0 else -1), .026, n, 'metal', '#5c6064')
        skin(b, [(-.10, .66, .20, .14), (-.22, .66, .20, .16), (-.30, .64, .18, .12)], 'plastic', '#17181a', lod, 10, 5, 1)
        if lod == 0: [b.box(-.12, .12, .335, .355, .43 + i * .017, .437 + i * .017, 'metal', '#3c3f42') for i in range(6)]
    # exhaust
    for e in (1, -1):
        a = v(e * .085, .245, .625); L = [a, a + v(e * .015, .07, -.03), v(e * .13, .36, .46), v(e * .15, .30, .24), v(e * .16, .12, .185), v(e * .175, -.22, .21)]; ch = ('chrome', '#a7a39b'); pipe(b, curve(L, 3) if lod == 0 else (L if lod == 1 else [L[0], L[3], L[5]]), .021, (10, 5, 3)[lod], *ch, caps=False); muffler(b, v(e * .175, -.20, .208), v(e * .20, -.92, .395), .047, lod); rod(b, a - v(0, .02, -.01), a + v(e * .003, .012, -.004), .029, 12, 'metal', '#5c6064') if lod == 0 else None
    # tank, side covers, seat, tail
    skin(b, TANK, *P_, lod, 20, 2.9, 3)
    if lod == 0:
        stripe(b, TANK, 22, 2.9, 3, .33, .02, .012); turned(b, v(0, .17, .993), [(0, .036), (.008, .036), (.013, .030), (.014, 0)], 18, 'chrome', '#b9bdbf', axis=Z, inside=(0, 0))
    skin(b, [(-.02, .665, .285, .10), (-.10, .655, .30, .18), (-.24, .665, .29, .16), (-.36, .70, .24, .06)], *P_, lod, 16, 5, 2) if lod < 2 else None
    skin(b, [(-.06, .795, .14, .05), (-.11, .775, .20, .075), (-.22, .758, .285, .078), (-.34, .765, .30, .085), (-.42, .795, .275, .09), (-.55, .80, .25, .085), (-.70, .81, .225, .075), (-.76, .815, .17, .05)], 'fabric', '#1d1e20', lod, 16, 3.2, 2)
    skin(b, [(-.38, .735, .25, .05), (-.55, .75, .24, .075), (-.74, .775, .215, .09), (-.86, .795, .165, .075), (-.90, .80, .12, .045)], *P_, lod, 16, 3.4, 2) if lod < 2 else None
    if lod < 2:
        for e in (1, -1): L = [v(e * .10, -.52, .80), v(e * .135, -.58, .815), v(e * .135, -.80, .845), v(e * .06, -.875, .85), v(0, -.885, .85)]; pipe(b, curve(L, 3) if lod == 0 else L[1:4], .009, n, 'chrome', '#b9bdbf')
    # rear light, mudguard, plate
    if lod == 0: skin(b, [(-.895, .80, .15, .055), (-.925, .80, .145, .06), (-.94, .80, .12, .045)], 'lamp', LAMP['tail'], 0, 14, 4, 1); V.lamps += [dict(kind=k, point=[0, -.94, .80], dir=[0, -1, 0], part='body') for k in ('tail', 'brake')]
    else: b.box(-.07, .07, -.93, -.89, .775, .825, 'lamp', LAMP['tail'], '' if lod == 1 else 'udlrf')
    G = [v(0, -.62, .70), v(0, -.80, .72), v(0, -.95, .66), v(0, -1.03, .55)]; G = curve(G, 3) if lod == 0 else G[1:]
    if lod < 2: loft(b, [[q + X * a + Z * h for a, h in ((-.075, -.02), (-.06, .0), (.06, .0), (.075, -.02), (.055, -.008), (-.055, -.008))] for q in G], 'plastic', '#17181a')
    plate(V, b, (0, -1.012, .635), (0, -.88, .42), lod, '00-M1') if lod < 2 else None; signals(V, b, 'body', (.07, -.90, .755), (0, -1, 0), lod)
    # front mudguard, lamp, clocks, bars
    gc = F; k = (16, 6, 3)[lod]; r_ = B['rf'] + .022; pr = [(-.066, r_ - .035), (-.058, r_ - .006), (-.03, r_ + .004), (.03, r_ + .004), (.058, r_ - .006), (.066, r_ - .035)] if lod == 0 else [(-.062, r_ - .02), (0, r_ + .004), (.062, r_ - .02)]
    turned(f, gc, pr, k, *P_, inside=(0, 0), arc=(224, 352)); turned(f, gc, [(x, q - .003) for x, q in pr], k, 'plastic', DARK, inside=(0, 9), arc=(224, 352)) if lod < 2 else None
    if lod < 2: [beam_(f, F + hd * .19 + X * e * .068 + side * .0, F + hd * .33 + X * e * .064, .035, .004, 'metal', '#8d9193') for e in (1, -1)]
    lc = v(0, .60, .865); lamp(V, s, 'steer', 'head', lc, (0, 1, -.03), .088, lod, bucket=P_, depth=.13); signals(V, s, 'steer', (.115, .535, .85), (0, 1, 0), lod, stalk=.055)
    if lod == 0:
        for e in (1, -1): beam_(s, v(e * .098, .50, .83), v(e * .098, .575, .87), .05, .004, 'metal', '#1b1c1e'); q = v(e * .055, .475, 1.00); o = unit(v(0, -.62, 1)); turned(s, q, [(-.05, .03), (-.035, .043), (.004, .045), (.006, .041), (.001, .039)], 20, 'plastic', '#17181a', axis=o, inside=(-.02, .02)); disc(s, q + o * .0015, .0395, o, 20, 'plastic', '#0c0d0e'); u_ = np.cross(X, o); u_ = u_ if u_[2] > 0 else -u_; [face(s, [q + o * .0025 + (X * math.sin(t) + u_ * math.cos(t)) * r0 + (X * math.cos(t) - u_ * math.sin(t)) * h for r0, h in ((.030, -.001), (.036, -.001), (.036, .001), (.030, .001))], o, 'paint', '#e6e6e0') for t in np.linspace(-2.2, 2.2, 11)]; t = -1.4 if e > 0 else -2.0; face(s, [q + o * .003 + (X * math.sin(t) + u_ * math.cos(t)) * r0 + (X * math.cos(t) - u_ * math.sin(t)) * h for r0, h in ((-.006, -.0014), (.030, -.0005), (.030, .0005), (-.006, .0014))], o, 'paint', '#d8542a')
        s.box(-.10, .10, .455, .515, .945, .955, 'metal', '#1b1c1e'); [rod(s, v(e * .03, *(hi + side * .02)[1:]), v(e * .03, .355, .985), .012, 8, 'metal', ALU) for e in (1, -1)]
        for e in (1, -1): caliper(f, F, .125, e, .072, 0, 160); pipe(s, curve([v(e * .20, .33, 1.02), v(e * .13, .52, .98), v(e * .11, .57, .80), v(e * .10, .60, .62)], 4), .0042, 4, 'rubber', '#101112')
    c = (0, .355, .985); bars(V, lod, B, c, (.385, .27, 1.035), (-.005, .045), .04)
    # swing arm, shocks, chain, pegs, stand
    for e in (1, -1):
        q = R + X * e * .095; a = pv + X * e * .095
        if lod < 2: loft(w, [[a + v(i * .014, 0, j * .026) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))], [q + v(i * .014, -.03, j * .022) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]], 'metal', '#2b2e31', smooth=False); rod(w, R + X * e * .07, R + X * e * .118, .014, n, 'metal', STEEL)
        elif e == 1: rod(w, pv, R, .05, 3, 'metal', '#2b2e31')
        spring(b, R + v(e * .125, .06, .045), v(e * .125, -.545, .725), .03, .0055, 7, lod) if lod < 2 else None
        if lod < 2: rod(b, v(e * .13, -.10, .32), v(e * .285, -.10, .32), .012, (8, 4)[lod], 'rubber', '#17181a'); rod(b, v(e * .13, -.42, .415), v(e * .275, -.42, .415), .011, (8, 4)[lod], 'rubber', '#17181a'); pipe(b, [v(e * .115, -.24, .44), v(e * .15, -.34, .40), v(e * .15, -.42, .415)], .010, (7, 3)[lod], 'metal', ALU)
        if lod == 0: pipe(b, curve([v(e * .17, -.09, .345), v(e * .20, .0, .33), v(e * .19, .055, .335)], 3), .006, 6, 'metal', ALU); rod(b, v(e * .19, .055, .335), v(e * .25, .055, .335), .008, 8, 'rubber', '#17181a')
    if lod < 2: rod(w, pv - X * .11, pv + X * .11, .022, n, 'metal', '#2b2e31'); caliper(w, R, .11, 1, .072, lod, 60)
    chain(V, lod, B, pv + v(0, .075, .005), R, .032, .095, -.080)
    if lod == 0: skin(w, [(-.30, .43, .035, .012), (-.45, .445, .035, .012), (-.62, .44, .035, .012)], 'plastic', '#17181a', 0, 8, 4, 1, x=-.08)
    a = v(-.13, -.10, .27); e_ = v(-.155, -.36, .235); pipe(st, [a, e_], .010, (7, 4)[lod], 'metal', '#1b1c1e') if lod < 2 else None; st.box(-.18, -.135, -.385, -.35, .228, .236, 'metal', '#1b1c1e') if lod == 0 else None
def vehicle(): return make(NAME, __doc__.strip(), B, build)
