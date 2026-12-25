"""Town bus: twelve metres, low floor, two doors on the right. Runs between the campus, the town centre and the malls; free for students."""
from _big import *
NAME = 'townbus'; COLORS = [('cream and maroon', '#e2ddcd', '#6e2430'), ('white and green', '#dfe1dd', '#2f6b48'), ('white and blue', '#dfe1dd', '#2c5282'), ('older, faded maroon', '#d3cdb9', '#7d4148')]
CLAIM = dict(like='a 40-foot low-floor city bus', length=(12.0, 12.6), width=(2.55, 3.25), height=(3.05, 3.40), wheelbase=(6.9, 7.4), source='usual 40-foot low-floor buses: 12.2 to 12.5 m long, 2.59 m wide without mirrors, 3.1 to 3.3 m high, 7.1 to 7.2 m wheelbase')
H = 1.29; Y0, Y1 = 5.85, -6.50; WH = ('plastic', '#17181a'); FARG = ('plastic', '#3b464c'); INS = (.055, 'plastic', '#c9ccca')
C = dict(kind='bus', half=H, track=2.16, wheel=(.485, .285), axles=(3.55, -3.55), arch=.60, z0=.26, lock=48, drive_x=-.62, wheel_at=(-.62, 4.80, 1.19), wheel_r=.225, tilt=62, ped=(5.02, .50), tub=.66)
def build(K, lod):
    S = K.S; b = K.m('body', lod); ua = S.ua; L = S.L; W0, W1 = 1.36, 2.56; ar = unary_union([circle(ua(y), .50, C['arch'], 26).union(box(ua(y) - C['arch'], -1, ua(y) + C['arch'], .5)) for y in C['axles']]); arch = unary_union([ar, K.left(ar)])
    right = [(4.08, 2.98), (2.90, 1.50), (1.42, .02), (-1.40, -2.72), (-2.80, -4.12), (-4.20, -5.62)]; lft = [(5.16, 4.24), (4.12, 2.86), (2.78, 1.42), (1.34, .02), (-.06, -1.38), (-1.46, -2.72), (-2.80, -4.12), (-4.20, -5.62)]
    wr = [K.rect(*w, W0, W1, .09) for w in right]; wl = [K.left(K.rect(*w, W0 - (.12 if i == 0 else 0), W1, .09)) for i, w in enumerate(lft)]; doors = [('door_f', 5.24, 4.20), ('door_m', -.06, -1.32)]; dr = [K.rect(a, c, .33, 2.50, .03) for _, a, c in doors]
    a1 = float(ua(5.37)); ws = shapely.box(-a1, 1.02, a1, 2.50).buffer(-.12, join_style='mitre').buffer(.12, quad_segs=4); sg = shapely.box(-.98, 2.60, .98, 2.88).buffer(-.04, join_style='mitre').buffer(.04, quad_segs=2); sd = K.rect(4.02, 2.98, 2.62, 2.80, .02); bw = shapely.box(L - .92, 1.62, L + .92, 2.42).buffer(-.08, join_style='mitre').buffer(.08, quad_segs=3)
    hl = K.rect(5.66, 5.36, .60, .82, .05) if 0 else Polygon([(.80, .60), (1.40, .62), (1.44, .84), (.84, .80)]).buffer(-.03).buffer(.03, quad_segs=3); hl2 = K.left(hl); tl = shapely.box(L - 1.23, .92, L - 1.07, 1.52); tl2 = shapely.affinity.scale(tl, -1, 1, origin=(L, 0)); eg = shapely.box(L - .82, .62, L + .82, 1.40).buffer(-.04, join_style='mitre').buffer(.04, quad_segs=2)
    if lod == 2: wr, wl, dr, arch = [], [], [], Polygon()
    whole = shapely.box(-L, C['z0'], L, 3.12).difference(unary_union([arch, *wr, *wl, *dr, ws, sg, sd, hl, hl2, tl, shapely.affinity.translate(tl2, -2 * L, 0), eg, shapely.affinity.translate(eg, -2 * L, 0), bw, shapely.affinity.translate(bw, -2 * L, 0)]))
    glassband = unary_union([K.rect(5.40, -5.72, W0 - .06, W1 + .05, 0), K.left(K.rect(5.40, -5.72, W0 - .06, W1 + .05, 0)), shapely.box(-a1 - .06, .97, a1 + .06, 2.94)]); low = shapely.box(-L, 0, L, .42)
    K.bands(lod, whole.difference(unary_union([glassband, low])), [(.86, 'carpaint', 'accent'), (1.10, 'carpaint', 'trim'), (9, 'carpaint', 'accent')], INS); K.bands(lod, whole.intersection(glassband), [(9, *(WH if lod < 2 else FARG))], INS); K.bands(lod, whole.intersection(low), [(9, *WH)])
    K.deckpanel(lod, inner=(.05, 'plastic', '#d3d5d2'))
    if lod == 2: S.body.panel(b, ws, *FARG, 2, gap=0, edge=0); S.body.panel(b, bw, *FARG, 2, gap=0, edge=0)
    for g in wr + wl: K.pane(lod, g, split=2.22 if g not in (wl[0],) else None)
    if lod < 2: K.pane(lod, ws); K.pane(lod, bw)
    K.sign(lod, sg, '31 AMHERST CENTER', .17); K.sign(lod, sd, '31 CAMPUS', .11)
    if lod == 0: S.body.panel(b, shapely.box(-.012, 1.02, .012, 2.50), 'rubber', SEAL, 0, gap=0, edge=.02, off=.002, inner=(.02, 'rubber', SEAL))
    # doors: two leaves each, turning inwards
    if lod == 2: S.body.panel(b, unary_union([K.rect(a, c, .33, 1.32, 0) for _, a, c in doors]), *FARG, 2, gap=0, edge=0, off=.01)
    for (n, ya, yc), g in zip(doors, dr):
        ym = (ya + yc) / 2
        for i, (p, q, hy) in enumerate(((ya, ym, ya), (ym, yc, yc))):
            nm = K.part(f'{n}{i + 1}', (H - .03, hy, 1.4), Z, None, lim=[0, 88] if i == 0 else [-88, 0]); f = K.rect(p - .006, q + .006, .34, 2.49, .02); gl = K.rect(p - .09, q + .09, .52, 2.38, .05); S.body.panel(K.m(nm, lod), f.difference(gl), *WH, lod, gap=0, edge=.045 if lod == 0 else 0, inner=(.045, *WH)); K.glass(lod, S.body, gl, nm, off=-.015)
            if lod == 0: e = 1 if i == 0 else -1; yy = ym + e * .075; pipe(K.m(nm, 0), [v(H - .06, yy, 1.0), v(H - .12, yy, 1.03), v(H - .12, yy, 1.60), v(H - .06, yy, 1.63)], .014, 7, 'plastic', YEL)
    # lamps
    for g in (hl, hl2):
        K.lamp(lod, S.body, g, 'head', mirror=False, depth=.09, parts=[(g.intersection(box(1.22, 0, 9, 9) if g is hl else box(-9, 0, -1.22, 9)).buffer(-.02), 'turn', .04)], bulbs=[((.98 if g is hl else -.98), .70, .075, 'head')] if lod == 0 else ())
    for g, sx in ((tl, 1), (tl2, -1)):
        cut = lambda z0, z1: g.intersection(box(-99, z0, 99, z1)).buffer(-.014); K.lamp(lod, S.body, g, 'tail', mirror=False, depth=.04, parts=[(cut(1.32, 9), 'turn', .015), (cut(1.12, 1.31), 'brake', .015), (cut(0, 1.11), 'reverse', .015)])
    grille(K, lod, S.body, eg, dict(kind='slats', n=9, t=.04, depth=.08)) if lod == 0 else S.body.panel(b, eg, *WH, lod, gap=0, edge=0)
    if lod == 0:
        for a in (-.8, 0, .8): p = S.deck.P(a, Y0 - .30)[0]; rbox(b, a - .06, a + .06, p[1] - .03, p[1] + .03, p[2] - .01, p[2] + .035, .02, 'lamp', '#d97a14', along='x')
        for z in (.72, .72): pass
        for y in (4.9, 2.2, -.9 - .9, -5.2):
            for sx in (1, -1): p = S.body.P(ua(y), .74)[0] * [sx, 1, 1]; b.box(*sorted((p[0], p[0] + sx * .008)), y - .06, y + .06, .72, .76, 'lamp', LAMP['side'], 'l' if sx > 0 else 'r')
        for x, t in ((ua(-3.55) + 1.3, 1), (-(ua(-3.55) + 1.3), -1)): K.number(b, '3107', S.body, x, 2.80, .15, 'trim')
        K.number(b, 'VALLEY BUS', S.body, ua(1.4), 2.80, .20, 'trim', slot='carpaint'); K.number(b, 'VALLEY BUS', S.body, -ua(1.4), 2.80, .20, 'trim', slot='carpaint'); K.number(b, '3107', S.body, 0, 1.0 - .04, .0001, 'trim') if 0 else None; K.number(b, '3107', S.body, L + .60, 2.80, .16, 'trim'); K.number(b, 'STOPS OFTEN', S.body, L, 1.50, .09, 'trim')
    K.plate(b, S.body.P(0, .52)[0] + v(0, .012, 0), (0, 1, 0), lod, 'B 3107') if lod < 2 else None; K.plate(b, S.body.P(L, .52)[0] - v(0, .012, 0), (0, -1, 0), lod, 'B 3107') if lod < 2 else None
    # roof unit, hatches, wipers, mirrors, bicycle rack
    zt = 3.12; rbox(b, -.86, .86, -5.4, -2.9, zt + .02, zt + .24, .10, *P_, along='y', k=2 if lod == 0 else 1)
    if lod < 2: [rbox(b, -.36, .36, y - .36, y + .36, zt + .03, zt + .10, .03, 'plastic', '#d3d5d2', along='z', k=1) for y in (2.6, -1.2)]
    if lod == 0: [b.box(-.7, .7, -5.402 + .0, -5.40, zt + .06 + i * .03, zt + .075 + i * .03, 'plastic', '#17181a', 'b') for i in range(5)]
    K.big_mirror(lod, (H - .06, 5.50, 2.62), v(.20, .16, -.42), (.105, .19))
    if lod == 0:
        for a0, a1_ in ((-.12, -1.02), (.12, 1.02)): f = lambda t, z: S.body.P(t, z)[0] + S.body.N(t, z)[0] * .016; q = f(a0, 1.10); pipe(b, [f(a0, 1.0), q, f((a0 + a1_) / 2, 1.42)], .011, 6, 'plastic', BLACK); pipe(b, [f((a0 + a1_) / 2 - .42 * np.sign(a1_) , 1.26), f((a0 + a1_) / 2, 1.42), f((a0 + a1_) / 2 + .42 * np.sign(a1_), 1.58)], .009, 5, 'rubber', BLACK)
    if lod < 2:
        y, z = Y0 + .10, .62; k = ('metal', '#26282a'); n = (7, 4)[lod]; pipe(b, [v(-.80, Y0 - .06, z - .05), v(-.80, y + .02, z), v(.80, y + .02, z), v(.80, Y0 - .06, z - .05)], .02, n, *k); [pipe(b, [v(x, y, z), v(x, y + .02, z + .56), v(x + .12, y + .02, z + .56), v(x + .12, y, z)], .012, n, *k) for x in (-.72, -.42, .30, .60)]
    # inside
    zf, zr, ys = .38, .80, -2.05; A = C['arch'] + .06
    if lod < 2:
        b.box(-H + .06, H - .06, ys, 5.55, zf - .04, zf, 'plastic', '#4b4f54', 'dlrfb'); b.box(-H + .06, H - .06, Y1 + .1, ys - .3, zr - .04, zr, 'plastic', '#4b4f54', 'dlrfb'); b.box(-.42, .42, ys - .3, ys, zf, zf + .21, 'plastic', '#4b4f54', 'dlr'); face(b, [v(-H, ys, zf), v(H, ys, zf), v(H, ys, zf + .0), v(-H, ys, zf)], Y, 'plastic', '#5b5f64') if 0 else None
        for x0, x1 in ((-H + .06, -.42), (.42, H - .06)): b.box(x0, x1, ys - .3, ys, zf, zr, 'plastic', '#5b5f64', 'dlrf')
        face(b, [v(-.42, ys - .3, zf + .21), v(.42, ys - .3, zf + .21), v(.42, ys - .3, zr), v(-.42, ys - .3, zr)], Y, 'plastic', '#5b5f64')
        K.wheelbox(lod, 3.55, A, zf, .66, H - .05, 1.12, '#7b7f83'); K.wheelbox(lod, -3.55, A, zr, .52, H - .05, 1.12, '#7b7f83')
        for sx in (1, -1): face(b, [v(sx * a, Y1 + .22, z) for a, z in ((0, zr), (H - .08, zr), (H - .08, 1.55), (0, 1.55))], Y, 'plastic', '#8b8f92')
    st = []; add = lambda x, y, z, w=.86, n=2: ([bench(b, x, y, z, w, lod)] if lod < 2 else [], st.extend([(x - w * .25, y, z), (x + w * .25, y, z)] if n == 2 else [(x, y, z)]))
    for y in (2.55, 1.75, .95, .15): add(-.78, y, zf + .45)
    for y in (2.55, 1.75, .95): add(.78, y, zf + .45)
    for y in (-.75,): add(-.78, y, zf + .45)
    for y in (-2.62, -3.45, -4.28, -5.10): add(-.78, y, zr + .45 if abs(y + 3.55) > .66 else 1.12 + .30); add(.78, y, zr + .45 if abs(y + 3.55) > .66 else 1.12 + .30)
    if lod < 2: bench(b, 0, -5.98, zr + .45, 2.36, lod)
    st += [(x, -5.98, zr + .45) for x in (-.94, -.47, 0, .47, .94)]
    seat(b, C['drive_x'], 4.22, .92, .50, lod, '#3a3d42', back=.66, rec=8, trim='#26282a') if lod < 2 else None
    if lod < 2: rod(b, v(-.62, 4.26, zf), v(-.62, 4.26, .74), .10, (12, 5)[lod], 'plastic', '#26282a'); desk(K, lod, -1.16, .05, 4.96, 5.60, 1.02, zf); b.box(-1.18, -.24, 3.80, 3.83, zf, 2.05, 'plastic', '#3c4043') if lod == 1 else None
    if lod == 0:
        b.box(-1.18, -.24, 3.80, 3.83, zf, 1.60, 'plastic', '#3c4043'); b.box(-1.18, -.24, 3.81, 3.82, 1.60, 2.30, 'glass', GLASS); loft(b, [[v(.05, y, q) for y, q in ((5.60, 1.0), (5.25, 1.0), (5.45, .5), (5.60, .5))], [v(1.10, y, q) for y, q in ((5.52, 1.0), (5.40, 1.0), (5.45, .5), (5.52, .5))]], 'plastic', '#2c2e31', smooth=False)
        rbox(b, .02, .26, 4.72, 4.98, zf, 1.30, .02, 'metal', '#8d9194', along='z'); b.box(.05, .23, 4.715, 4.72, 1.08, 1.22, 'lamp', '#22424e')
        P = ('plastic', YEL); zc = 2.74
        for sx in (1, -1): pipe(b, [v(sx * .46, 3.7, zc - .60), v(sx * .46, -1.9, zc - .60)] if 0 else [v(sx * .46, 3.6, 2.20), v(sx * .46, -5.5, 2.20)], .016, 8, *P)
        for y, x, z in ((2.14, -.40, zf), (.55, -.40, zf), (-.32, -.40, zf), (2.14, .40, zf), (.40, .46, zf), (-1.42, .46, zf), (-2.0, -.46, zr - .4), (-2.0, .46, zr - .4), (-3.05, .40, zr), (-3.05, -.40, zr), (-4.70, .40, zr), (-4.70, -.40, zr)): rod(b, v(x, y, z), v(x, y, 3.02), .017, 8, *P)
        for y in np.arange(-5.2, 3.4, .9):
            for sx in (1, -1): b.box(sx * .455, sx * .465, y - .012, y + .012, 1.98, 2.19, 'plastic', '#2b2d2f'); 
        for sx in (1, -1): loft(b, [[v(sx * a, y, z) for a, z in ((H - .09, 2.62), (H - .30, 2.92), (H - .34, 2.98), (H - .09, 2.99))] for y in (3.6, -6.1)], 'plastic', '#d9dbd8', smooth=False); face(b, [v(sx * a, y, z) for a, y, z in ((H - .115, 3.5, 2.652), (H - .115, -6.0, 2.652), (H - .145, -6.0, 2.695), (H - .145, 3.5, 2.695))], v(-sx, 0, -.7), 'lamp', '#eef0ea')
        for y in (2.9, -.5, -4.0): b.box(-1.232, -1.225, y - .5, y + .5, 2.60, 2.63, 'plastic', '#2b2d2f') if 0 else None
    # below
    K.liners(lod); hs = [box(x0, y - .62, x1, y + .62) for y in C['axles'] for x0, x1 in ((-2, -.66), (.66, 2))]; K.under(lod, .30, 5.6, Y1 + .12, H - .06, hs); K.dual(lod, steel, '#a9adaf', .30)
    K.st = st
def vehicle():
    S = boxshell(H, Y0, Y1, C['z0'], 3.12, [(.26, .05), (.5, 0), (1.0, .0), (1.8, .07), (2.6, .16), (3.12, .24)], [(.26, .05), (.5, 0), (3.12, .02)], [(.26, .03), (.4, .0), (1.3, 0), (3.12, .05)], roll=.15, crown=.05, C=C); K = Big(NAME, __doc__.strip(), C, S)
    for l in range(3):
        L0 = K.lamps; K.lamps = [] if l == 0 else K.lamps; build(K, l)
    f = lambda i, p: dict(name=f'seat_{i + 1}', point=p, facing=[0, 1, 0], pose='chair', driver=False)
    return K.finish(seats=[dict(name='driver', point=(C['drive_x'], 4.22, .92), facing=[0, 1, 0], pose='truck', driver=True)] + [f(i, p) for i, p in enumerate(K.st)], pedals=(C['ped'][0], .42), standing=24, stand=dict(right=[1.75, 4.7, 0], left=[-1.75, 4.7, 0]), doors=[dict(seat='driver', part='door_f1')], exhaust=[dict(point=[-.9, -6.35, 3.2], dir=[0, -.3, 1])], boxes=[('body', (-H, Y1, .26), (H, 5.75, 3.17)), ('roof unit', (-.86, -5.4, 3.1), (.86, -2.9, 3.4)), ('rack', (-.85, 5.7, .4), (.85, 6.1, 1.25))])
P_ = ('carpaint', 'accent')
