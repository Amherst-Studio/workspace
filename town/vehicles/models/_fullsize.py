"""The shared body of the police car and the taxi: a full-size, body-on-frame American sedan of 2005-2011. Shape of our own."""
from _car import *
from sedan import emblem
R17 = .345
SIZES = 'published sizes of a common full-size American body-on-frame sedan of 2005 to 2011: 5.385 m long, 1.99 m wide without mirrors, 1.48 m high to the roof, wheelbase 2.91 m, track 1.60 m, tyre 235/55R17'
CARD = ('#4d4f51', '#3a3c3f', '#77766f')
def spec():
    return dict(fine=True, half=.975, track=1.600, wheel=(R17, .235), axles=(1.455, -1.455), arch=.377, archup=.010, flare=.010, z0=.142, sill=.285, bumper=.56, drive='r', lock=38, step=(.18, .095), cabstep=(.24, .16), roll=.065, roofroll=.070, bulge=.016, rail=.03,
        plan=[(0.0, 2.540), (0.441, 2.530), (0.706, 2.500), (0.857, 2.420), (0.926, 2.27), (0.956, 2.0), (0.972, 1.5), (0.975, .9), (0.975, -.9), (0.972, -1.6), (0.955, -2.3), (0.926, -2.615), (0.857, -2.755), (0.686, -2.810), (0.392, -2.831), (0.0, -2.835)],
        side=[(.142, .034), (.20, .018), (.28, .007), (.38, .002), (.50, 0), (.76, 0), (.86, .010), (.95, .028), (1.04, .046), (1.12, .075)], front=[(.142, .13), (.22, .065), (.30, .022), (.42, 0), (.53, 0), (.57, .028), (.80, .040), (.90, .085)], rear=[(.142, .14), (.24, .07), (.36, .015), (.48, 0), (.62, .004), (.66, .028), (.82, .024), (1.00, .032), (1.12, .070)],
        lines=[dict(z=[(2.4, .815), (1.4, .845), (-2.7, .865)], h=[(2.4, 0), (1.9, .008), (-2.2, .009), (-2.7, .003)], up=.055, dn=.11), dict(z=[(1.0, .345), (-1.0, .345)], h=[(1.05, 0), (.80, .006), (-.80, .006), (-1.05, 0)], up=.10, dn=.05)],
        top=[(2.540, .845), (2.35, .888), (1.9, .932), (1.4, .968), (1.0, .992), (.5, 1.000), (-.5, 1.002), (-1.2, 1.015), (-1.7, 1.066), (-2.2, 1.086), (-2.6, 1.086), (-2.84, 1.066)], crown=[(-2.84, .010), (-1.8, .020), (.8, .040), (1.7, .044), (2.540, .018)], decklines=[([(1.0, .66), (2.45, .50)], .008, .08, 1.05, 2.42)], deckround=.30,
        belt=[(0, .985, 1.008), (.47, .955, 1.002), (.775, .80, .990), (.868, .50, .985), (.888, -.20, .988), (.874, -1.05, 1.002), (.805, -1.52, 1.045), (.50, -1.70, 1.072), (0, -1.75, 1.080)], roof=[(0, .26, 0), (.38, .235, 0), (.605, .145, 0), (.650, -.02, 0), (.668, -.50, 0), (.650, -.98, 0), (.590, -1.11, 0), (.38, -1.165, 0), (0, -1.185, 0)], roofline=[(.26, 1.405), (.02, 1.458), (-.35, 1.480), (-.72, 1.478), (-.98, 1.460), (-1.185, 1.418)], roofcrown=.052, H=.43, kA=2, back=dict(w=.63, b0=.02, top=.04), header=.035, pillar=.035,
        hood_w=[(.83, .5), (.82, 1.5), (.80, 2.1), (.70, 2.6)], cowl_w=.72, prepare=prepare, floor=.27, firewall=1.02, cabin_back=-1.34, dash=(.62, .962), drive_x=-.42, wheel_at=(-.42, .40, .875), console=(-.36, .62, .27, .48), inside=('#2c2d2f', '#3f4144', '#4b4d50', '#bdb9ae'), posts=[-.17],
        dlo=dict(trim=('chrome', '#b9bdc0'), w=.012, r=.035, outline=[(.735, 1.002), (.05, 1.368), (-.17, 1.386), (-.62, 1.392), (-.94, 1.372), (-1.02, 1.345), (-1.17, 1.070), (-1.10, 1.035), (-.17, 1.008)]), win_r=.025,
        doors=[(('f', .93, -.17, .285, [(.62, 1.014), (.035, 1.342), (-.130, 1.362), (-.130, 1.018)], 'front', CARD), dict(zb=.905)), (('r', -.17, -1.30, .285, [(-.210, 1.020), (-.210, 1.366), (-.62, 1.370), (-.93, 1.350), (-.985, 1.325), (-1.125, 1.078), (-1.08, 1.045)], 'front', CARD), dict(zb=.915))],
        seats=[('driver', -.42, -.05, .50, .52, 'single'), ('front', .42, -.05, .50, .52, 'single'), ('back', 0, -.90, .52, 1.40, 'bench')], door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('back_1', 'door_rl'), ('back_2', 'door_rr')], exhaust=[dict(point=[.60, -2.81, .255], dir=[0, -1, -.1])],
        parts=dict(hood=((0, 1.07, 1.03), (1, 0, 0), dict(lim=[0, 55])), trunk=((0, -1.82, 1.09), (-1, 0, 0), dict(lim=[0, 70]))))
def prepare(S, C):
    L = S.L; q = lambda *p, r=.02: poly(*p, r=r, k=3); cut = lambda g, a0, a1: g.intersection(box(a0, -9, a1, 9))
    # large rectangular headlamps that turn the corner: main lamp inboard, amber marker outboard
    lamp = q((.505, .622), (.505, .792), (.80, .800), (1.02, .792), (1.01, .660), (.95, .622), r=.028)
    C['front_end'] = dict(lamp_y=1.95, lamps=[(lamp, 'head', dict(parts=[(cut(lamp, .845, 9).buffer(-.012), 'turn', .022), (box(.775, .635, .835, .785), 'white', .030)], bulbs=[(.585, .708, .048, 'head'), (.710, .708, .048, 'head')], depth=.065, bucket='#8b9093'))],
        grilles=[(q((-.455, .570), (.455, .570), (.470, .790), (-.470, .790), r=.020), dict(kind='slats', n=4, slot='chrome', color='#aeb2b5', t=.015, frame=('chrome', '#c4c8ca'))), (q((-.56, .245), (.56, .245), (.60, .375), (-.60, .375), r=.025), dict(kind='mesh', n=3, nx=18, t=.007, depth=.06))])
    # tall tail lamps on the corners of the body, the lid between them
    tail = q((L - 1.04, .725), (L - 1.035, 1.000), (L - .93, 1.025), (L - .595, 1.015), (L - .575, .725), r=.028); up = lambda a, b: tail.intersection(box(-9, a, 99, b)).buffer(-.012)
    C['rear_end'] = dict(bumper=.63, part='trunk', lamps=[(tail, 'tail', dict(parts=[(up(.905, 1.1), 'brake', .016), (up(.835, .895), 'turn', .022), (tail.intersection(box(L - .80, .725, 99, .825)).buffer(-.014), 'reverse', .022)], depth=.045, bucket='#4a0f12'))],
        lid=lambda S: S.wrap(L - .555, L + .555, .665), deck=lambda S: Polygon([(-.66, -9), (.66, -9), (.66, -2.5), (.66, -1.87), (.35, -1.84), (0, -1.84), (-.35, -1.84), (-.66, -1.87), (-.66, -2.5)]))
def trunk_inside(b, S):
    fb = ('fabric', '#232425'); w, z, y0, y1, zt = .53, .46, -1.72, -2.68, 1.00
    face(b, [v(-.66, -1.55, .99), v(.66, -1.55, .99), v(.60, -1.86, 1.035), v(-.60, -1.86, 1.035)], Z, 'fabric', '#2a2b2d'); face(b, [v(-.76, -1.42, .28), v(.76, -1.42, .28), v(.68, -1.55, .99), v(-.68, -1.55, .99)], Y, 'fabric', '#2a2b2d')
    face(b, [v(-w, y0, z), v(w, y0, z), v(w, y1, z), v(-w, y1, z)], Z, *fb); face(b, [v(-w, y0, z), v(w, y0, z), v(w, y0, zt), v(-w, y0, zt)], -Y, *fb); face(b, [v(-w - .16, y1, z), v(w + .16, y1, z), v(w + .16, y1, .66), v(-w - .16, y1, .66)], Y, 'plastic', '#1b1c1e')
    for sx in (1, -1): face(b, [v(sx * x, y1 + .07, h) for x, h in ((w, z), (.74, z), (.74, zt - .03), (w, zt - .03))], -Y, *fb); face(b, [v(sx * w, y0, z), v(sx * w, y1, z), v(sx * w, y1, zt), v(sx * w, y0, zt)], -X * sx, *fb)
def extra(K, lod, chrome=True):
    """What police car and taxi share: mirrors, rub strip, valance, plates, exhaust, badges, trunk."""
    S = K.S; b = K.m('body', lod); B = S.body; ua = S.ua; L = S.L
    K.mirror2(lod, .66, 1.012, size=(.098, .072, .085), reach=.056, lamp=False)
    band(K, lod, S.wrap(ua(2.22), ua(-2.50), .492, .548), 'plastic', '#141517')                                       # rub strip along the sides, then over both bumpers
    if lod < 2:
        for a0, a1 in ((0, ua(2.22)), (ua(-2.50), L)): B.panel(b, S.wrap(a0, a1, .492, .548), 'plastic', '#141517', lod, gap=0, edge=.012 if lod == 0 else 0, off=(.006, .012)[lod], mirror=True, step=(.10, .07) if lod == 0 else (.2, .2))
    if lod == 2: return
    K.plate(K.m('trunk', lod), B.P(L, .775)[0] + v(0, -.006, 0), (0, -1, .03), lod); K.plate(b, B.P(0, .455)[0] + v(0, .001, 0), (0, 1, 0), lod)
    if lod: return
    for val in (S.wrap(L - .80, L + .80, .142, .280), S.wrap(-.85, .85, .142, .225)): B.panel(b, val.buffer(-.02).buffer(.02), 'plastic', '#17181a', 0, gap=0, edge=.012, off=.010)          # black lower edges
    B.panel(b, S.wrap(ua(1.04), ua(-1.04), .142, .212), 'plastic', '#17181a', 0, gap=0, edge=.010, off=.006, mirror=True)
    for sx in (1, -1): rod(b, (sx * .60, -2.66, .258), (sx * .60, -2.81, .250), .034, 12, 'chrome', '#8a8e91', False); disc(b, (sx * .60, -2.785, .252), .032, (0, -1, 0), 12, 'plastic', '#0a0a0b')
    emblem(b, B.P(0, .680)[0] + v(0, .016, 0), (0, 1, 0), .040); emblem(K.m('trunk', 0), B.P(L, .975)[0] + v(0, -.004, 0), (0, -1, .05), .032)
    if chrome: B.panel(K.m('trunk', 0), S.wrap(L - .33, L + .33, .875, .902), 'chrome', '#c4c8ca', 0, gap=0, edge=.006, off=.005)
    trunk_inside(b, S)
    G = S.cab; hi = K.bl.bounds[3]; G.panel(b, box(S.cu[-1] - .13, hi - .045, S.cu[-1] + .13, hi - .022), 'lamp', LAMP['brake'], 0, gap=0, edge=0, off=-.016)          # third brake light behind the glass
def hubcaps(K, lod, r, color):
    """A dished cap in the middle of each steel wheel."""
    if lod: return
    w = K.C['wheel'][1]; tr = K.C['track'] / 2
    for i, y in enumerate(K.C['axles']):
        for sx, q in ((1, 'r'), (-1, 'l')):
            c = v(sx * (tr + w / 2 * .72 - .030), y, R17); turned(K.m('wheel_' + 'fr'[i] + q, 0), c, [(sx * .004, r), (sx * .020, r * .94), (sx * .034, r * .62), (sx * .042, r * .30), (sx * .044, 0)], 20, 'chrome', color, inside=(-sx * .05, 0))
