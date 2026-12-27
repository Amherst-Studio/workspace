"""Work pickup: two doors, a bench for three, a long bed with a tailgate. Plain, a little tired, everywhere in the valley."""
from _car import *
NAME = 'pickup'; COLORS = [('white', '#d9dad5', '#d9dad5'), ('red', '#8e2420', '#8e2420'), ('dark green', '#2b4236', '#2b4236'), ('two-tone blue', '#3a5876', '#3a5876'), ('black', '#1d1f21', '#1d1f21'), ('tan, old', '#94836a', '#94836a')]
CLAIM = dict(like='a full-size American pickup of about 2010, regular cab, 8 ft bed', length=(5.83, 5.94), width=(2.30, 2.48), height=(1.90, 1.96), wheelbase=(3.64, 3.70), source='published sizes of a common 2010 full-size regular cab long bed pickup: 5.885 m long, 2.00 m wide without mirrors, 1.93 m high, wheelbase 3.67 m, track 1.70 m, overhangs 0.99 and 1.24 m, tyre radius 0.39 m, 255 mm wide')
CARD = ('#5b5a56', '#42423f', '#77746c'); RAIL = 1.40; AY = 1.835; BX, BY0, BY1, BZ = .845, -3.0, -.555, .88
def spec():
    return dict(fine=True, half=.980, track=1.70, wheel=(.39, .255), axles=(AY, -AY), arch=.430, archup=.02, z0=.44, sill=.60, bumper=.775, drive='r', lock=36, tub=.52, step=(.19, .095), cabstep=(.22, .15), roll=.055, roofroll=.085, bulge=.016,
        plan=[(0, 2.812), (.55, 2.801), (.82, 2.769), (.925, 2.69), (.965, 2.52), (.980, 2.20), (.980, 1.0), (.980, -2.3), (.975, -2.85), (.955, -3.01), (.89, -3.055), (.5, -3.059), (0, -3.059)],
        side=[(.42, .040), (.50, .016), (.62, .004), (.80, 0), (1.00, 0), (1.18, .006), (1.30, .016), (1.42, .032)], front=[(.42, .09), (.48, .022), (.55, 0), (.72, 0), (.745, .045), (.78, .060), (.90, .052), (1.15, .058), (1.24, .085), (1.32, .15)], rear=[(.42, .05), (.48, .008), (.56, 0), (.70, 0), (.745, .040), (.80, .048), (1.42, .056)],
        lines=[dict(z=[(2.6, 1.175), (-3.1, 1.175)], h=[(2.55, 0), (2.3, .008), (-2.85, .008), (-3.05, 0)], up=.055, dn=.14), dict(z=[(1.4, .70), (-1.4, .70)], h=[(1.30, 0), (1.0, .007), (-1.0, .007), (-1.28, 0)], up=.16, dn=.05)],
        top=[(2.83, 1.255), (2.66, 1.305), (2.2, 1.335), (1.6, 1.365), (1.2, 1.385), (.8, RAIL), (0, RAIL), (-3.1, RAIL)], crown=[(-3.1, .004), (-.6, .006), (1.2, .030), (2.2, .040), (2.83, .022)],
        decklines=[([(1.25, .50), (2.75, .43)], .024, .085, 1.22, 2.80)],
        belt=[(0, 1.235, 1.375), (.50, 1.185, 1.38), (.80, 1.07, 1.385), (.915, .86, 1.392), (.935, .30, 1.40), (.93, -.28, 1.40), (.905, -.45, 1.40), (.55, -.497, 1.40), (0, -.502, 1.40)],
        roof=[(0, .64, 0), (.42, .62, 0), (.68, .55, 0), (.785, .40, 0), (.805, .0, 0), (.80, -.28, 0), (.765, -.40, 0), (.50, -.445, 0), (0, -.45, 0)], roofline=[(.66, 1.845), (.48, 1.900), (.15, 1.928), (-.25, 1.922), (-.46, 1.885)], roofcrown=.052, H=.52, kA=2, back=dict(w=.66, b0=.07, top=.095), header=.05, pillar=.045,
        hood_w=[(.83, .5), (.83, 2.0), (.815, 2.5), (.775, 2.9)], prepare=prepare, cowl_w=.78, floor=.66, firewall=1.27, cabin_back=-.455, dash=(.85, 1.365), drive_x=-.40, wheel_at=(-.40, .63, 1.28), tilt=30, dash_deep=.25, wheel_r=.19, console=None, screen=False, inside=('#4a4742', '#4c4b47', '#716c62', '#bdb8aa'), posts=[], win_r=.045,
        doors=[(('f', 1.02, -.40, .60, [(.90, 1.445), (.60, 1.765), (.50, 1.805), (.34, 1.825), (-.29, 1.825), (-.30, 1.445)], 'front', CARD), dict(zb=1.285))], bumper_skin=('chrome', '#b3b6b8'), rbumper_skin=('chrome', '#b3b6b8'), sill_skin=('carpaint', 'accent'), nose_split=.732, handlec='#1b1c1e', lip=('plastic', '#1b1c1e'), lipout=.012,
        seats=[('driver', -.42, .02, .98, .52, 'single', 14), ('middle', .06, .02, .98, .38, 'single', 14), ('front', .48, .02, .98, .44, 'single', 14)], seatback=.56, door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('middle', 'door_fr')], exhaust=[dict(point=[.62, -2.78, .46], dir=[.3, -1, -.2])], pose='truck', deckcut=lambda S: box(-BX, BY0, BX, BY1), sidecut=lambda S: box(S.ua(-.515), 0, S.ua(-.540), 9), trim_from=-.2, boxes=BOXES,
        parts=dict(hood=((0, 1.30, 1.38), (1, 0, 0), dict(lim=[0, 55])), tailgate=((0, -3.01, .775), (1, 0, 0), dict(lim=[0, 90]))))
BOXES = [dict(name='front', lo=[-.99, 1.25, .44], hi=[.99, 2.82, 1.36]), dict(name='cab', lo=[-1.0, -.52, .44], hi=[1.0, 1.25, 1.40]), dict(name='roof', lo=[-.84, -.47, 1.40], hi=[.84, .90, 1.93]), dict(name='bed', lo=[-.99, -3.06, .44], hi=[.99, -.52, BZ]), dict(name='bed left', lo=[-1.0, -3.06, BZ], hi=[-.83, -.52, 1.41]), dict(name='bed right', lo=[.83, -3.06, BZ], hi=[1.0, -.52, 1.41])]
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.02: poly(*p, r=r, k=3); L = S.L; a1 = float(ua(2.43))
    # two headlamps one over the other in a square housing, the turn signal at the outer side
    lamp = q((.635, .815), (a1, .835), (a1, 1.185), (a1 - .08, 1.215), (.635, 1.215), r=.03); amb = lamp.intersection(box(a1 - .13, 0, 9, 9)).buffer(-.014); bar = lamp.intersection(box(0, 1.005, a1 - .15, 1.030)).buffer(-.004)
    C['front_end'] = dict(lamp_y=2.40, lamps=[(lamp, 'head', dict(parts=[(amb, 'turn', .028), (bar, 'white', .016)], bulbs=[((.66 + a1 - .155) / 2 + d, z, .058, 'head') for z in (1.118, .912) for d in (-.066, .066)], depth=.075, bucket='#8b9093'))],
        grilles=[(q((-.555, .815), (.555, .815), (.59, .87), (.59, 1.185), (.555, 1.215), (-.555, 1.215), (-.59, 1.185), (-.59, .87), r=.03), dict(kind='slats', n=3, t=.046, slot='chrome', color='#b9bdc0', depth=.07, frame=('chrome', '#c4c8ca'))),
                 (q((-.45, .545), (.45, .545), (.42, .665), (-.42, .665), r=.035), dict(kind='slats', n=2, t=.012, depth=.06)), (q((.575, .565), (.70, .565), (.70, .665), (.575, .665), r=.035), dict(kind='open', depth=.07))])
    t = q((L - .935, .93), (L - .935, 1.345), (L - .835, 1.345), (L - .815, 1.31), (L - .815, .93), r=.02); part = lambda z0, z1: t.intersection(box(-9, z0, 99, z1)).buffer(-.008)
    C['rear_end'] = dict(bumper=.745, part='tailgate', thick=.06, inside='#c9c9c4', lamps=[(t, 'tail', dict(parts=[(part(1.19, 9), 'brake', .016), (part(1.065, 1.185), 'turn', .016), (part(0, 1.06), 'reverse', .016)], depth=.045, bucket='#4a0f12'))], lid=lambda S: S.wrap(L - .79, L + .79, .775), deck=lambda S: box(-.79, -9, .79, BY0))
def flares(K, lod):
    """Squared-off painted flares standing proud round each wheel."""
    S = K.S; b = K.m('body', lod); B = S.body; r = .39 + .02
    for ya in (AY, -AY):
        o = poly(*[(ya + y, z) for y, z in ((-.555, .46), (-.53, .70), (-.40, .895), (-.24, .945), (.24, .945), (.40, .895), (.53, .70), (.555, .46))], r=.06, k=3)
        g = o.difference(circle(ya, r, .437, 36).union(box(ya - .437, 0, ya + .437, r))).intersection(box(-9, .46, 9, 9)); c = np.array(shapely.segmentize(g, .06).exterior.coords); g = Polygon(np.c_[S.ua(c[:, 0]), c[:, 1]]).buffer(0)
        B.panel(b, g, 'plastic', '#1d1e20', lod, gap=0, edge=.026 if lod == 0 else 0, off=.019, mirror=True)
def extra(K, lod):
    K.mirror2(lod, .94, 1.43, size=(.080, .150, .085), reach=.160, color='#1b1c1e'); b = K.m('body', lod); S = K.S; B = S.body; P = ('carpaint', 'accent'); x, y0, y1, z = BX, BY0, BY1, BZ
    if lod == 2:
        b.box(-x, x, y0, y1, RAIL, RAIL + .012, 'plastic', '#1a1b1c', 'dlrfb'); [K.m('door_f' + n, 2).box(*sorted((sx * 1.04, sx * 1.19)), .90, .98, 1.42, 1.70, 'plastic', '#1b1c1e') for sx, n in ((1, 'r'), (-1, 'l'))]; return
    flares(K, lod)
    # bed: floor with ribs, walls, wheel boxes
    face(b, [v(-x, y0, z), v(x, y0, z), v(x, y1, z), v(-x, y1, z)], Z, *P); face(b, [v(-x, y1, z), v(x, y1, z), v(x, y1, RAIL), v(-x, y1, RAIL)], -Y, *P); face(b, [v(-.93, y1 + .035, .60), v(.93, y1 + .035, .60), v(.93, y1 + .035, RAIL), v(-.93, y1 + .035, RAIL)], Y, *P)
    face(b, [v(-.93, y1 + .035, RAIL), v(.93, y1 + .035, RAIL), v(.93, y1, RAIL), v(-.93, y1, RAIL)], Z, 'plastic', '#1b1c1e')
    for sx in (1, -1):
        face(b, [v(sx * x, y0, z), v(sx * x, y1, z), v(sx * x, y1, RAIL + .004), v(sx * x, y0, RAIL + .004)], -X * sx, *P); a = [(-AY + .50 * math.cos(t), z + .14 * min(1., 1.35 * math.sin(t))) for t in np.linspace(0, math.pi, (11, 6)[lod])]; quads(b, [[v(sx * x, *p) for p in a], [v(sx * .63, *p) for p in a]], *P, close=False, inside=v(sx * .74, -AY, z)); face(b, [v(sx * .63, *p) for p in a], -X * sx, *P)
        if lod == 0:
            rbox(b, *sorted((sx * .838, sx * .962)), y0 + .0, y1 + .03, RAIL - .012, RAIL + .020, .010, 'plastic', '#1b1c1e', along='y'); [b.box(*sorted((sx * .842, sx * .80)), yy - .02, yy + .02, 1.20, 1.24, 'metal', '#6b6e70') for yy in (-.78, -2.75)]
    if lod:
        return
    for i in range(9): c = -.72 + i * .18; loft(b, [[v(c + a, yy, z + h) for a, h in ((-.05, .001), (-.035, .014), (.035, .014), (.05, .001))] for yy in (y0 + .01, y1 - .02)], *P, smooth=False)
    # tailgate: a stamped band and a handle in a dark bezel
    g = K.m('tailgate', 0); L = S.L
    B.panel(g, S.wrap(L - .66, L + .66, .90, 1.10).buffer(-.04).buffer(.04), *P, 0, gap=0, edge=.01, off=.008)
    B.panel(g, poly((L - .13, 1.19), (L + .13, 1.19), (L + .13, 1.31), (L - .13, 1.31), r=.03), 'plastic', '#141516', 0, gap=0, edge=.01, off=.006); rbox(g, -.085, .085, -3.026, -3.012, 1.225, 1.265, .010, 'chrome', '#8d9194', along='x')
    B.panel(b, S.wrap(S.ua(-.512), S.ua(-.543), .50), 'rubber', '#141516', 0, gap=0, edge=0, off=-.022, inner=(.002, 'rubber', '#141516'), mirror=True)
    # running board under the cab, bumper step pads, tow hooks, hitch
    for sx in (1, -1):
        rbox(b, *sorted((sx * .86, sx * .992)), -.46, 1.28, .385, .435, .022, 'plastic', '#1d1e20', along='y'); [rod(b, (sx * .60, yy, .50), (sx * .90, yy, .41), .018, 6, 'metal', '#232527') for yy in (-.30, 1.10)]
        rbox(b, *sorted((sx * .40, sx * .72)), -3.057, -3.0, .736, .752, .006, 'plastic', '#1b1c1e', along='x')
        [rbox(b, *sorted((sx * a_, sx * (a_ + .018))), 2.72, 2.800, .590, .625, .007, 'metal', '#8c2a24', along='y') for a_ in (.604, .655)]; rbox(b, *sorted((sx * .604, sx * .673)), 2.782, 2.802, .590, .625, .007, 'metal', '#8c2a24', along='x')
    b.box(-.12, .12, -3.057, -2.95, .45, .50, 'metal', '#26282a'); turned(b, v(0, -3.026, .52), [(-.02, .012), (.0, .014), (.01, .025), (.028, .029), (.045, .018), (.05, 0)], 14, 'chrome', ALU, axis=Z, inside=(0, 0))
    rod(b, (.62, -2.3, .50), (.62, -2.80, .46), .040, 12, 'metal', '#5a4a40'); rbox(b, .22, .60, -1.2, -.55, .40, .56, .06, 'metal', '#5b5e60', along='y')
    for sx in (1, -1): b.box(*sorted((sx * .36, sx * .46)), -2.85, 2.55, .46, .58, 'metal', '#232527')
    rod(b, (.875, 1.10, 1.38), (.885, 1.06, 1.90), .003, 4, 'metal', DARK); face(b, [v(-.80, -.46, .66), v(.80, -.46, .66), v(.80, -.46, 1.40), v(-.80, -.46, 1.40)], Y, 'fabric', '#4a4742')
    for yy in (-.06, .06): b.box(-.02 + yy, .02 + yy, -.16, -.10, 1.10, 1.12, 'metal', '#8c2a24')
    G = S.cab; hi = K.bl.bounds[3]; G.panel(b, box(S.cu[-1] - .12, hi + .022, S.cu[-1] + .12, hi + .045), 'lamp', LAMP['brake'], 0, gap=0, edge=0, off=.004)
    face(b, [v(-.80, -.50, .60), v(.80, -.50, .60), v(.80, -.50, 1.38), v(-.80, -.50, 1.38)], -Y, *P)
def plates(K, lod):
    b = K.m('body', lod); B = K.S.body; K.plate(b, B.P(K.S.L + .34, .62)[0] + v(0, -.002, 0), (0, -1, 0), lod); K.plate(b, B.P(0, .712)[0] + v(0, .001, 0), (0, 1, 0), lod)
def everything(K, lod):
    extra(K, lod)
    if lod < 2: plates(K, lod)
def vehicle():
    V = assemble(NAME, __doc__.strip(), spec(), spokes(6, w=(.25, .31), dish=.050, root=.30, lug=6, bevel=.70, thick=.036), '#aeb2b5', .246, everything, cap='#54585a'); V.shape['ground_clearance'] = .22; return V
