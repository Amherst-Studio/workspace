"""Compact hatchback: five doors, short nose, tall roof and a steep tail. The car of students."""
from _car import *
NAME = 'hatchback'; COLORS = [('faded red', '#a03a30', '#a03a30'), ('pale blue', '#7f9db0', '#7f9db0'), ('white', '#d6d5cd', '#d6d5cd'), ('dark green', '#2c4a3c', '#2c4a3c'), ('mustard', '#b98d2c', '#b98d2c'), ('grey', '#6c7072', '#6c7072')]
CLAIM = dict(like='a compact five-door hatchback of about 2010', length=(4.15, 4.25), width=(2.00, 2.16), height=(1.45, 1.50), wheelbase=(2.55, 2.61), source='published sizes of a common 2010 compact five-door: 4.20 m long, 1.786 m wide without mirrors, 1.48 m high, wheelbase 2.578 m, track 1.539 / 1.514 m, tyre 205/55R16')
CARD = ('#4a4d52', '#34363a', '#6a7076')
def spec():
    return dict(fine=True, half=.877, track=1.5265, wheel=(.316, .205), axles=(1.289, -1.289), arch=.348, archup=.012, flare=.014, z0=.14, sill=.265, bumper=.60, drive='f', lock=38, tub2=.62, step=(.16, .085), cabstep=(.22, .15), roll=.07, roofroll=.075, bulge=.022,
        plan=[(0, 2.17), (.40, 2.14), (.635, 2.06), (.765, 1.91), (.839, 1.66), (.870, 1.32), (.877, .8), (.877, -.8), (.870, -1.35), (.853, -1.70), (.810, -1.89), (.70, -1.985), (.40, -2.022), (0, -2.03)],
        side=[(.14, .080), (.19, .048), (.26, .020), (.35, .006), (.50, 0), (.62, .002), (.72, .009), (.82, .020), (.92, .036), (1.04, .058), (1.12, .078)], front=[(.14, .13), (.20, .070), (.26, .030), (.36, .006), (.46, 0), (.55, .012), (.62, .032), (.70, .072), (.80, .135)], rear=[(.14, .15), (.21, .085), (.31, .025), (.44, 0), (.56, .002), (.63, .012), (.69, .034), (.86, .040), (.98, .058), (1.08, .095)],
        lines=[dict(z=[(1.9, .715), (1.3, .800), (.6, .850), (-.3, .905), (-1.2, .965), (-1.9, 1.010)], h=[(1.9, 0), (1.45, .007), (.6, .011), (-1.4, .012), (-1.9, .003)], up=.07, dn=.20), dict(z=[(.95, .335), (-.95, .415)], h=[(.98, 0), (.55, .010), (-.45, .011), (-.98, 0)], up=.20, dn=.06)],
        top=[(2.17, .700), (1.95, .775), (1.6, .852), (1.2, .920), (.9, .956), (.4, .978), (-.5, 1.000), (-1.2, 1.028), (-1.7, 1.055), (-2.03, 1.070)], crown=[(-2.03, .010), (-1.5, .018), (.9, .055), (1.6, .060), (2.17, .030)], decklines=[([(.9, .50), (2.1, .33)], .009, .09, 1.0, 2.10)],
        belt=[(0, .97, .968), (.42, .935, .962), (.685, .79, .952), (.775, .50, .950), (.795, -.2, .968), (.785, -1.05, 1.005), (.735, -1.66, 1.050), (.46, -1.915, 1.070), (0, -1.965, 1.075)], roof=[(0, .20, 0), (.34, .17, 0), (.525, .08, 0), (.575, -.08, 0), (.595, -.6, 0), (.585, -1.20, 0), (.55, -1.56, 0), (.36, -1.66, 0), (0, -1.69, 0)], roofline=[(.20, 1.397), (-.05, 1.438), (-.45, 1.467), (-.85, 1.468), (-1.30, 1.448), (-1.69, 1.400)], roofcrown=.052, H=.42, kA=2, back=dict(w=.57, b0=.04, top=.05), header=.035, pillar=.03,
        hood_w=[(.745, .5), (.74, 1.4), (.70, 1.85), (.56, 2.3)], cowl_w=.63, prepare=prepare, floor=.26, firewall=.95, cabin_back=-1.34, dash=(.58, .93), drive_x=-.36, wheel_at=(-.36, .40, .85), console=(-.34, .60, .26, .48), inside=('#33363a', '#3d4044', '#5f666e', '#b5b3aa'), posts=[-.17],
        dlo=dict(trim=('plastic', '#141517'), w=.016, outline=[(.715, .968), (-.02, 1.350), (-.17, 1.375), (-.62, 1.385), (-1.05, 1.360), (-1.35, 1.285), (-1.50, 1.140), (-1.38, 1.060), (-.60, 1.000), (-.17, .982)]), handle=('carpaint', 'accent'), win_r=.024,
        doors=[(('f', .88, -.17, .265, [(.575, .982), (-.02, 1.340), (-.125, 1.362), (-.125, .990)], 'front', CARD), dict(zb=.865)), (('r', -.17, -1.18, .265, [(-.205, .995), (-.205, 1.365), (-.62, 1.374), (-1.03, 1.350), (-1.09, 1.320), (-1.09, 1.040)], 'front', CARD), dict(zb=.910))],
        seats=[('driver', -.36, -.07, .50, .49, 'single'), ('front', .36, -.07, .50, .49, 'single'), ('back', 0, -.88, .53, 1.18, 'bench')], seatback=.56, door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('back_1', 'door_rl'), ('back_2', 'door_rr')], exhaust=[dict(point=[-.45, -1.99, .21], dir=[0, -1, -.1])],
        parts=dict(hood=((0, 1.02, .98), (1, 0, 0), dict(lim=[0, 58])), hatch=((0, -1.66, 1.42), (-1, 0, 0), dict(lim=[0, 80]))))
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.012: poly(*p, r=r, k=3); L = S.L
    # head lamps: broad at the grille end, drawn out to a point up the wing
    a1 = float(ua(1.62)); lamp = q((.43, .622), (.47, .690), (.74, .715), (a1 - .12, .775), (a1, .838), (a1 - .06, .760), (a1 - .24, .668), (.62, .600), r=.012)
    turn_ = lamp.intersection(box(a1 - .22, 0, 9, 9)).buffer(-.012); brow = lamp.difference(shapely.affinity.translate(lamp, 0, -.015)).intersection(box(.48, 0, a1 - .23, 9)).buffer(-.002)
    fog = q((.62, .265), (.78, .275), (.79, .385), (.70, .390), r=.025)
    C['front_end'] = dict(lamp_y=1.55, lamps=[(lamp, 'head', dict(parts=[(turn_, 'turn', .035), (brow, 'white', .022)], bulbs=[(.555, .652, .038, 'head'), (.70, .672, .030, 'head')], depth=.062, bucket='#83888b')), (fog, 'head', dict(bulbs=[(.715, .325, .028, 'head')], depth=.05, bucket='#191a1c'))],
        grilles=[(q((-.37, .628), (.37, .628), (.42, .682), (-.42, .682), r=.012), dict(kind='slats', n=1, slot='chrome', color='#b4b8ba', t=.012)),
                 (q((-.34, .215), (.34, .215), (.50, .470), (.40, .515), (-.40, .515), (-.50, .470), r=.022), dict(kind='slats', n=4, slot='plastic', color='#26282b', t=.011, frame=('plastic', '#101113')))])
    # tail lamps: from the corner of the hatch forwards along the shoulder, to a point
    t1 = float(ua(-1.60)); tail = q((t1, 1.020), (L - .66, 1.045), (L - .47, 1.015), (L - .45, .860), (L - .60, .790), (L - .84, .815), (float(ua(-1.84)), .930), r=.022)
    up = lambda d: tail.intersection(shapely.affinity.translate(tail, 0, d)).buffer(-.008)
    C['sideglass'] = [S.side_poly([(-1.165, 1.062), (-1.165, 1.300), (-1.29, 1.268), (-1.43, 1.150), (-1.34, 1.085)], .025)]
    C['rear_end'] = dict(bumper=.60, part='hatch', cabpart='hatch', lamps=[(tail, 'tail', dict(parts=[(up(.11), 'brake', .018), (tail.intersection(box(L - .80, .868, L - .50, .915)).buffer(-.003), 'turn', .022), (tail.intersection(box(L - .76, 0, L - .50, .845)).buffer(-.004), 'reverse', .022)], depth=.05, bucket='#4a0f12'))],
        lid=lambda S: S.wrap(L - .43, L + .43, .630), deck=lambda S: box(-.60, -9, .60, -1.86), hatch=lambda S: shapely.box(S.cu[-1] - .625, -.05, S.cu[-1] + .625, S.H - .022))
def emblem(m, p, out, r=.042):
    """A plain ring with a bar: no maker's mark."""
    p = np.asarray(p, float); out = unit(out); r_ = unit(np.cross(Z, out)); u = np.cross(out, r_); T = np.arange(20) * math.pi / 10; g = lambda f, d: [p + out * d + (r_ * math.cos(t) + u * math.sin(t)) * r * f for t in T]; quads(m, [g(1, 0), g(1, .007), g(.82, .011), g(.74, .006)], 'chrome', '#c9cdcf', inside=p - out * .1); face(m, g(.74, .006), out, 'plastic', '#17181b'); face(m, [p + out * .0075 + r_ * a * r * .72 + u * b * r * .13 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], out, 'chrome', '#c9cdcf')
def cargo(b, S):
    w, z, y0, y1, zt = .465, .44, -1.30, -1.90, .98; cl = ('fabric', '#2a2b2d')
    face(b, [v(-.56, y0 + .02, zt), v(.56, y0 + .02, zt), v(.54, -1.84, zt + .03), v(-.54, -1.84, zt + .03)], Z, *cl); face(b, [v(-.56, y0 + .02, zt - .012), v(.56, y0 + .02, zt - .012), v(.54, -1.84, zt + .018), v(-.54, -1.84, zt + .018)], -Z, *cl)
    face(b, [v(-.70, y0 + .06, .28), v(.70, y0 + .06, .28), v(.62, y0 - .02, .93), v(-.62, y0 - .02, .93)], -Y, *cl); face(b, [v(-w - .14, y0 + .02, z), v(w + .14, y0 + .02, z), v(w + .14, y1, z), v(-w - .14, y1, z)], Z, 'fabric', '#232425'); face(b, [v(-w - .14, y1, z), v(w + .14, y1, z), v(w + .14, y1, .63), v(-w - .14, y1, .63)], Y, 'plastic', '#1b1c1e')
    for sx in (1, -1): face(b, [v(sx * (w + .14), y0, z), v(sx * (w + .14), y1, z), v(sx * (w + .14), y1, .92), v(sx * (w + .14), y0, .92)], -X * sx, 'plastic', '#3a3c3f')
def extra(K, lod):
    K.mirror2(lod, .66, .985); b = K.m('body', lod); S = K.S; B = S.body; h = K.m('hatch', lod)
    if lod == 2: return
    K.plate(h, B.P(S.L, .775)[0] + v(0, -.004, 0), (0, -1, .05), lod); K.plate(b, B.P(0, .560)[0] + v(0, .014, 0), (0, 1, 0), lod)
    # spoiler over the back window
    ys = np.linspace(-.52, .52, (9, 5)[lod]); sp = []
    for x in ys:
        k = 1 - (x / .56) ** 4; y = -1.56 - .03 * k; z = float(S.roof.P(x, y)[0, 2]); e = float(S.roof.P(x, -1.66)[0, 2])
        sp.append([v(x, y, z - .004), v(x, -1.68 - .04 * k, e + .008), v(x, -1.775 - .05 * k, e - .022), v(x, -1.70 - .03 * k, e - .040), v(x, -1.62, e - .030)])
    loft(h, sp, 'carpaint', 'accent')
    if lod: return
    low = S.wrap(S.L - .66, S.L + .66, .14, .29).buffer(-.02).buffer(.02); B.panel(b, low, 'plastic', '#17181a', 0, gap=0, edge=.012, off=.010)
    rod(b, (-.45, -1.82, .215), (-.45, -1.985, .205), .028, 12, 'chrome', '#8a8e91', False); disc(b, (-.45, -1.965, .207), .026, (0, -1, 0), 12, 'plastic', '#0a0a0b')
    for x0, x1 in ((S.L - .62, S.L - .46),): B.panel(b, box(x0, .405, x1, .435), 'lamp', LAMP['tail'], 0, gap=0, edge=.006, off=.006, mirror=False); B.panel(b, box(2 * S.L - x1, .405, 2 * S.L - x0, .435), 'lamp', LAMP['tail'], 0, gap=0, edge=.006, off=.006)
    emblem(b, B.P(0, .725)[0] + v(0, .012, 0), (0, 1, .45), .040); emblem(h, B.P(S.L, .945)[0], (0, -1, .06), .040); cargo(b, S)
    G = S.cab; hi = K.bl.bounds[3]; e = float(S.roof.P(0, -1.66)[0, 2]); face(h, [v(a, -1.828, e + z) for a, z in ((-.09, -.028), (.09, -.028), (.09, -.018), (-.09, -.018))], -Y, 'lamp', LAMP['brake'])
    p = G.P(S.cu[-1], .07)[0]; q = G.P(S.cu[-1] - .36, .12)[0]; rod(h, p + v(0, -.014, 0), q + v(0, -.014, 0), .006, 5, 'rubber', BLACK); rod(h, p + v(0, .0, 0), p + v(0, -.02, 0), .016, 8, 'plastic', BLACK)
    r = S.roof.P(0, -1.38)[0]; rod(b, r + v(0, 0, -.004), r + v(0, -.03, .012), .016, 8, 'plastic', BLACK); rod(b, r + v(0, -.01, .006), r + v(0, -.24, .045), .0038, 6, 'rubber', BLACK)
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), spokes(5, split=.36, w=(.27, .19), dish=.034, root=.24), '#aeb3b6', .212, extra)
