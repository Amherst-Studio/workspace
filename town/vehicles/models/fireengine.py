"""Fire engine: a pumper with a four-door cab, pump panel, lockers on both sides, hose bed, ladders and a deck gun. Invented livery; only the town's name is real."""
from _big import *
NAME = 'fireengine'; COLORS = [('red, white roof', '#a3181a', '#e6e5df'), ('red, white roof, older', '#8e2a24', '#d6d2c4'), ('yellow green', '#b9c22c', '#e6e5df')]
CLAIM = dict(like='a pumper with a four-door cab', length=(9.0, 10.2), width=(2.45, 3.30), height=(2.95, 3.45), wheelbase=(4.7, 5.4), source='usual pumpers: 9.1 to 10.1 m long, 2.49 to 2.54 m wide without mirrors, 3.0 to 3.3 m high, 4.7 to 5.3 m wheelbase')
H = 1.25; P_ = ('carpaint', 'accent'); W_ = ('carpaint', 'trim'); BLK = ('plastic', '#17181a'); ALU = ('metal', '#a9aeb1'); GOLD = ('paint', '#c9a23a'); IN = (.05, 'plastic', '#3a3d40'); FARG = ('plastic', '#303b41'); DARK_ = ('plastic', '#26282a')
C = dict(kind='truck', half=H, track=2.08, wheel=(.52, .30), axles=(2.50, -2.50), arch=.61, z0=.50, lock=42, drive_x=-.68, wheel_at=(-.68, 3.88, 1.74), wheel_r=.225, tilt=50, ped=(4.02, 1.16), tub=.62)
CY0, CY1, BY0, BY1, BZ = 4.42, .92, .20, -4.42, 2.36
def build(K, lod):
    S, B = K.S, K.B; b = K.m('body', lod); ua, ub = S.ua, B.ua; L, M = S.L, B.L; zf = 1.05
    hole = lambda T, y: circle(T.ua(y), .53, C['arch'], 26).union(box(T.ua(y) - C['arch'], -1, T.ua(y) + C['arch'], .53)); af, ar = hole(S, 2.50), hole(B, -2.50); two_ = lambda g: unary_union([g, K.left(g)])
    # ---- cab
    d1, d2 = K.rect(4.02, 3.02, .66, 2.62, .05).difference(af.buffer(.02)), K.rect(2.02, 1.06, .66, 2.62, .05).difference(af.buffer(.02)); w1, w2 = K.rect(3.93, 3.12, 1.62, 2.50, .08), K.rect(1.93, 1.15, 1.62, 2.50, .08); wm = K.rect(2.90, 2.14, 1.70, 2.48, .08)
    a1 = float(ua(4.04)); ws = shapely.box(-a1, 1.58, a1, 2.56).buffer(-.12, join_style='mitre').buffer(.12, quad_segs=4); gr = shapely.box(-.62, .98, .62, 1.42).buffer(-.05, join_style='mitre').buffer(.05, quad_segs=3); hl = shapely.box(.72, 1.02, 1.14, 1.34).buffer(-.04, join_style='mitre').buffer(.04, quad_segs=3)
    if lod == 2: af, ar = Polygon(), Polygon()
    whole = shapely.box(-L, C['z0'], L, 2.92).difference(unary_union([two_(hl), ws, gr] + ([two_(af), two_(d1), two_(d2), two_(wm)] if lod < 2 else [])))
    K.bands(lod, whole, [(1.545, *P_), (9, *W_)], IN); K.deckpanel(lod, color='trim', inner=(.03, 'fabric', '#b9b6ac'))
    for left in (False, True):
        q = 'l' if left else 'r'; sx = -1 if left else 1; h = lambda g: K.left(g) if left else g
        for nm, d, w, hy in (('door_f', d1, w1, (3.10, 1.42)), ('door_r', d2, w2, (1.14, 1.42))):
            if lod == 2: S.body.panel(b, h(w), *FARG, 2, gap=0, edge=0, off=.022); continue
            n = K.flap(lod, nm + q, d, left=left, win=w, handle=hy, open_=72); S.body.panel(K.m(n, lod), h(d.difference(w).intersection(box(-99, 1.545, 99, 9)).buffer(-.004)), *W_, lod, gap=0, edge=0, off=(.0025, .006, .012)[lod]); K.stripes(lod, h(d.intersection(box(-99, 1.22, 99, 1.32)).buffer(-.004)), S, *W_, part=n, both=False) 
            if lod == 0: K.number(K.m(n, 0), 'AMHERST' if nm == 'door_f' else 'E1', S.body, sx * float(ua((3.56 if nm == 'door_f' else 1.55))), 1.05, .15 if nm == 'door_f' else .22, 'trim', off=.006)
        if lod < 2: K.pane(lod, h(wm))
    K.stripes(lod, K.rect(4.02 + .06, 1.0, 1.22, 1.32, 0).difference(unary_union([d1, d2, af]).buffer(.006)), S, *W_) if lod < 2 else K.stripes(2, K.rect(4.05, 1.0, 1.22, 1.32, 0), S, *W_, off=.02)
    if lod < 2: K.pane(lod, ws); S.body.panel(b, shapely.box(-.014, 1.58, .014, 2.56), 'rubber', SEAL, 0, gap=0, edge=.02, off=.002, inner=(.02, 'rubber', SEAL)) if lod == 0 else None
    else: S.body.panel(b, ws, *FARG, 2, gap=0, edge=0)
    grille(K, lod, S.body, gr, dict(kind='slats', n=6, t=.028, depth=.08, slot='chrome', color='#b9bdbf'))
    for g in (hl, K.left(hl)): c = g.centroid; s_ = np.sign(c.x); K.lamp(lod, S.body, g, 'head', mirror=False, depth=.07, parts=[(shapely.box(*sorted((s_ * .74, s_ * 1.12))[:1], 1.255, max(s_ * .74, s_ * 1.12), 1.325), 'turn', .03)], bulbs=[(s_ * x, 1.13, .068, 'head') for x in (.83, 1.02)] if lod == 0 else ())
    # bumper with its hose tray, bell
    fy = 4.98; rbox(b, -1.23, 1.23, 4.30, fy, .56, .90, .07, *P_, along='x', k=2 if lod == 0 else 1); rbox(b, -1.235, 1.235, 4.40, fy + .015, .665, .775, .03, *W_, along='x', k=1); b.box(-1.20, 1.20, 4.34, fy - .04, .895, .91, *ALU, 'd' if lod < 2 else 'dfb')
    if lod < 2:
        K.plate(b, v(-.75, fy + .022, .72), (0, 1, 0), lod, 'MF 101'); b.box(-.44, .44, 4.55, 4.88, .905, .935, *DARK_, 'd')
        for i in range((5, 1)[lod]): pipe(b, [v(-.38, 4.60 + i * .062, .955), v(.38, 4.60 + i * .062, .955)], .026, (7, 4)[lod], 'fabric', '#c9b36a')
        turned(b, v(.86, 4.74, .92), [(0, .10), (.03, .092), (.10, .068), (.14, .05), (.155, 0)], (18, 8)[lod], 'chrome', '#c8a24a', axis=Z, inside=(.04, 0)); [rod(b, v(.86 + s * .12, 4.74, .90), v(.86 + s * .12, 4.74, 1.03), .012, 6, 'chrome', '#b9bdbf') for s in (1, -1)]
        for s in (1, -1): turned(b, v(s * .62, fy + .01, .60), [(-.02, .05), (.02, .055), (.05, .072)], (16, 7)[lod], 'chrome', '#b9bdbf', axis=Y, inside=(0, 0)); disc(b, v(s * .62, fy + .03, .60), .05, Y, (16, 7)[lod], *BLK)
    lightbar(K, lod, 3.66, .98, z=2.985, kinds=('red', 'red', 'white', 'red', 'white', 'red', 'red'), d=.15, h=.15)
    if lod < 2:
        for s in (1, -1): turned(b, v(s * .30, 3.02, 3.065), [(-.30, .018), (.15, .022), (.32, .05), (.40, .085)], (14, 6)[lod], 'chrome', '#b9bdbf', axis=Y, inside=(0, 0)); disc(b, v(s * .30, 3.40, 3.065), .078, Y, (14, 6)[lod], *BLK); rod(b, v(s * .30, 2.80, 2.95), v(s * .30, 2.80, 3.06), .012, 5, 'metal', '#5c6064')
    for s in (1, -1):                                                                                                 # red lamps low at the front and high at the back
        for a, z in ((s * .93, 1.47),):
            q = shapely.box(a - .13, z - .042, a + .13, z + .042); S.body.panel(b, q, 'lamp', LAMP['red'], lod, gap=0, edge=.02 if lod == 0 else 0, off=.018)
            if lod == 0: K.lamps.append(dict(kind='red', point=[round(float(c), 3) for c in S.body.P(a, z)[0]], dir=[0, 1, 0], part='body', flash=int(s > 0)))
    # ---- pump panel between cab and body
    x = 1.17
    if lod == 2: b.box(-x, x, BY0 - .02, CY1 + .02, .56, 2.42, *ALU, 'lrd')
    else:
        b.box(-x, x, BY0 - .04, CY1 + .04, .56, 2.10, 'metal', '#8d9296', 'lrd'); b.box(-x, x, BY0 - .04, CY1 + .04, .50, .56, *BLK)
        for s in (1, -1):
            o = X * s; T = (18, 7)[lod]; gz = lambda y, z, r, **k: (turned(b, v(s * x, y, z), [(0, r), (s * .02, r), (s * .022, r * .88)], T, 'chrome', '#b9bdbf', inside=(0, 0)), disc(b, v(s * (x + .012), y, z), r * .9, o, T, 'paint', '#ecece6'))
            for i in range(3): gz(.36 + i * .20, 1.86, .066)
            for i in range(4): gz(.32 + i * .15, 1.66, .045)
            turned(b, v(s * x, .55, .98), [(0, .14), (s * .06, .135), (s * .07, .155), (s * .14, .155), (s * .15, .13), (s * .15, 0)], T, 'chrome', '#b0b4b6', inside=(s * .05, 0))
            for y_, z_ in ((.32, 1.24), (.80, 1.24), (.32, .80), (.80, .80)): turned(b, v(s * x, y_, z_), [(0, .06), (s * .05, .058), (s * .06, .07), (s * .12, .07), (s * .125, .05), (s * .125, 0)], T, 'chrome', '#b0b4b6', inside=(s * .05, 0))
            if lod == 0:
                for i in range(6): y_ = .31 + i * .098; rod(b, v(s * x, y_, 1.46), v(s * (x + .06), y_, 1.46), .008, 6, 'chrome', '#b9bdbf'); rbox(b, *sorted((s * (x + .055), s * (x + .08))), y_ - .018, y_ + .018, 1.43, 1.49, .008, 'plastic', ['#a3241f', '#2c5282', '#c9a23a', '#2f6b48', '#d9d9d4', '#1b1c1e'][i], along='z', k=1)
                for i in range(3): t = np.radians(215 + 40 * i); y_ = .36 + i * .20; face(b, [v(s * (x + .0135), y_ + s * 0 + a * math.cos(t) - c * math.sin(t), 1.86 + a * math.sin(t) + c * math.cos(t)) for a, c in ((0, -.004), (.048, 0), (0, .004))], o, 'paint', '#a3241f')
        for i in range((9, 3)[lod]): zz = 2.13 + (i % 3) * .055; yy = .34 + (i // 3) * .20; pipe(b, [v(-1.12, yy, zz), v(1.12, yy, zz)], (.028, .05)[lod], (7, 4)[lod], 'fabric', ['#c9b36a', '#a8483a', '#c9c5b4'][i // 3])
        for s in (1, -1): b.box(*sorted((s * 1.13, s * 1.17)), BY0, CY1, 2.08, 2.30, *ALU)
    # ---- body with lockers
    lk = [('locker_a', .10, -1.76, .68, 2.18), ('locker_b', -1.86, -3.14, 1.24, 2.18), ('locker_c', -3.24, -4.26, .68, 2.18)]; hb = K.rect
    lr = [K.rect(p, q, z0, z1, .03, B) for _, p, q, z0, z1 in lk]; tl = [shapely.box(M + s * .98 - .10, .74, M + s * .98 + .10, 1.34) for s in (-1, 1)]; back = shapely.box(M - .62, .98, M + .62, 1.72).buffer(-.03, join_style='mitre').buffer(.03, quad_segs=3); tw = lambda g: unary_union([g, shapely.affinity.translate(g, -2 * M, 0)])
    wb = shapely.box(-M, C['z0'], M, BZ).difference(unary_union(([two_(ar), two_(unary_union(lr)), tw(back)] if lod < 2 else []) + [tw(g) for g in tl])); K.bands(lod, wb, [(9, *P_)], (.03, *ALU), B)
    bed = box(-.72, BY1 + .10, .72, BY0 - .62); K.deckpanel(lod, 'metal', '#a9aeb1', S=B, cut=bed, inner=(.02, *ALU))
    for (nm, p, q, z0, z1), g in zip(lk, lr):
        for left in (False, True) if lod < 2 else ():
            h = (lambda e: K.left(e)) if left else (lambda e: e); s = -1 if left else 1; n = K.flap(lod, f'{nm}_{"lr"[not left]}', g, B, 'front' if nm != 'locker_b' else 'top', left=left, card='#a9aeb1', handle=(q + .14, (z0 + z1) / 2) if nm != 'locker_b' else ((p + q) / 2, z0 + .10), th=.03, open_=100)
            K.stripes(lod, h(g.intersection(box(-99, 1.22, 99, 1.32)).buffer(-.004)), B, *W_, part=n, both=False) if lod < 2 else None
            if lod == 0:
                x0 = 1.16; zc = z0; [face(b, F, O, 'metal', '#74797c') for F, O in (([v(s * .72, p, z0), v(s * .72, q, z0), v(s * .72, q, z1), v(s * .72, p, z1)], X * s), ([v(s * .72, p, z0), v(s * x0, p, z0), v(s * x0, q, z0), v(s * .72, q, z0)], Z), ([v(s * .72, p, z1), v(s * x0, p, z1), v(s * x0, q, z1), v(s * .72, q, z1)], -Z), ([v(s * .72, p, z0), v(s * x0, p, z0), v(s * x0, p, z1), v(s * .72, p, z1)], -Y), ([v(s * .72, q, z0), v(s * x0, q, z0), v(s * x0, q, z1), v(s * .72, q, z1)], Y))]
                m_ = (z0 + z1) / 2; b.box(*sorted((s * .74, s * 1.12)), q + .01, p - .01, m_, m_ + .02, *ALU)
                if nm == 'locker_a': [turned(b, v(s * .96, p - .30 - i * .34, z0 + .17), [(-.05, .15), (.05, .15), (.05, .04)], 16, 'fabric', ['#c9b36a', '#a8483a', '#c9c5b4', '#c9b36a'][i], inside=(0, .1)) for i in range(4)]; [rod(b, v(s * .95, p - .22 - i * .24, m_ + .03), v(s * .95, p - .22 - i * .24, m_ + .55), .075, 12, 'metal', '#c9a23a') for i in range(6)]
                elif nm == 'locker_b': [rbox(b, *sorted((s * .78, s * 1.08)), p - .40 - i * .42, p - .06 - i * .42, z0 + .01, z0 + .26, .03, 'plastic', ['#a3241f', '#2c2e31', '#c98a2a'][i], along='x', k=1) for i in range(3)]
                else: [rod(b, v(s * .95, p - .18 - i * .2, m_ + .03), v(s * .95, p - .18 - i * .2, m_ + .45), .07, 12, 'metal', '#a3241f') for i in range(4)]; rbox(b, *sorted((s * .78, s * 1.08)), q + .1, p - .1, z0 + .01, z0 + .45, .03, 'plastic', '#2c2e31', along='x', k=1)
    K.stripes(lod, K.rect(.15, -4.30, 1.22, 1.32, 0, B).difference(unary_union([ar] + lr).buffer(.006)) if lod < 2 else K.rect(.15, -4.30, 1.22, 1.32, 0, B), B, *W_, off=.003)
    # back: locker, lamps, step, hazard stripes, words
    n = K.part('locker_back', (0, BY1, 1.72), -X, None, lim=[0, 100]) if lod < 2 else 'body'; B.body.panel(K.m(n, lod), back, *ALU, lod, gap=.005 if lod == 0 else 0, off=.015 if lod == 2 else 0, edge=.03 if lod == 0 else 0, inner=(.03, *ALU) if lod == 0 else None)
    if lod == 0: b.box(-.60, .60, BY1 + .06, -3.2, .98, .99, 'metal', '#74797c', 'd'); b.box(-.60, .60, -3.22, -3.2, .98, 1.72, 'metal', '#74797c', 'f' if 0 else 'fb'); [b.box(*sorted((s * .60, s * .61)), BY1 + .06, -3.2, .98, 1.72, 'metal', '#74797c', 'lr') for s in (1, -1)]; b.box(-.60, .60, BY1 + .06, -3.2, 1.72, 1.73, 'metal', '#74797c', 'u'); rbox(b, -.45, .45, -4.1, -3.4, 1.0, 1.38, .04, 'plastic', '#2c2e31', along='x', k=1); p = B.body.P(M, 1.10)[0]; rbox(K.m(n, 0), -.10, .10, p[1] - .035, p[1] - .004, 1.08, 1.12, .01, 'chrome', '#b9bdbf', along='x', k=1)
    for g in tl:
        c = lambda z0, z1: g.intersection(box(-99, z0, 99, z1)).buffer(-.014); K.lamp(lod, B.body, g, 'tail', mirror=False, depth=.035, parts=[(c(1.15, 9), 'turn', .012), (c(.95, 1.14), 'brake', .012), (c(0, .94), 'reverse', .012)])
    if lod < 2:
        z0, z1, w = 1.76, 2.17, .16
        for i in range(-8, 8):
            for sg in (1, -1):
                g = Polygon([(i * w * 2, z0), (i * w * 2 + w, z0), (i * w * 2 + w - (z1 - z0), z1), (i * w * 2 - (z1 - z0), z1)]).intersection(shapely.box(0, z0, .92, z1)); g = shapely.affinity.translate(g if sg > 0 else shapely.affinity.scale(g, -1, 1, origin=(0, 0)), M, 0)
                if g.area > .002: B.body.panel(b, g, 'paint', '#c9c22c', lod, gap=0, edge=0, off=.004)
    rbox(b, -1.23, 1.23, BY1 - .42, BY1 + .02, .54, .62, .02, *ALU, along='x', k=1)
    for s in (1, -1):
        if lod < 2: rod(b, v(s * 1.14, BY1 - .06, 1.2), v(s * 1.14, BY1 - .06, 2.1), .016, (8, 4)[lod], 'chrome', '#b9bdbf'); [rod(b, v(s * 1.14, BY1 + .02, z_), v(s * 1.14, BY1 - .06, z_), .012, 5, 'chrome', '#b9bdbf') for z_ in (1.24, 2.06)]
        b.box(s * 1.05 - .13, s * 1.05 + .13, BY1 + .12, BY1 + .30, BZ + .02, BZ + .20, 'lamp', LAMP['red'])
        if lod == 0: K.lamps.append(dict(kind='red', point=[s * 1.05, round(BY1 + .12, 3), round(BZ + .11, 3)], dir=[0, -1, 0], part='body', flash=int(s > 0)))
    if lod < 2: K.plate(b, B.body.P(M - .80, 1.55)[0] - Y * .012, (0, -1, 0), lod, 'MF 101')
    # hose bed, ladders, deck gun
    y0, y1 = BY1 + .10, BY0 - .62; zb = 1.86
    if lod < 2:
        face(b, [v(-.72, y0, zb), v(.72, y0, zb), v(.72, y1, zb), v(-.72, y1, zb)], Z, *ALU)
        for F, O in (([(-.72, y0), (-.72, y1)], X), ([(.72, y0), (.72, y1)], -X), ([(-.72, y0), (.72, y0)], Y), ([(-.72, y1), (.72, y1)], -Y)): face(b, [v(*F[0], zb), v(*F[1], zb), v(*F[1], BZ + .06), v(*F[0], BZ + .06)], O, *ALU)
    hose = [(-.70, -.26, '#c9b36a', 2.34), (-.22, .22, '#c9c5b4', 2.28), (.26, .70, '#a8483a', 2.36)]
    for x0, x1, col, zt in hose:
        if lod: b.box(x0, x1, y0 + .04, y1 - .04, zb, zt + (0 if lod == 1 else .02), 'fabric', col, 'd' if lod == 2 else 'dfb'); continue
        k = 5; wd = (x1 - x0) / k
        for i in range(k):
            for j in range(3): z_ = zt - .05 - j * .10; rbox(b, x0 + i * wd + .006, x0 + (i + 1) * wd - .006, y0 + .03 + .02 * ((i + j) % 3), y1 - .05 - .02 * ((i + j) % 2), z_ - .045, z_ + .045, .03, 'fabric', col, along='y', k=1)
    if lod == 2: b.box(1.02, 1.12, -4.1, .1, BZ + .02, BZ + .5, *ALU)
    else:
        for xx, ya, yb in ((1.02, -4.15, .12), (1.12, -3.95, -.1)):
            for z_ in (BZ + .10, BZ + .50): b.box(xx - .02, xx + .02, ya, yb, z_ - .035, z_ + .035, *ALU)
            for y_ in np.arange(ya + .15, yb, (.32, .8)[lod]): rod(b, v(xx, y_, BZ + .10), v(xx, y_, BZ + .50), .014, (6, 3)[lod], *ALU, False)
        for y_ in (-3.4, -.6): b.box(.96, 1.17, y_ - .03, y_ + .03, BZ + .0, BZ + .08, *BLK); b.box(.96, .99, y_ - .03, y_ + .03, BZ + .0, BZ + .50, *BLK)
    if lod < 2:
        n = K.part('deck_gun', (0, .52, 2.62), Z, None, lim=[-170, 170]); g = K.m(n, lod); q = (12, 6)[lod]; rod(b, v(0, .52, 2.28), v(0, .52, 2.56), .06, q, 'metal', '#8d9296'); rod(g, v(0, .52, 2.55), v(0, .52, 2.64), .075, q, 'chrome', '#b0b4b6'); pipe(g, curve([v(0, .52, 2.62), v(0, .44, 2.74), v(0, .60, 2.84), v(0, .84, 2.92)], 4) if lod == 0 else [v(0, .52, 2.62), v(0, .46, 2.78), v(0, .84, 2.92)], .05, q, *P_); turned(g, v(0, .84, 2.92), [(0, .055), (.16, .04), (.34, .032), (.36, .045), (.42, .045), (.42, .03)], q, 'chrome', '#b0b4b6', axis=v(0, .95, .32), inside=(.2, 0)); 
        if lod == 0: turned(g, v(.10, .52, 2.72), [(-.012, .075), (.0, .088), (.012, .075)], 16, *BLK, closed=True, inside=(0, .08)); rod(g, v(.02, .52, 2.72), v(.11, .52, 2.72), .010, 6, 'metal', '#5c6064'); [rod(g, v(.10, .52, 2.72) - v(0, math.cos(t), math.sin(t)) * .078, v(.10, .52, 2.72) + v(0, math.cos(t), math.sin(t)) * .078, .007, 5, *BLK) for t in (0, math.pi / 2)]
    K.big_mirror(lod, (H - .05, 4.02, 2.40), v(.20, .16, -.36), (.105, .20), color='#b9bdbf' if 0 else '#17181a')
    # ---- inside the cab
    if lod < 2:
        fl = ('rubber', '#26282a'); b.box(-H + .05, H - .05, CY1 + .05, 4.30, zf - .04, zf, *fl, 'dlrfb'); face(b, [v(-1.18, CY1 + .055, zf), v(1.18, CY1 + .055, zf), v(1.12, CY1 + .055, 2.86), v(-1.12, CY1 + .055, 2.86)], Y, 'fabric', '#5a5d60')
        for s in (1, -1): b.box(*sorted((s * .60, s * (H - .04))), 2.50 - .63, 2.50 + .63, zf - .02, 1.28, *DARK_, 'dlrfb'); [b.box(*sorted((s * .95, s * (H - .03))), y_ - .40, y_ + .40, .62, .66, *ALU) for y_ in (3.54, 1.54)]
        rbox(b, -.34, .34, 2.05, 3.95, zf, 1.52, .10, *DARK_, along='y', k=2 if lod == 0 else 1)
        for sx, y_ in ((-1, 3.28), (1, 3.28)): seat(b, sx * .68, y_, 1.52, .50, lod, '#2f3336', back=.64, rec=10, trim='#26282a')
        for x_ in (-.84, -.28, .28, .84): seat(b, x_, 1.42, 1.52, .46, lod, '#2f3336', back=.62, rec=6, trim='#26282a')
        desk(K, lod, -1.08, 1.08, 3.98, 4.20, 1.60, zf); b.box(-1.14, 1.14, 1.12, 1.66, zf, 1.38, *DARK_, 'dlrf')
        for sx in (1, -1): rod(b, v(sx * .68, 3.34, zf), v(sx * .68, 3.34, 1.36), .11, (12, 5)[lod], *BLK)
    if lod == 0:
        rbox(b, -.20, .20, 3.55, 3.85, 1.52, 1.72, .03, *BLK, along='x', k=1); [b.box(-.15 + i * .06, -.11 + i * .06, 3.543, 3.55, 1.60, 1.64, 'lamp', ['#c8402a', '#c8402a', '#c98a2a', '#3a7a4a', '#e4e6e4', '#e4e6e4'][i], 'f' if 0 else 'fb') for i in range(6)]
        for s in (1, -1): f = lambda t, zz: S.body.P(t, zz)[0] + S.body.N(t, zz)[0] * .016; c = s * .50; pipe(b, [f(c, 1.54), f(c + .08, 1.98)], .010, 6, *BLK); pipe(b, [f(c - .30, 1.76), f(c + .08, 1.98), f(c + .42, 2.18)], .008, 5, 'rubber', BLACK)
        K.number(b, 'AMHERST FIRE', S.body, 0, 2.745, .15, 'accent'); K.number(b, 'ENGINE 1', B.body, M, 2.215, .09, 'trim'); [K.number(b, 'FIRE DEPARTMENT', B.body, s * ub(-2.5), 2.205, .10, 'trim') for s in (1, -1)]
        for s in (1, -1):
            for y_ in (3.0 - .25, -.9 - .9): pass
        rod(b, v(1.10, -.9, .42), v(H - .02, -.9, .42), .05, 12, 'metal', '#6d5140', False); disc(b, v(H - .04, -.9, .42), .046, X, 12, *BLK); [b.box(s * .42 - .05, s * .42 + .05, BY1, 4.4, .50, .66, 'metal', '#232527') for s in (1, -1)]
    # below
    K.liners(lod); hs = [box(x0, y_ - .63, x1, y_ + .63) for y_ in C['axles'] for x0, x1 in ((-2, -.62), (.62, 2))]; K.under(lod, .56, 4.35, BY1 + .04, H - .05, hs); K.dual(lod, ten, '#b9bdbf', .30, deep=.05)
def vehicle():
    S = boxshell(H, CY0, CY1, C['z0'], 2.92, [(.5, .06), (.9, 0), (1.5, .0), (2.56, .14), (2.92, .22)], [(.5, 0), (2.92, .02)], [(.5, .0), (1.5, 0), (2.6, .05), (2.92, .09)], roll=.12, crown=.06, r0=.26, r1=.10, bow=.12, tail=.0, C=C)
    B = boxshell(H, BY0, BY1, C['z0'], BZ, [(.5, 0), (BZ, 0)], [(.5, 0), (BZ, 0)], [(.5, 0), (BZ, 0)], roll=.03, crown=.0, r0=.05, r1=.05, bow=.0, tail=.0, C=C, lb=[.55, 1.2, 1.8, BZ - .03, BZ - .02, BZ - .01, BZ - .004], deckround=.1); K = Big(NAME, __doc__.strip(), C, S); K.B = B
    for l in range(3): build(K, l)
    d = [('driver', -.68, 3.28, 'door_fl'), ('front', .68, 3.28, 'door_fr'), ('crew_1', -.84, 1.42, 'door_rl'), ('crew_2', -.28, 1.42, 'door_rl'), ('crew_3', .28, 1.42, 'door_rr'), ('crew_4', .84, 1.42, 'door_rr')]
    return K.finish(seats=[dict(name=n, point=(x, y, 1.52), facing=[0, 1, 0], pose='truck' if i == 0 else 'chair', driver=i == 0) for i, (n, x, y, _) in enumerate(d)], pedals=(C['ped'][0], zf_ := 1.09), door_side='left', stand=dict(left=[-1.8, 3.5, 0], right=[1.8, 3.5, 0]), doors=[dict(seat=n, part=p) for n, _, _, p in d], exhaust=[dict(point=[H, -.9, .42], dir=[1, 0, -.2])], boxes=[('cab', (-H, CY1, .5), (H, CY0, 3.0)), ('bumper', (-1.23, 4.3, .5), (1.23, 5.0, .95)), ('pump', (-1.17, BY0, .5), (1.17, CY1, 2.4)), ('body', (-H, BY1 - .42, .5), (H, BY0, 2.45)), ('ladders', (.95, -4.15, 2.36), (1.17, .12, 2.9))], more=dict(water_gun=dict(part='deck_gun', nozzle=[0, 1.24, 3.05])))
from _car import lightbar, five, ten, steel
