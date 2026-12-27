"""Station wagon with all-wheel drive: long roof, five doors, roof rails, dark cladding low down. The professors' car."""
from _car import *
from sedan import emblem
NAME = 'wagon'; COLORS = [('dark green', '#25402f', '#25402f'), ('blue grey', '#5b6e7c', '#5b6e7c'), ('white', '#dcdcd6', '#dcdcd6'), ('maroon', '#5a1f26', '#5a1f26'), ('sand, old', '#a39474', '#a39474')]
CLAIM = dict(like='a mid-size all-wheel-drive station wagon of about 2012', length=(4.74, 4.84), width=(2.04, 2.18), height=(1.59, 1.64), wheelbase=(2.72, 2.77), source='published sizes of a common 2012 mid-size all-wheel-drive wagon: 4.79 m long, 1.82 m wide without mirrors, 1.615 m high with roof rails, wheelbase 2.745 m, track 1.53 m, ground clearance 0.213 m, tyre 225/60R17')
CARD = ('#6a6256', '#3f4144', '#8a8272'); PL = ('plastic', '#2a2c2e')
def spec():
    return dict(fine=True, half=.886, track=1.53, wheel=(.351, .225), axles=(1.3725, -1.3725), arch=.384, archup=.014, flare=.012, z0=.213, sill=.350, bumper=.66, drive='fr', lock=36, tub2=.62, step=(.197, .104), cabstep=(.29, .20), k1=3.8, roll=.072, roofroll=.07, bulge=.020,
        plan=[(0, 2.315), (.40, 2.285), (.645, 2.205), (.783, 2.057), (.858, 1.82), (.882, 1.45), (.886, .9), (.886, -1.0), (.880, -1.7), (.862, -2.09), (.823, -2.30), (.714, -2.406), (.417, -2.440), (0, -2.448)],
        side=[(.21, .075), (.26, .045), (.33, .018), (.43, .005), (.56, 0), (.70, .002), (.80, .010), (.90, .022), (1.00, .040), (1.12, .064), (1.20, .082)], front=[(.21, .14), (.27, .070), (.33, .028), (.43, .006), (.53, 0), (.63, .010), (.70, .028), (.78, .070), (.88, .14)], rear=[(.21, .15), (.28, .080), (.38, .025), (.50, 0), (.64, .002), (.72, .012), (.80, .030), (.95, .042), (1.05, .065), (1.12, .095)],
        lines=[dict(z=[(2.1, .820), (1.2, .875), (-.2, .910), (-1.4, .945), (-2.3, .975)], h=[(2.1, 0), (1.6, .007), (.8, .010), (-1.8, .010), (-2.3, .003)], up=.07, dn=.20), dict(z=[(1.0, .455), (-1.0, .475)], h=[(1.03, 0), (.60, .009), (-.60, .010), (-1.03, 0)], up=.22, dn=.06)],
        top=[(2.33, .765), (2.1, .840), (1.7, .912), (1.2, .968), (.9, .998), (.4, 1.014), (-.8, 1.032), (-1.8, 1.055), (-2.46, 1.070)], crown=[(-2.46, .010), (-1.8, .016), (.9, .058), (1.7, .064), (2.33, .034)], decklines=[([(.9, .58), (2.25, .42)], .008, .10, 1.0, 2.25)],
        belt=[(0, .99, 1.004), (.42, .955, .998), (.70, .80, .990), (.785, .52, .988), (.80, -.2, 1.004), (.80, -1.2, 1.028), (.775, -2.03, 1.052), (.50, -2.31, 1.064), (0, -2.355, 1.067)], roof=[(0, .24, 0), (.34, .21, 0), (.53, .12, 0), (.585, -.04, 0), (.615, -.6, 0), (.610, -1.6, 0), (.575, -2.06, 0), (.38, -2.15, 0), (0, -2.18, 0)], roofline=[(.24, 1.482), (-.05, 1.522), (-.5, 1.552), (-1.1, 1.558), (-1.7, 1.545), (-2.18, 1.500)], roofcrown=.050, H=.52, kA=2, back=dict(w=.60, b0=.045, top=.06), header=.035, pillar=.032,
        hood_w=[(.77, .5), (.765, 1.5), (.74, 2.0), (.62, 2.45)], cowl_w=.66, prepare=prepare, floor=.34, firewall=1.02, cabin_back=-1.38, dash=(.62, .985), drive_x=-.37, wheel_at=(-.37, .44, .915), console=(-.32, .64, .34, .57), inside=('#4a443a', '#4b4842', '#8a8272', '#cfc9ba'), posts=[-.17],
        dlo=dict(trim=('chrome', '#b9bdc0'), w=.012, outline=[(.745, 1.004), (-.01, 1.462), (-.18, 1.488), (-.8, 1.494), (-1.55, 1.484), (-1.88, 1.440), (-2.02, 1.330), (-2.12, 1.095), (-1.5, 1.066), (-.60, 1.034), (-.17, 1.018)]), handle=('carpaint', 'accent'), win_r=.024,
        bumper_skin=PL, rbumper_skin=('carpaint', 'accent'), rbumper_split=.475, sill_skin=PL, lip=PL, lipout=.012, nose_split=.47,
        doors=[(('f', .94, -.17, .350, [(.605, 1.020), (-.005, 1.448), (-.125, 1.468), (-.125, 1.028)], 'front', CARD), dict(zb=.905)), (('r', -.17, -1.25, .350, [(-.210, 1.034), (-.210, 1.470), (-.62, 1.472), (-1.10, 1.466), (-1.135, 1.052)], 'front', CARD), dict(zb=.935))],
        seats=[('driver', -.37, -.08, .58, .50, 'single'), ('front', .37, -.08, .58, .50, 'single'), ('back', 0, -.93, .60, 1.21, 'bench')], seatback=.60, door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('back_1', 'door_rl'), ('back_2', 'door_rr')], exhaust=[dict(point=[.55, -2.42, .30], dir=[0, -1, -.1])],
        parts=dict(hood=((0, 1.05, 1.015), (1, 0, 0), dict(lim=[0, 58])), hatch=((0, -2.15, 1.52), (-1, 0, 0), dict(lim=[0, 82]))))
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.014: poly(*p, r=r, k=3); L = S.L
    # head lamps: deep and square-shouldered, with one big lens and a small one
    a1 = float(ua(1.86)); lamp = q((.49, .665), (.52, .775), (a1 - .14, .825), (a1, .852), (a1 - .035, .768), (a1 - .14, .692), (.66, .640), r=.032)
    turn_ = lamp.intersection(box(a1 - .15, 0, 9, 9)).buffer(-.012); brow = lamp.difference(shapely.affinity.translate(lamp, 0, -.017)).intersection(box(.54, 0, a1 - .16, 9)).buffer(-.002)
    fog = q((.66, .375), (.82, .385), (.83, .445), (.66, .445), r=.028)
    C['front_end'] = dict(lamp_y=1.82, lamps=[(lamp, 'head', dict(parts=[(turn_, 'turn', .035), (brow, 'white', .022)], bulbs=[(.66, .728, .048, 'head'), (.80, .742, .032, 'head')], depth=.065, bucket='#878c8f')), (fog, 'head', dict(bulbs=[(.745, .412, .026, 'head')], depth=.05, bucket='#191a1c'))],
        grilles=[(q((-.33, .590), (.33, .590), (.45, .705), (.41, .778), (-.41, .778), (-.45, .705), r=.016), dict(kind='slats', n=3, slot='chrome', color='#a9adb0', t=.012, frame=('chrome', '#c4c8ca'))),
                 (q((-.46, .290), (.46, .290), (.52, .420), (.44, .452), (-.44, .452), (-.52, .420), r=.018), dict(kind='mesh', n=4, nx=14, t=.008, depth=.06))])
    C['sideglass'] = [S.side_poly([(-1.285, 1.070), (-1.265, 1.462), (-1.55, 1.458), (-1.85, 1.420), (-1.98, 1.315), (-2.06, 1.108)], .035)]
    # tail lamps: a tall block at the corner that steps forwards at the top
    tail = q((float(ua(-2.00)), 1.045), (L - .60, 1.052), (L - .46, 1.030), (L - .45, .800), (L - .66, .790), (L - .70, .925), (float(ua(-2.15)), .945), r=.022)
    cut = lambda x0, z0, x1, z1: tail.intersection(box(x0, z0, x1, z1)).buffer(-.006)
    C['rear_end'] = dict(bumper=.69, part='hatch', cabpart='hatch', lamps=[(tail, 'tail', dict(parts=[(cut(0, .985, L - .47, 9), 'brake', .018), (cut(L - .66, .885, L - .47, .945), 'turn', .022), (cut(L - .66, 0, L - .47, .865), 'reverse', .022)], depth=.05, bucket='#4a0f12'))],
        lid=lambda S: S.wrap(L - .43, L + .43, .70), deck=lambda S: box(-.62, -9, .62, -2.24), hatch=lambda S: shapely.box(S.cu[-1] - .66, -.05, S.cu[-1] + .66, S.H - .022))
def cargo(b, S):
    w, z, y0, y1 = .425, .58, -1.36, -2.33; cl = ('fabric', '#3a362f')
    face(b, [v(-w - .2, y0, z), v(w + .2, y0, z), v(w + .2, y1 + .06, z), v(-w - .2, y1 + .06, z)], Z, *cl); face(b, [v(-.72, y0 + .05, .36), v(.72, y0 + .05, .36), v(.64, y0 - .05, .99), v(-.64, y0 - .05, .99)], -Y, *cl); face(b, [v(-w - .15, y1 + .06, z), v(w + .15, y1 + .06, z), v(w + .15, y1 + .06, .70), v(-w - .15, y1 + .06, .70)], Y, 'plastic', '#26282a')
    for sx in (1, -1): face(b, [v(sx * (w + .18), y0, z), v(sx * (w + .16), -2.24, z), v(sx * (w + .13), -2.20, .99), v(sx * (w + .18), y0, .99)], -X * sx, 'plastic', '#4b4842'); face(b, [v(sx * (w + .18), y0, .99), v(sx * .77, y0, .99), v(sx * .73, -2.16, .99), v(sx * (w + .13), -2.20, .99)], Z, 'plastic', '#4b4842')
def extra(K, lod):
    K.mirror2(lod, .72, 1.000, size=(.096, .072, .082), reach=.055); b = K.m('body', lod); S = K.S; B = S.body; h = K.m('hatch', lod); zs = K.zs + .014; A = K.C['arch']
    if lod == 0:
        for y in K.C['axles']:                                                                                        # dark cladding round the arches
            c = lambda r: circle(S.ua(y), zs, r, 30); band(K, lod, c(A + .062).difference(c(A + .006)).intersection(box(S.ua(y) - 1, K.C['sill'] - .06, S.ua(y) + 1, 9)), *PL)
    for sx in (1, -1):                                                                                               # roof rails on two feet
        ys = [-.02, -.14, -.45, -1.05, -1.65, -1.95, -2.06]; lift = [.006, .056, .070, .072, .068, .056, .008]; P = [v(sx * .505, y, float(S.roof.P(.505, y)[0, 2]) + l) for y, l in zip(ys, lift)]
        if lod < 2: pipe(b, curve(P, 3) if lod == 0 else P, .0135, (8, 4)[lod], 'metal', '#2b2d2f', flat=1.5)
        if lod == 0: [rod(b, v(p[0], p[1], float(S.roof.P(.505, p[1])[0, 2]) - .008), p, .017, 8, 'plastic', DARK) for p in (P[1], P[3], P[5])]
    if lod == 2: return
    K.plate(h, B.P(S.L, .845)[0] + v(0, -.004, 0), (0, -1, .05), lod); K.plate(b, B.P(0, .525)[0] + v(0, .016, 0), (0, 1, 0), lod)
    # spoiler lip over the back window
    sp = []
    for x in np.linspace(-.54, .54, (9, 5)[lod]):
        k = 1 - (x / .58) ** 4; y = -2.06 - .02 * k; z = float(S.roof.P(x, y)[0, 2]); e = float(S.roof.P(x, -2.15)[0, 2])
        sp.append([v(x, y, z - .004), v(x, -2.17 - .03 * k, e + .004), v(x, -2.245 - .035 * k, e - .026), v(x, -2.18 - .02 * k, e - .040), v(x, -2.10, e - .030)])
    loft(h, sp, 'carpaint', 'accent')
    if lod: return
    B.panel(b, box(S.L - .40, .478, S.L + .40, .497), 'chrome', '#a9adb0', 0, gap=0, edge=.008, off=.008)
    for x in (S.L - .66, S.L + .58): B.panel(b, box(x, .545, x + .08, .575), 'lamp', LAMP['tail'], 0, gap=0, edge=.006, off=.006)
    rod(b, (.55, -2.24, .305), (.55, -2.425, .295), .032, 12, 'chrome', '#8a8e91', False); disc(b, (.55, -2.405, .296), .030, (0, -1, 0), 12, 'plastic', '#0a0a0b')
    emblem(b, B.P(0, .683)[0] + v(0, .018, 0), (0, 1, .15), .042); emblem(h, B.P(S.L, .975)[0], (0, -1, .06), .034); cargo(b, S)
    hi = K.bl.bounds[3]; e = float(S.roof.P(0, -2.15)[0, 2]); face(h, [v(a, -2.287, e + z) for a, z in ((-.09, -.028), (.09, -.028), (.09, -.018), (-.09, -.018))], -Y, 'lamp', LAMP['brake'])
    G = S.cab; p = G.P(S.cu[-1], .08)[0]; q = G.P(S.cu[-1] - .38, .14)[0]; rod(h, p + v(0, -.014, 0), q + v(0, -.014, 0), .006, 5, 'rubber', BLACK); rod(h, p, p + v(0, -.02, 0), .017, 8, 'plastic', BLACK)
    r = S.roof.P(0, -1.86)[0]; loft(b, [[r + v(a, y, z) for a, y, z in ((.022, .07, -.004), (-.022, .07, -.004), (-.028, -.09, -.004), (.028, -.09, -.004))], [r + v(a, y, z) for a, y, z in ((.003, -.035, .040), (-.003, -.035, .040), (-.006, -.082, .042), (.006, -.082, .042))]], 'carpaint', 'accent')
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), spokes(7, w=(.23, .20), dish=.030, root=.22), '#a7abae', .2245, extra)
