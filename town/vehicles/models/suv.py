"""Compact crossover: five doors, a rising belt line, roof rails and black plastic round the wheels. School runs, ski racks, muddy boots."""
from _car import *
NAME = 'suv'; COLORS = [('dark grey', '#3c4043', '#3c4043'), ('white', '#dcdcd7', '#dcdcd7'), ('forest green', '#2d4537', '#2d4537'), ('deep red', '#6a1c1e', '#6a1c1e'), ('sky blue', '#6e8ea4', '#6e8ea4'), ('sand', '#a89a80', '#a89a80')]
CLAIM = dict(like='a compact crossover sport utility of about 2012', length=(4.48, 4.58), width=(2.04, 2.18), height=(1.63, 1.68), wheelbase=(2.59, 2.65), source='published sizes of a common 2012 compact crossover: 4.529 m long, 1.819 m wide without mirrors, 1.654 m high, wheelbase 2.619 m, track 1.565 m, ground clearance 0.17 m, tyre 225/65R17')
CARD = ('#57595b', '#3b3d40', '#77797a'); PL = ('plastic', '#26282a'); SKID = ('metal', '#8f9396')
def spec():
    return dict(fine=True, half=.8815, track=1.565, wheel=(.362, .225), axles=(1.3095, -1.3095), arch=.395, archup=.016, flare=.014, z0=.17, sill=.385, bumper=.70, drive='fr', lock=36, tub=.52, tub2=.63, step=(.197, .104), cabstep=(.29, .20), k1=3.8, roll=.075, roofroll=.072, bulge=.020,
        plan=[(0, 2.221), (.40, 2.193), (.645, 2.120), (.784, 1.975), (.856, 1.743), (.878, 1.375), (.8815, .8), (.8815, -.9), (.876, -1.54), (.860, -1.915), (.822, -2.123), (.716, -2.227), (.418, -2.263), (0, -2.271)],
        side=[(.17, .080), (.25, .042), (.34, .015), (.46, .004), (.60, 0), (.76, .002), (.88, .012), (1.00, .028), (1.14, .056), (1.26, .082)], front=[(.17, .14), (.24, .075), (.32, .030), (.42, .006), (.55, 0), (.68, .008), (.78, .026), (.86, .058), (.96, .13)], rear=[(.17, .15), (.25, .080), (.36, .025), (.50, 0), (.70, .002), (.80, .014), (.90, .032), (1.05, .046), (1.16, .064), (1.26, .095)],
        lines=[dict(z=[(2.0, .875), (1.2, .915), (-.2, .955), (-1.4, 1.035), (-2.15, 1.085)], h=[(2.0, 0), (1.55, .007), (.8, .011), (-1.7, .012), (-2.15, .003)], up=.07, dn=.21), dict(z=[(.95, .470), (-.95, .545)], h=[(.98, 0), (.55, .010), (-.55, .012), (-.98, 0)], up=.20, dn=.06)],
        top=[(2.24, .862), (2.0, .945), (1.6, 1.018), (1.2, 1.064), (.9, 1.090), (.4, 1.110), (-.8, 1.150), (-1.8, 1.188), (-2.29, 1.200)], crown=[(-2.29, .010), (-1.8, .016), (.9, .062), (1.6, .066), (2.24, .032)], decklines=[([(.9, .55), (2.15, .40)], .011, .10, 1.0, 2.15)],
        belt=[(0, 1.07, 1.090), (.43, 1.035, 1.082), (.70, .875, 1.068), (.785, .58, 1.070), (.80, -.2, 1.103), (.795, -1.15, 1.148), (.762, -1.90, 1.186), (.50, -2.155, 1.198), (0, -2.20, 1.202)], roof=[(0, .36, 0), (.35, .33, 0), (.54, .24, 0), (.595, .08, 0), (.62, -.5, 0), (.61, -1.40, 0), (.57, -1.84, 0), (.38, -1.94, 0), (0, -1.97, 0)], roofline=[(.36, 1.560), (.05, 1.600), (-.45, 1.625), (-1.0, 1.622), (-1.55, 1.595), (-1.97, 1.545)], roofcrown=.050, H=.50, kA=2, back=dict(w=.575, b0=.05, top=.075), header=.038, pillar=.036,
        hood_w=[(.77, .5), (.77, 1.5), (.74, 2.0), (.63, 2.4)], cowl_w=.645, prepare=prepare, floor=.40, firewall=1.05, cabin_back=-1.36, dash=(.65, 1.065), dash_deep=.33, drive_x=-.38, wheel_at=(-.38, .46, .995), tilt=26, console=(-.36, .66, .40, .65), inside=('#3a3b3d', '#46484b', '#74716a', '#c4c0b5'), posts=[-.20],
        dlo=dict(trim=('plastic', '#121314'), w=.018, outline=[(.815, 1.088), (.14, 1.536), (-.14, 1.566), (-.75, 1.574), (-1.25, 1.555), (-1.55, 1.505), (-1.80, 1.400), (-1.66, 1.265), (-1.20, 1.182), (-.20, 1.122)]), handle=('carpaint', 'accent'), win_r=.028,
        bumper_skin=PL, rbumper_skin=('carpaint', 'accent'), rbumper_split=.555, sill_skin=PL, lip=PL, lipout=.014, nose_split=.56,
        doors=[(('f', .88, -.20, .385, [(.665, 1.108), (.13, 1.522), (-.145, 1.546), (-.145, 1.132)], 'front', CARD), dict(zb=.985)), (('r', -.20, -1.20, .385, [(-.245, 1.138), (-.245, 1.548), (-.72, 1.550), (-1.08, 1.535), (-1.105, 1.188)], 'front', CARD), dict(zb=1.025))],
        seats=[('driver', -.38, -.07, .68, .51, 'single', 20), ('front', .38, -.07, .68, .51, 'single', 20), ('back', 0, -.91, .70, 1.22, 'bench', 22)], seatback=.59, door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('back_1', 'door_rl'), ('back_2', 'door_rr')], exhaust=[dict(point=[.52, -2.26, .28], dir=[0, -1, -.1])],
        parts=dict(hood=((0, 1.12, 1.10), (1, 0, 0), dict(lim=[0, 56])), hatch=((0, -1.94, 1.58), (-1, 0, 0), dict(lim=[0, 84]))))
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.016: poly(*p, r=r, k=3); L = S.L
    # head lamps: slim, set high and pulled back along the wing
    a1 = float(ua(1.66)); lamp = q((.50, .818), (.515, .878), (a1 - .14, .930), (a1, .962), (a1 - .04, .895), (a1 - .18, .842), (.70, .795), r=.018)
    turn_ = lamp.intersection(box(a1 - .24, 0, 9, 9)).buffer(-.012); brow = lamp.difference(shapely.affinity.translate(lamp, 0, -.017)).intersection(box(.55, 0, a1 - .25, 9)).buffer(-.002)
    fog = circle(.70, .455, .048, 18)
    C['front_end'] = dict(lamp_y=1.66, lamps=[(lamp, 'head', dict(parts=[(turn_, 'turn', .034), (brow, 'white', .020)], bulbs=[(.615, .842, .032, 'head'), (.735, .858, .032, 'head')], depth=.058, bucket='#7d8285')), (fog, 'head', dict(bulbs=[(.70, .455, .033, 'head')], depth=.05, bucket='#191a1c'))],
        grilles=[(q((-.36, .635), (.36, .635), (.45, .845), (-.45, .845), r=.03), dict(kind='slats', n=2, slot='chrome', color='#b4b8ba', t=.026, frame=('chrome', '#c4c8ca'))),
                 (q((-.42, .300), (.42, .300), (.50, .500), (-.50, .500), r=.02), dict(kind='mesh', n=3, nx=12, t=.009, depth=.06))])
    C['sideglass'] = [S.side_poly([(-1.245, 1.215), (-1.225, 1.520), (-1.52, 1.480), (-1.70, 1.400), (-1.60, 1.285)], .035)]
    # tail lamps: upright at the corners, their tops reaching forwards under the glass
    tail = q((float(ua(-1.98)), 1.150), (L - .56, 1.170), (L - .46, 1.130), (L - .465, .835), (L - .60, .815), (L - .65, 1.040), (float(ua(-2.10)), 1.085), r=.022)
    cut = lambda x0, z0, x1, z1: tail.intersection(box(x0, z0, x1, z1)).buffer(-.006)
    C['rear_end'] = dict(bumper=.73, part='hatch', cabpart='hatch', lamps=[(tail, 'tail', dict(parts=[(cut(0, 1.045, L - .48, 9), 'brake', .018), (cut(L - .61, .945, L - .48, 1.02), 'turn', .022), (cut(L - .61, 0, L - .48, .925), 'reverse', .022)], depth=.05, bucket='#4a0f12'))],
        lid=lambda S: S.wrap(L - .44, L + .44, .745), deck=lambda S: box(-.62, -9, .62, -2.09), hatch=lambda S: shapely.box(S.cu[-1] - .655, -.05, S.cu[-1] + .655, S.H - .022))
def emblem(m, p, out, r=.046):
    """A plain chrome shield: no maker's mark."""
    p = np.asarray(p, float); out = unit(out); r_ = unit(np.cross(Z, out)); u = np.cross(out, r_); O = [(-1, .75), (0, 1), (1, .75), (.8, -.35), (0, -1), (-.8, -.35)]; g = lambda f, d: [p + out * d + (r_ * a + u * b) * r * f for a, b in O]; quads(m, [g(1, 0), g(1, .007), g(.78, .011)], 'chrome', '#c9cdcf', False, inside=p - out * .1); face(m, g(.78, .011), out, 'plastic', '#17181b')
def cargo(b, S):
    w, z, y0, y1 = .42, .70, -1.36, -2.16; cl = ('fabric', '#2b2d30')
    face(b, [v(-w - .2, y0, z), v(w + .2, y0, z), v(w + .2, y1, z), v(-w - .2, y1, z)], Z, *cl); face(b, [v(-.74, y0 + .05, .42), v(.74, y0 + .05, .42), v(.66, y0 - .07, 1.12), v(-.66, y0 - .07, 1.12)], -Y, *cl); face(b, [v(-w - .15, y1, z), v(w + .15, y1, z), v(w + .15, y1, .745), v(-w - .15, y1, .745)], Y, 'plastic', '#26282a')
    for sx in (1, -1): face(b, [v(sx * (w + .19), y0, z), v(sx * (w + .17), -2.10, z), v(sx * (w + .12), -2.06, 1.12), v(sx * (w + .19), y0, 1.10)], -X * sx, 'plastic', '#46484b'); face(b, [v(sx * (w + .19), y0, 1.10), v(sx * .76, y0, 1.10), v(sx * .72, -2.02, 1.12), v(sx * (w + .12), -2.06, 1.12)], Z, 'plastic', '#46484b')
def extra(K, lod):
    K.mirror2(lod, .66, 1.085, size=(.096, .080, .082), reach=.052); b = K.m('body', lod); S = K.S; B = S.body; h = K.m('hatch', lod); zs = K.zs + .016; A = K.C['arch']
    if lod == 0:
        for y in K.C['axles']:                                                                                        # the wide black arches
            c = lambda r: circle(S.ua(y), zs, r, 30); band(K, lod, c(A + .078).difference(c(A + .006)).intersection(box(S.ua(y) - 1, K.C['sill'] - .08, S.ua(y) + 1, 9)), *PL)
    for sx in (1, -1):                                                                                               # roof rails
        ys = [.10, -.03, -.35, -.95, -1.45, -1.70, -1.82]; lift = [.004, .034, .046, .050, .046, .034, .004]; P = [v(sx * .515, y, float(S.roof.P(.515, y)[0, 2]) + l) for y, l in zip(ys, lift)]
        if lod < 2: pipe(b, curve(P, 3) if lod == 0 else P, .015, (8, 4)[lod], 'metal', '#8f9396', flat=1.6)
        if lod == 0: [rod(b, v(p[0], p[1], float(S.roof.P(.515, p[1])[0, 2]) - .008), p, .019, 8, 'plastic', DARK) for p in (P[1], P[3], P[5])]
    if lod == 2: return
    K.plate(h, B.P(S.L, .900)[0] + v(0, -.006, 0), (0, -1, .17), lod); K.plate(b, B.P(0, .558)[0] + v(0, .018, 0), (0, 1, 0), lod)
    sp = []                                                                                                          # spoiler over the back window
    for x in np.linspace(-.54, .54, (9, 5)[lod]):
        k = 1 - (x / .58) ** 4; y = -1.84 - .02 * k; z = float(S.roof.P(x, y)[0, 2]); e = float(S.roof.P(x, -1.93)[0, 2])
        sp.append([v(x, y, z - .004), v(x, -1.96 - .04 * k, e + .006), v(x, -2.045 - .045 * k, e - .028), v(x, -1.98 - .02 * k, e - .046), v(x, -1.90, e - .034)])
    loft(h, sp, 'carpaint', 'accent')
    if lod: return
    B.panel(b, box(S.L - .42, .30, S.L + .42, .385), *SKID, 0, gap=0, edge=.010, off=.018)                             # skid plates
    B.panel(b, box(-.40, .215, .40, .275), *SKID, 0, gap=0, edge=.012, off=.012)
    B.panel(b, box(S.L - .38, .722, S.L + .38, .740), 'chrome', '#b9bdc0', 0, gap=0, edge=.008, off=.006)
    for x in (S.L - .66, S.L + .57): B.panel(b, box(x, .595, x + .09, .628), 'lamp', LAMP['tail'], 0, gap=0, edge=.006, off=.006)
    rod(b, (.52, -2.06, .285), (.52, -2.268, .275), .034, 12, 'chrome', '#8a8e91', False); disc(b, (.52, -2.248, .276), .032, (0, -1, 0), 12, 'plastic', '#0a0a0b')
    emblem(b, B.P(0, .742)[0] + v(0, .022, 0), (0, 1, .15)); emblem(h, B.P(S.L, 1.075)[0], (0, -1, .06), .040); cargo(b, S)
    hi = K.bl.bounds[3]; e = float(S.roof.P(0, -1.93)[0, 2]); face(h, [v(a, -2.092, e + z) for a, z in ((-.09, -.030), (.09, -.030), (.09, -.020), (-.09, -.020))], -Y, 'lamp', LAMP['brake'])
    G = S.cab; p = G.P(S.cu[-1], .09)[0]; q = G.P(S.cu[-1] - .38, .15)[0]; rod(h, p + v(0, -.014, 0), q + v(0, -.014, 0), .006, 5, 'rubber', BLACK); rod(h, p, p + v(0, -.02, 0), .018, 8, 'plastic', BLACK)
    r = S.roof.P(0, -1.66)[0]; loft(b, [[r + v(a, y, z) for a, y, z in ((.022, .07, -.004), (-.022, .07, -.004), (-.028, -.09, -.004), (.028, -.09, -.004))], [r + v(a, y, z) for a, y, z in ((.003, -.035, .040), (-.003, -.035, .040), (-.006, -.082, .042), (.006, -.082, .042))]], 'carpaint', 'accent')
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), spokes(5, w=(.36, .30), dish=.040, bevel=.55, root=.24), '#9fa4a7', .2245, extra)
