"""School bus: long hood, yellow body, high green benches, a stop sign that swings out and a gate on the bumper. The district's name is real, the numbers are invented."""
from _big import *
NAME = 'schoolbus'; COLORS = [('school bus yellow', '#dc9a14', '#15161a'), ('school bus yellow, older', '#c98f24', '#1c1d20')]
CLAIM = dict(like='a full-size school bus with a hood', length=(10.7, 11.9), width=(2.40, 3.20), height=(3.00, 3.35), wheelbase=(6.4, 7.1), source='usual full-size school buses with a hood: 10.8 to 11.8 m long, 2.44 m wide without mirrors, 3.0 to 3.3 m high, 6.4 to 7.0 m wheelbase')
H = 1.22; Y0, Y1 = 2.75, -6.62; HY = 4.42; BLK = ('plastic', '#15161a'); PNT = ('carpaint', 'accent'); INS = (.05, 'plastic', '#c9cdc6'); FARG = ('plastic', '#3b464c')
C = dict(kind='bus', half=H, track=2.06, wheel=(.50, .27), axles=(3.40, -3.40), arch=.57, z0=.46, lock=45, drive_x=-.66, wheel_at=(-.66, 2.32, 1.72), wheel_r=.225, tilt=58, ped=(2.50, 1.12), tub=.66)
def build(K, lod):
    S, B = K.S, K.B; b = K.m('body', lod); hd = K.m('hood', lod); ua = S.ua; L = S.L; W0, W1 = 1.80, 2.52; zf = .98
    hole = lambda T, y: circle(T.ua(y), .51, C['arch'], 26).union(box(T.ua(y) - C['arch'], -1, T.ua(y) + C['arch'], .51)); ar = hole(S, -3.40); arch = unary_union([ar, K.left(ar)]); af = hole(B, 3.40); archf = unary_union([af, K.left(af)])
    n = 11; pitch = .70; ys = [(1.50 - i * pitch, 1.50 - i * pitch - .62) for i in range(n)]; wr = [K.rect(*w, W0, W1, .06) for w in ys]; wl = [K.left(g) for g in wr] + [K.left(K.rect(2.32, 1.58, W0 - .10, W1, .06))]; door = K.rect(2.40, 1.62, .52, 2.56, .03)
    a1 = float(ua(2.40)); ws = shapely.box(-a1, 1.66, a1, 2.56).buffer(-.10, join_style='mitre').buffer(.10, quad_segs=4); ed_ = shapely.box(L - .46, 1.02, L + .46, 2.62).buffer(-.04, join_style='mitre').buffer(.04, quad_segs=3); ew = shapely.box(L - .36, 1.74, L + .36, 2.46).buffer(-.05, join_style='mitre').buffer(.05, quad_segs=3); sw = [shapely.box(L + s * .74 - .20, 1.80, L + s * .74 + .20, 2.46).buffer(-.05, join_style='mitre').buffer(.05, quad_segs=3) for s in (-1, 1)]
    two_ = lambda g: unary_union([g, shapely.affinity.translate(g, -2 * L, 0)]); tail = [shapely.box(L + s * .88 - .09, 1.20, L + s * .88 + .09, 1.62) for s in (-1, 1)]
    if lod == 2: wr, wl, arch, archf = [], [], Polygon(), Polygon()
    cut = [arch, *wr, *wl, door, ws, two_(ed_)] + [two_(g) for g in sw + tail]
    whole = shapely.box(-L, C['z0'], L, 3.08).difference(unary_union(cut)); nose = shapely.box(-1.0, 0, 1.0, 1.44); K.bands(lod, whole.difference(nose), [(9, *PNT)], INS); K.deckpanel(lod, inner=(.02, 'plastic', '#d3d7d0'))
    for g in wr: K.pane(lod, g, split=2.16)
    for g in wl: K.pane(lod, g, split=2.16 if g is not wl[-1] else None)
    if lod < 2: K.pane(lod, ws); [K.pane(lod, g) for g in sw]
    else:
        S.body.panel(b, ws, *FARG, 2, gap=0, edge=0); [S.body.panel(b, g, *FARG, 2, gap=0, edge=0) for g in sw]; g = K.rect(1.50, -6.12, W0, W1, 0); K.stripes(2, g, S, *FARG)
    # black rails along the sides, and the black between the windows
    for z0, z1 in ((.98, 1.045), (1.34, 1.40), (1.68, 1.74)): K.stripes(lod, K.rect(1.56, -6.40, z0, z1, 0), S, *BLK, off=.012) if lod == 0 else K.stripes(lod, K.rect(1.56, -6.40, z0, z1, 0), S, *BLK) if lod == 1 or z0 > 1.2 else None
    # door in two leaves, turning outwards
    for i, (p, q, hy) in enumerate(((2.40, 2.01, 2.40), (2.01, 1.62, 1.62))):
        nm = K.part(f'door_f{i + 1}', (H - .02, hy, 1.5), Z, None, lim=[0, 86] if i == 0 else [-86, 0]); f = K.rect(p - .005, q + .005, .53, 2.55, .02); gl = [K.rect(p - .07, q + .07, .68, 1.40, .04), K.rect(p - .07, q + .07, 1.52, 2.46, .04)]; S.body.panel(K.m(nm, lod), f.difference(unary_union(gl)) if lod < 2 else f, *(BLK if lod < 2 else FARG), lod, gap=0, edge=.04 if lod == 0 else 0, inner=(.04, *BLK) if lod == 0 else None, off=.0 if lod < 2 else .01); [K.glass(lod, S.body, g, nm, off=-.014) for g in gl] if lod < 2 else None
    # emergency door at the back
    e = K.part('door_back', (.45, Y1, 1.8), -Z, None, lim=[0, 95]); m = K.m(e, lod); S.body.panel(m, ed_.difference(ew) if lod < 2 else ed_, *PNT, lod, gap=.006 if lod == 0 else 0, edge=.04 if lod == 0 else 0, inner=(.04, 'plastic', '#c9cdc6') if lod == 0 else None); K.pane(lod, ew, e) if lod < 2 else S.body.panel(m, ew, *FARG, 2, gap=0, edge=0, off=.02)
    if lod == 0: p = S.body.P(L - .34, 1.55)[0]; rbox(m, p[0] - .015, p[0] + .015, p[1] - .035, p[1] - .004, 1.45, 1.65, .01, 'plastic', '#a3241f', along='z', k=1); K.number(m, 'EMERGENCY DOOR', S.body, L, 2.54, .055, 'trim')
    # rear lamps
    for g in tail:
        c = lambda z0, z1: g.intersection(box(-99, z0, 99, z1)).buffer(-.012); K.lamp(lod, S.body, g, 'tail', mirror=False, depth=.03, parts=[(c(1.48, 9), 'turn', .012), (c(1.33, 1.47), 'brake', .012)])
    # warning lamps front and back
    for a0, sg in ((0, 1), (L, -1)):
        for i, k in ((-2, 'red'), (-1, 'turn'), (1, 'turn'), (2, 'red')):
            a = a0 + np.sign(i) * (.64 if abs(i) == 1 else .88); z = 2.80; p, nn = S.body.P(a, z)[0], S.body.N(a, z)[0]
            if lod == 2: q = shapely.box(a - .08, z - .08, a + .08, z + .08); S.body.panel(b, q, 'lamp', LAMP[k], 2, gap=0, edge=0, off=.015); continue
            turned(b, p, [(-.01, .105), (.012, .105), (.016, .092)], (20, 8)[lod], *BLK, axis=nn, inside=(0, 0)); turned(b, p, [(.014, .092), (.026, .06), (.03, 0)], (20, 8)[lod], 'lamp', LAMP[k], axis=nn, inside=(-.05, 0))
            if lod == 0: K.lamps.append(dict(kind=k, point=[round(float(c), 3) for c in p + nn * .03], dir=[0, sg, 0], part='body', flash=int(i > 0)))
    if lod == 0:
        for a in (0, L): K.number(b, 'SCHOOL BUS', S.body, a, 2.80, .125, 'trim')
        for s in (1, -1): K.number(b, 'AMHERST PELHAM REGIONAL', S.body, s * ua(-1.9), 1.535, .13, 'trim'); K.number(b, '42', S.body, s * ua(1.28), 1.19, .13, 'trim'); K.number(b, '42', S.body, L + .88 * s, 1.85 - .75, .10, 'trim') if s > 0 else None
        for y in (1.2, -1.0, -6.0): 
            for s in (1, -1): p = S.body.P(ua(y), 2.70)[0] * [s, 1, 1]; b.box(*sorted((p[0] - s * .006, p[0] + s * .014)), y - .06, y + .06, 2.68, 2.72, 'lamp', LAMP['side'] if y > -5 else LAMP['tail'], 'l' if s > 0 else 'r')
        for x in (-.5, .5): rbox(b, x - .32, x + .32, -2.2, -1.6, 3.155, 3.20, .03, *PNT, along='z', k=1) if x > 0 else rbox(b, -.32, .32, .4, 1.0, 3.155, 3.20, .03, *PNT, along='z', k=1)
    # hood: one piece with the wings, tips forward
    g0 = shapely.box(-.44, .92, .44, 1.34).buffer(-.03, join_style='mitre').buffer(.03, quad_segs=3); la = float(B.ua(HY - .12)); hl = Polygon([(.60, .86), (.92, .87), (.92, 1.04), (.60, 1.03)]).buffer(-.02).buffer(.02, quad_segs=3)
    shape = shapely.box(-B.ua(Y0 + .02), .62, B.ua(Y0 + .02), 1.62).difference(unary_union([archf, g0, hl, K.left(hl)])); shape = shape.intersection(Polygon([(a, float(B.zt(a))) for a in np.linspace(-B.ua(Y0 - .0), B.ua(Y0 - .0), 60)] + [(9, 0), (-9, 0)])); K.bands(lod, shape, [(9, *PNT)], (.016, 'plastic', '#2a2c2e'), B, 'hood')
    B.deck.panel(hd, B.ringp.intersection(box(-2, Y0 + .02, 2, 9)), *PNT, lod, gap=0, edge=0, inner=(.016, 'plastic', '#2a2c2e') if lod == 0 else None)
    KK = K.m; K.m = lambda part, l: KK('hood' if part == 'body' else part, l); grille(K, lod, B.body, g0, dict(kind='slats', n=6, t=.03, depth=.06, slot='plastic', color='#26282a'))
    for g in (hl, K.left(hl)): c = g.centroid; K.lamp(lod, B.body, g, 'head', mirror=False, depth=.07, part='hood', parts=[(g.intersection(box(.80, 0, 9, 9) if c.x > 0 else box(-9, 0, -.80, 9)).buffer(-.014), 'turn', .03)], bulbs=[(np.sign(c.x) * .70, .952, .07, 'head')] if lod == 0 else ())
    K.m = KK
    if lod == 0: K.number(hd, '42', B.body, 0, .78, .001, 'trim') if 0 else None; [rbox(hd, sx * .93 - .06, sx * .93 + .06, 3.0, 3.12, 1.36, 1.42, .02, 'rubber', BLACK, along='x', k=1) for sx in (1, -1)] if 0 else None
    # bumper, tow hooks, crossing gate, plate
    rbox(b, -1.20, 1.20, HY - .06, HY + .16, .50, .78, .05, *BLK, along='x', k=2 if lod == 0 else 1); rbox(b, -1.19, 1.19, Y1 - .16, Y1 + .02, .50, .76, .04, *BLK, along='x', k=2 if lod == 0 else 1)
    if lod < 2:
        gt = K.m(K.part('gate', (1.10, HY + .18, .64), -Z, None, lim=[0, 90]), lod); [pipe(gt, [v(1.10, HY + .185, z), v(-.96, HY + .185, z)], .014, (6, 4)[lod], 'plastic', YEL) for z in (.58, .70)]; rod(gt, v(1.10, HY + .185, .54), v(1.10, HY + .185, .74), .022, (8, 4)[lod], *BLK); rod(gt, v(-.96, HY + .185, .57), v(-.96, HY + .185, .71), .014, (6, 4)[lod], 'plastic', YEL)
        K.plate(b, v(-.95, HY + .20, .64) if 0 else v(0, HY + .215, .64), (0, 1, 0), lod, 'S 4207'); K.plate(b, v(-.80, Y1 - .165, .63), (0, -1, 0), lod, 'S 4207')
    # stop sign on the left
    y, z = 1.95, 1.40; x = -(H + .055); st = K.m(K.part('stop_sign', (-(H + .03), y + .26, z), -Z, None, lim=[0, 90]), lod); T = np.radians(np.arange(22.5, 360, 45)); oc = lambda r, xx: [v(xx, y + r * math.cos(t), z + r * math.sin(t)) for t in T]
    for s in (1, -1): face(st, oc(.23, x - s * .008), -X * s, 'paint', '#e9e9e4'); face(st, oc(.215, x - s * .0095), -X * s, 'paint', '#a81c1c')
    quads(st, [oc(.23, x - .008), oc(.23, x + .008)], 'metal', '#8d9194', smooth=False, inside=v(x, y, z))
    if lod == 0:
        for s in (1, -1): label(st, 'STOP', v(x - s * .011, y, z), Y * -s, Z, .15, '#f1f1ec', 'paint', gap=0); [disc(st, v(x - s * .012, y, z + q * .165), .024, -X * s, 12, 'lamp', LAMP['red']) for q in (1, -1)]
        rbox(b, -(H + .03), -(H - .01), y + .20, y + .32, z - .16, z + .16, .01, *BLK, along='z', k=1); K.lamps.append(dict(kind='red', point=[round(x - .012, 3), y, round(z + .165, 3)], dir=[-1, 0, 0], part='stop_sign', flash=1))
    # mirrors
    K.big_mirror(lod, (H - .05, 2.62, 2.42), v(.22, .22, -.32), (.105, .19))
    if lod < 2:
        for sx in (1, -1): p = v(sx * .98, 4.10, 1.10); q = p + v(sx * .10, .36, .52); pipe(b if 0 else hd, [p, p + v(sx * .02, .22, .42), q], .012, (6, 4)[lod], *BLK); turned(hd, q, [(-.05, .02), (-.02, .10), (.0, .115)], (16, 8)[lod], *BLK, axis=v(0, -1, -.15), inside=(0, 0)); turned(hd, q, [(.0, .112), (.03, .085), (.05, .0)], (16, 8)[lod], 'chrome', '#cfd6da', axis=v(0, -1, -.15), inside=(-.05, 0))
    if lod == 0:
        for sx in (1, -1): f = lambda t, zz: S.body.P(t, zz)[0] + S.body.N(t, zz)[0] * .016; c = sx * .50; pipe(b, [f(c, 1.63), f(c + .08, 1.98)], .010, 6, *BLK); pipe(b, [f(c - .28, 1.80), f(c + .08, 1.98), f(c + .40, 2.14)], .008, 5, 'rubber', BLACK)
        # engine under the hood, seen when it is tipped
        rbox(b, -.30, .30, 2.95, 4.00, .72, 1.18, .05, 'metal', '#5c6064', along='y', k=1); rbox(b, -.20, .20, 3.0, 3.9, 1.18, 1.30, .04, 'metal', '#3a3f42', along='y', k=1); rbox(b, -.42, .42, 4.12, 4.20, .78, 1.28, .02, 'metal', '#2b2d2f', along='x', k=1); turned(b, v(0, 4.08, 1.02), [(-.02, .26), (.02, .26)], 16, 'plastic', '#1a1b1c', axis=Y, inside=(0, 0)); [pipe(b, [v(.30, 3.1 + i * .16, 1.08), v(.42, 3.1 + i * .16, 1.02)], .03, 7, 'metal', '#7a5a44') for i in range(6)]; rod(b, v(.44, 3.0, 1.0), v(.44, 3.98, 1.0), .05, 9, 'metal', '#6d5140'); rbox(b, -.62, -.38, 3.3, 3.8, 1.0, 1.24, .05, 'plastic', '#1b1c1e', along='y', k=1); face(b, [v(-1.1, Y0 + .01, .6), v(1.1, Y0 + .01, .6), v(1.0, Y0 + .01, 1.5), v(-1.0, Y0 + .01, 1.5)], Y, *BLK)
        [b.box(sx * .42 - .05, sx * .42 + .05, 2.6, HY, .56, .70, 'metal', '#232527') for sx in (1, -1)]
    # inside
    fl = ('rubber', '#2f3230')
    if lod < 2:
        b.box(-H + .05, .46, 1.56, 2.70, zf - .04, zf, *fl, 'dlrfb'); b.box(-H + .05, H - .05, Y1 + .06, 1.56, zf - .04, zf, *fl, 'dlrfb')
        for i, z in enumerate((.56, .77)): b.box(.46, H - .06, 1.66 if i == 0 else 1.60, 2.42, z - .02, z, *fl, 'dlrfb') if i == 0 else b.box(.46, .82, 1.60, 2.42, .56, z, *fl, 'dlfb')
        b.box(.44, .46, 1.60, 2.42, .77, zf, *fl, 'dlfb'); b.box(.46, H - .06, 1.57, 1.60, .56, zf, *fl, 'dlrf'); K.wheelbox(lod, -3.40, .60, zf, .62, H - .05, 1.12, '#2f3230')
        face(b, [v(x_, Y0 - .06, z_) for x_, z_ in ((-1.1, zf), (.46, zf), (.46, 1.62), (-1.1, 1.62))], -Y, 'plastic', '#2c2e31')
        for sx in (1, -1): face(b, [v(sx * (H - .062), y_, z_) for y_, z_ in ((1.54, zf), (Y1 + .1, zf), (Y1 + .1, 1.76), (1.54, 1.76))], -X * sx, 'metal', '#b9c0b4')
    st_ = []; zs = zf + .46
    for i in range(11):
        yy = .98 - i * .675
        for sx in (1, -1):
            if lod < 2: bench(b, sx * .665, yy, zs, .98, lod, '#26382c', '#3f5d48', back=.60, ang=6, rail=False, cush=1)
            st_ += [(sx * (.665 + q), yy, zs) for q in (.24, -.24)]
        if lod == 0: [rod(b, v(sx * .24, yy, zf), v(sx * .24, yy, zs - .08), .014, 6, 'metal', '#2b2d2f') for sx in (1, -1)]
    if lod < 2:
        [rbox(b, *sorted((sx * .20, sx * 1.12)), 1.38, 1.44, zf + .1, zf + 1.02, .03, 'fabric', '#3f5d48', along='x', k=1) for sx in (1, -1)]; seat(b, C['drive_x'], 1.80, 1.46, .50, lod, '#2f3336', back=.64, rec=8, trim='#26282a'); rod(b, v(-.66, 1.84, zf), v(-.66, 1.84, 1.28), .10, (12, 5)[lod], *BLK); desk(K, lod, -1.12, .30, 2.44, Y0 - .06, 1.54, zf)
    if lod == 0:
        pipe(b, curve([v(.52, 2.36, .80), v(.52, 2.36, 1.60), v(.52, 1.72, 1.85), v(.52, 1.62, zf)], 4), .015, 7, 'metal', '#b9bdbf'); rod(b, v(.42, 2.2, 1.0), v(.30, 2.05, 1.62), .013, 7, 'metal', '#8d9194'); rod(b, v(.30, 2.05, 1.62), v(.30, 2.05, 1.70), .018, 8, *BLK)
        for sx in (1, -1): loft(b, [[v(sx * a, y_, z_) for a, z_ in ((H - .10, 2.62), (H - .28, 2.86), (H - .34, 2.96), (H - .10, 2.96))] for y_ in (1.4, -6.4)], 'plastic', '#d3d7d0', smooth=False)
        for y_ in np.arange(1.0, -6.3, -1.4): b.box(-.12, .12, y_ - .12, y_ + .12, 3.005, 3.02, 'lamp', '#eef0ea', 'u')
        face(b, [v(-.30, 2.56, 2.66), v(.30, 2.56, 2.66), v(.30, 2.56, 2.82), v(-.30, 2.56, 2.82)], -Y, 'chrome', '#cfd6da'); face(b, [v(-.31, 2.565, 2.65), v(.31, 2.565, 2.65), v(.31, 2.565, 2.83), v(-.31, 2.565, 2.83)], Y, *BLK)
    K.liners(lod); hs = [box(x0, y_ - .60, x1, y_ + .60) for y_ in C['axles'] for x0, x1 in ((-2, -.66), (.66, 2))]; K.under(lod, .56, 2.72, Y1 + .04, H - .05, hs + [box(.44, 1.55, 2, 2.8)])
    K.dual(lod, steel, '#d9d5c4' if 0 else '#c9cbc6', .29)
    if lod == 0: rod(b, v(-.9, -5.0, .50), v(-.9, Y1 - .12, .48), .05, 10, 'metal', '#6d5140', False); disc(b, v(-.9, Y1 - .10, .48), .046, -Y, 10, 'plastic', '#0a0a0b')
    K.st = st_
def vehicle():
    S = boxshell(H, Y0, Y1, C['z0'], 3.08, [(.46, 0), (1.5, 0), (2.5, .10), (3.08, .20)], [(.46, .0), (2.5, .0), (3.08, .10)], [(.46, .0), (1.74, 0), (2.55, .035), (3.08, .08)], roll=.24, crown=.09, r0=.16, r1=.10, bow=.05, tail=.02, C=C)
    B = boxshell(1.20, HY, 1.6, .62, 1.62, [(.6, .0), (.86, .0), (1.05, .03), (1.35, .08), (1.6, .16)], [(.6, 0), (1.6, 0)], [(.6, .02), (.8, 0), (1.05, .01), (1.13, .05), (1.18, .15), (1.24, .235), (1.4, .26), (1.6, .29)], roll=.10, r0=.34, r1=.10, bow=.16, C=C, top=[(HY + .2, 1.42), (HY - .2, 1.46), (2.7, 1.60), (1.6, 1.62)], crowns=[(HY, .03), (1.6, .06)], lb=[.80, .95, 1.05, 1.10, 1.14, 1.18, 1.22, 1.27, 1.34, 1.40, 1.45, 1.50, 1.55, 1.58])
    K = Big(NAME, __doc__.strip(), C, S); K.B = B; K.part('hood', (0, HY - .10, .70), -X, None, lim=[0, 60])
    for l in range(3): build(K, l)
    f = lambda i, p: dict(name=f'seat_{i + 1}', point=p, facing=[0, 1, 0], pose='chair', driver=False)
    return K.finish(seats=[dict(name='driver', point=(C['drive_x'], 1.80, 1.46), facing=[0, 1, 0], pose='truck', driver=True)] + [f(i, p) for i, p in enumerate(K.st)], pedals=(C['ped'][0], zf_ := 1.02), standing=0, stand=dict(right=[1.75, 2.0, 0], left=[-1.8, 2.0, 0]), doors=[dict(seat='driver', part='door_f1')], exhaust=[dict(point=[-.9, Y1 - .12, .48], dir=[0, -1, 0])], front_parts=['hood', 'gate'], boxes=[('body', (-H, Y1 - .16, .46), (H, Y0, 3.18)), ('hood', (-1.20, Y0, .5), (1.20, HY + .2, 1.6))])
