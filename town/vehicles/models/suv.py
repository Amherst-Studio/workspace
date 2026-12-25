"""Sport utility: tall five-door with roof rails and grey plastic round the wheels. School runs, ski racks, muddy boots."""
from _car import *
NAME = 'suv'; COLORS = [('dark grey', '#3c4043', '#3c4043'), ('white', '#dcdcd7', '#dcdcd7'), ('forest green', '#2d4537', '#2d4537'), ('deep red', '#6a1c1e', '#6a1c1e'), ('sky blue', '#6e8ea4', '#6e8ea4'), ('sand', '#a89a80', '#a89a80')]
CLAIM = dict(like='a mid-size crossover sport utility', length=(4.55, 4.85), width=(2.00, 2.20), height=(1.66, 1.80), wheelbase=(2.62, 2.80), source='usual compact and mid-size crossovers: 4.6 to 4.8 m long, 1.83 to 1.88 m wide without mirrors, 1.68 to 1.75 m high, 2.66 to 2.75 m wheelbase')
CARD = ('#57595b', '#3b3d40', '#77797a'); PL = ('plastic', '#2b2d2f')
def spec():
    return dict(half=.93, track=1.60, wheel=(.365, .235), axles=(1.35, -1.35), arch=.43, archup=.02, z0=.24, sill=.40, bumper=.66, drive='fr', lock=36, tub=.52,
        plan=[(0, 2.29), (.42, 2.26), (.70, 2.15), (.84, 1.96), (.905, 1.66), (.928, 1.2), (.93, .3), (.93, -.9), (.92, -1.6), (.885, -2.06), (.80, -2.29), (.44, -2.375), (0, -2.39)],
        side=[(.22, .06), (.30, .02), (.40, .004), (.43, .012), (.60, .004), (.78, 0), (.90, .010), (1.02, .028), (1.12, .045)], front=[(.22, .09), (.32, .025), (.45, 0), (.62, 0), (.70, .012), (.82, .035), (.95, .075), (1.05, .11)], rear=[(.22, .09), (.34, .02), (.46, 0), (.62, 0), (.66, .012), (.70, .05), (.95, .065), (1.12, .09)],
        top=[(2.3, .90), (2.0, .945), (1.5, 1.0), (1.0, 1.045), (.6, 1.06), (-1.2, 1.09), (-2.4, 1.10)], crown=[(-2.4, .005), (.9, .05), (1.7, .06), (2.3, .035)], roll=.05, step=(.24, .15), cabstep=(.28, .20), far_n=7, k1=5.5,
        belt=[(0, 1.10, 1.045), (.44, 1.05, 1.045), (.70, .91, 1.045), (.79, .64, 1.055), (.815, 0, 1.065), (.815, -1.1, 1.085), (.775, -1.98, 1.095), (.50, -2.14, 1.10), (0, -2.18, 1.10)], roof=[(0, .42, 1.605), (.36, .395, 1.605), (.55, .32, 1.60), (.62, .16, 1.61), (.645, -.3, 1.625), (.64, -1.2, 1.61), (.60, -1.70, 1.59), (.38, -1.80, 1.58), (0, -1.82, 1.58)], H=.545, kA=2, roofcrown=.055, back=dict(w=.62, b0=.05, top=.10), pillar=.045,
        hood_w=[(.77, .5), (.77, 1.5), (.74, 2.0), (.66, 2.6)], prepare=prepare, cowl_w=.68, floor=.40, firewall=1.02, cabin_back=-1.36, dash=(.62, 1.06), dash_deep=.38, drive_x=-.38, wheel_at=(-.38, .43, .985), tilt=26, console=(-.36, .6, .40, .64), inside=('#3a3b3d', '#46484b', '#74716a', '#c4c0b5'), posts=[-.27],
        doors=[(('f', .82, -.27, .40, [(.635, 1.09), (.13, 1.54), (-.225, 1.552), (-.225, 1.09)], 'front', CARD), {}), (('r', -.27, -1.13, .40, [(-.315, 1.09), (-.315, 1.552), (-1.02, 1.54), (-1.04, 1.105)], 'front', CARD), {})],
        bumper_skin=PL, rbumper_skin=PL, sill_skin=PL, lip=PL, lipout=.012, nose_split=.50,
        seats=[('driver', -.38, -.06, .68, .51, 'single', 20), ('front', .38, -.06, .68, .51, 'single', 20), ('back', 0, -.88, .70, 1.32, 'bench', 22)], door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('back_1', 'door_rl'), ('back_2', 'door_rr')], exhaust=[dict(point=[.5, -2.32, .32], dir=[0, -1, -.1])],
        parts=dict(hood=((0, 1.12, 1.045), (1, 0, 0), dict(lim=[0, 56])), hatch=((0, -1.80, 1.62), (-1, 0, 0), dict(lim=[0, 84]))))
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.016: poly(*p, r=r, k=3); L = S.L; a1 = float(ua(1.84)); lamp = q((.47, .75), (a1 - .05, .775), (a1, .90), (.60, .875), (.47, .82), r=.012); amb = lamp.intersection(box(a1 - .22, 0, 9, 9)).buffer(-.012)
    C['front_end'] = dict(lamp_y=1.84, lamps=[(lamp, 'head', dict(parts=[(amb, 'turn', .03)], bulbs=[(.60, .815, .045, 'head'), (.73, .825, .04, 'head')], depth=.07)), (circle(.66, .42, .05, 18), 'head', dict(bulbs=[(.66, .42, .04, 'head')], depth=.05))], grilles=[(q((-.42, .68), (.42, .68), (.44, .85), (-.44, .85)), dict(kind='mesh', n=3, nx=10, t=.011, frame=('chrome', '#9ea2a5'))), (q((-.48, .33), (.48, .33), (.44, .47), (-.44, .47)), dict(kind='slats', n=3))])
    C['sideglass'] = [S.side_poly([(-1.17, 1.11), (-1.15, 1.532), (-1.50, 1.515), (-1.72, 1.14)], .035)]
    t = q((L - .80 - .10, .80), (L - .86, 1.04), (L - .70, 1.05), (L - .665, .80)); part = lambda z0, z1: t.intersection(box(-9, z0, 99, z1)).buffer(-.009)
    C['rear_end'] = dict(bumper=.66, part='hatch', cabpart='hatch', lamps=[(t, 'tail', dict(parts=[(part(.955, 9), 'brake', .018), (part(.88, .95), 'turn', .02), (part(0, .875), 'reverse', .02)], depth=.045))], lid=lambda S: S.wrap(L - .645, L + .645, .69), deck=lambda S: box(-.665, -9, .665, -1.95), hatch=lambda S: shapely.box(S.cu[-1] - .69, -.05, S.cu[-1] + .69, S.H - .025))
def extra(K, lod):
    K.mirror(lod, .64, 1.065, size=(.09, .075), stalk=.075); b = K.m('body', lod); S = K.S; h = K.m('hatch', lod)
    for sx in (1, -1):
        P = [S.cab.P(S.cu[i] , S.H - .004)[0] * [sx, 1, 1] + v(-sx * .02, 0, .0) for i in np.searchsorted(S.cu, np.interp([-.02, .12, .5, 1.0, 1.42, 1.55], [0, 1.6], [S.ab(.05, 1.6)[0, 0], S.ab(-1.55, 1.58)[0, 0]]))]; lift = [.012, .05, .055, .055, .05, .012]
        if lod < 2: pipe(b, [p + v(0, 0, l) for p, l in zip(P, lift)] if lod else curve([p + v(0, 0, l) for p, l in zip(P, lift)], 3), .013, (8, 4)[lod], 'metal', '#8f9396')
        if lod == 0: [rod(b, p + v(0, 0, -.01), p + v(0, 0, .05), .014, 8, 'plastic', DARK) for p in P[1:5:3]]
    if lod == 2: return
    K.plate(h, S.body.P(S.L, .84)[0] + v(0, -.004, 0), (0, -1, .08), lod, '8LM 53'); K.plate(b, S.body.P(0, .58)[0] + v(0, .01, 0), (0, 1, 0), lod, '8LM 53')
    if lod == 0:
        rod(b, (.5, -2.2, .335), (.5, -2.33, .325), .03, 12, 'chrome', '#8a8e91', False); disc(b, (.5, -2.32, .326), .028, (0, -1, 0), 12, 'plastic', '#0a0a0b')
        w, z, y0, y1 = .52, .66, -1.36, -2.30; face(b, [v(-w - .22, y0, z), v(w + .22, y0, z), v(w + .22, y1, z), v(-w - .22, y1, z)], Z, 'fabric', '#2b2d30'); face(b, [v(-.76, y0 + .06, .42), v(.76, y0 + .06, .42), v(.68, y0 - .1, 1.12), v(-.68, y0 - .1, 1.12)], -Y, 'fabric', '#2b2d30')
        for sx in (1, -1): face(b, [v(sx * .74, y0, z), v(sx * .74, -2.22, z), v(sx * .70, -2.18, 1.08), v(sx * .74, y0, 1.08)], -X * sx, 'plastic', '#46484b'); face(b, [v(sx * a, -2.215, c) for a, c in ((.62, .66), (.75, .66), (.72, 1.02), (.62, 1.02))], -Y, 'plastic', '#3a3c3e')
        p = S.cab.P(S.cu[-1], .08)[0]; q = S.cab.P(S.cu[-1] - .42, .12)[0]; rod(h, p + v(0, -.012, 0), q + v(0, -.012, 0), .006, 5, 'rubber', BLACK); rbox(h, -.13, .13, S.body.P(S.L, .95)[0, 1] - .012, S.body.P(S.L, .95)[0, 1] + .01, .93, .965, .008, 'chrome', '#9ea2a5', along='y')
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), seven, '#8f9396', .238, extra)
