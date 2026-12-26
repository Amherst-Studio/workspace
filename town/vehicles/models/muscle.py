"""Muscle car of 1970: a big two-door hardtop with a long scooped hood, short tail, hips over the rear wheels, four round headlamps in a black grille, chrome bumpers and stripes. Its shape is our own."""
from _car import *
NAME = 'muscle'; COLORS = [('orange, black stripes', '#c2501b', '#17181a'), ('dark green, white stripes', '#24432f', '#dedcd2'), ('blue, white stripes', '#1f3f7a', '#dedcd2'), ('plum, black stripes', '#4a2348', '#17181a'), ('grey primer, unfinished', '#7d7f7e', '#6a6c6b')]
CLAIM = dict(like='a big two-door hardtop coupe with a large V8, built in 1970', length=(4.849, 4.869), width=(2.00, 2.16), height=(1.273, 1.313), wheelbase=(2.78, 2.81), source='published sizes of a common big American hardtop coupe of 1970: 4.859 m long, 1.933 m wide without mirrors, 1.293 m high, wheelbase 2.794 m, track 1.53 m')
CARD = ('#1f2022', '#2b2c2e', '#3a3b3d'); CHR = ('chrome', '#c3c8cb'); R = .342; RIM = .208
def spec():
    return dict(fine=True, half=.943, track=1.530, wheel=(R, .235), axles=(1.397, -1.397), arch=.374, archup=.012, flare=.012, z0=.15, sill=.30, bumper=.50, drive='r', lock=36, rail=.026, step=(.17, .09), cabstep=(.23, .14), roll=.062, roofroll=.060, bulge=.018,
        plan=[(0, 2.325), (.45, 2.322), (.74, 2.307), (.852, 2.262), (.904, 2.13), (.930, 1.70), (.934, 1.20), (.916, .50), (.906, -.20), (.919, -.80), (.943, -1.40), (.926, -1.95), (.886, -2.31), (.80, -2.40), (.45, -2.428), (0, -2.43)],
        side=[(.15, .060), (.22, .034), (.30, .014), (.45, .002), (.58, 0), (.70, .006), (.82, .026), (.90, .048), (.98, .082)], front=[(.15, .15), (.26, .07), (.38, .02), (.50, 0), (.60, .004), (.73, .004), (.79, .035), (.86, .08)], rear=[(.15, .17), (.28, .08), (.40, .02), (.52, 0), (.62, .004), (.80, .014), (.88, .030), (.96, .060)],
        lines=[dict(z=[(2.2, .705), (1.4, .765), (.4, .715), (-.4, .725), (-1.05, .835), (-1.45, .868), (-2.0, .835), (-2.4, .815)], h=[(2.2, 0), (1.7, .011), (.6, .005), (-.4, .006), (-1.15, .012), (-1.9, .012), (-2.4, .003)], up=.085, dn=.15)],
        top=[(2.325, .800), (2.1, .828), (1.5, .864), (.9, .886), (.4, .896), (-.4, .896), (-.9, .918), (-1.4, .946), (-1.9, .936), (-2.43, .902)], crown=[(-2.43, .014), (-1.8, .022), (.7, .028), (1.8, .034), (2.325, .018)], decklines=[([(.75, .60), (2.25, .56)], .009, .08, .80, 2.22)],
        belt=[(0, .66, .900), (.44, .625, .894), (.715, .48, .886), (.798, .22, .888), (.826, -.35, .893), (.815, -1.0, .912), (.755, -1.50, .936), (.47, -1.73, .948), (0, -1.79, .950)], roof=[(0, .08, 0), (.34, .06, 0), (.525, -.01, 0), (.568, -.15, 0), (.588, -.48, 0), (.565, -.80, 0), (.500, -.95, 0), (.33, -1.02, 0), (0, -1.04, 0)], roofline=[(.08, 1.246), (-.12, 1.283), (-.42, 1.293), (-.70, 1.287), (-.90, 1.268), (-1.04, 1.240)], roofcrown=.042, H=.37, kA=2, back=dict(w=.57, b0=.022, top=.035), header=.030, pillar=.028,
        hood_w=[(.72, .3), (.73, 1.6), (.71, 2.05), (.66, 2.5)], cowl_w=.64, prepare=prepare, floor=.27, firewall=.72, cabin_back=-1.24, dash=(.20, .865), drive_x=-.37, wheel_at=(-.37, .05, .80), wheel_r=.19, console=(-.54, .24, .27, .43), inside=('#1f2022', '#26272a', '#3a3b3d', '#26272a'), posts=[], screen=False, rear_heads=False, seatback=.55, k1=3.4,
        dlo=dict(trim=CHR, w=.011, r=.02, outline=[(.385, .922), (-.075, 1.214), (-.22, 1.232), (-.62, 1.238), (-.84, 1.222), (-1.14, .962), (-1.08, .938), (-.60, .924)]), sideglass=[], handle=CHR, win_r=.018,
        doors=[(('f', .60, -.66, .29, [(.34, .932), (-.085, 1.206), (-.22, 1.222), (-.612, 1.228), (-.612, .934)], 'front', CARD), dict(frame=.022, zb=.800))],
        seats=[('driver', -.37, -.38, .43, .50, 'single'), ('front', .37, -.38, .43, .50, 'single'), ('back', 0, -1.03, .43, 1.10, 'bench')], door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('back_1', 'door_fl'), ('back_2', 'door_fr')], exhaust=[dict(point=[s * .52, -2.41, .25], dir=[0, -1, -.1]) for s in (1, -1)],
        parts=dict(hood=((0, .68, .90), (1, 0, 0), dict(lim=[0, 55])), trunk=((0, -1.84, .945), (-1, 0, 0), dict(lim=[0, 70]))))
def prepare(S, C):
    L = S.L; q = lambda *p, r=.02: poly(*p, r=r, k=3); C['sideglass'] = [S.side_poly([(-.665, .934), (-.665, 1.227), (-.83, 1.212), (-1.095, .968), (-1.05, .948)], .018)]
    lamp = q((.447, .548), (.447, .722), (.835, .722), (.835, .548), r=.022); black = '#111213'
    C['front_end'] = dict(lamp_y=2.0, lamps=[(lamp, 'head', dict(bucket=black, bulbs=[(.545, .636, .066, 'head'), (.732, .636, .066, 'head')], depth=.075)), (q((.50, .262), (.70, .268), (.70, .325), (.50, .318), r=.014), 'turn', dict(depth=.025))],
        grilles=[(q((-.437, .548), (.437, .548), (.437, .722), (-.437, .722), r=.012), dict(kind='mesh', n=4, nx=13, t=.007, slot='plastic', color='#34373a', depth=.075)), (q((-.44, .240), (.44, .240), (.42, .350), (-.42, .350)), dict(kind='slats', n=2, color='#1d1f21'))])
    t = q((L - .850, .628), (L - .850, .775), (L - .255, .775), (L - .255, .628), r=.015); part = lambda a, b: t.intersection(box(L - a, 0, L - b, 9)).buffer(-.012)
    C['rear_end'] = dict(bumper=.50, part='trunk', lamps=[(t, 'tail', dict(parts=[(part(.85, .655), 'turn', .015), (part(.650, .455), 'brake', .015), (part(.450, .255), 'tail', .015)], depth=.035, bucket=black))], lid=lambda S: S.wrap(L - .66, L + .66, .812), deck=lambda S: Polygon([(-.66, -9), (.66, -9), (.65, -2.25), (.63, -1.83), (0, -1.86), (-.63, -1.83), (-.65, -2.25)]))
def bar(K, lod, a0, a1, z, h=.060, out=.052, n=(24, 15, 6), part='body'):
    """Chrome bumper that follows the outline from length a0 to a1, with turned-in ends."""
    S = K.S.body; rings = []; out += (0, .006, .02)[lod]
    for i, a in enumerate(np.linspace(a0, a1, n[lod])):
        p, k = S.P(a, z)[0], S.N(a, z)[0]; k = unit(k * [1, 1, 0]); end = .35 if i in (0, n[lod] - 1) and lod == 0 else 1.; hh = h * (.8 if end < 1 else 1)
        pr = [(-.035, -hh), (out * .55, -hh), (out * .92, -hh * .72), (out, -hh * .30), (out * .80, 0), (out, hh * .30), (out * .90, hh * .75), (out * .55, hh), (-.035, hh)]; rings.append([p + k * d * (end if d > 0 else 1) + Z * e for d, e in (pr if lod == 0 else pr[::2] if lod == 1 else [pr[0], pr[3], pr[6], pr[8]])])
    loft(K.m(part, lod), rings, *CHR, smooth=lod == 0)
def surround(K, lod, part, x0, x1, z0, z1, mid, t=.014):
    """Bright frame round a panel that runs across an end of the car; mid: its place along the outline (0 front, L rear)."""
    g = box(mid - x1, z0, mid + x1, z1) if mid else box(-x1, z0, x1, z1); inner = box(mid - x1 + t, z0 + t, mid + x1 - t, z1 - t) if mid else box(-x1 + t, z0 + t, x1 - t, z1 - t)
    K.S.body.panel(K.m(part, lod), g.difference(inner), *CHR, lod, gap=0, edge=.02, off=.007, step=(.07, .09))
def extra(K, lod):
    S = K.S; b = K.m('body', lod); ua = S.ua; L = S.L; hd, tr = K.m('hood', lod), K.m('trunk', lod)
    bar(K, lod, -ua(1.90), ua(1.90), .462); bar(K, lod, L - .98, L + .98, .532)
    off = (.004, .008, .02)[lod]; st = [(.10, .10), (.14, .2), (9, 1.1)][lod]
    for sx in (1, -1):                                                                                               # two stripes over hood, roof and lid
        w = box(sx * .20 - .095, .68, sx * .20 + .095, 2.40); S.deck.panel(hd if lod < 2 else b, w.intersection(S.ringp.buffer(-.02)).intersection(K.hood.buffer(-.004) if lod < 2 else w), 'carpaint', 'trim', lod, gap=0, edge=0, off=off, step=st)
        w = box(sx * .20 - .095, -2.40, sx * .20 + .095, -1.88); S.deck.panel(tr if lod < 2 else b, w.intersection(S.ringp.buffer(-.035)), 'carpaint', 'trim', lod, gap=0, edge=0, off=off, step=st)
        w = box(sx * .20 - .095, -1.10, sx * .20 + .095, .10).intersection(S.rringp.buffer(-.022)); S.roof.panel(b, w, 'carpaint', 'trim', lod, gap=0, edge=0, off=off + (.002, .006, .01)[lod], step=st)
    zz = lambda x, y: float(S.deck.P(x, y)[0, 2])
    for sx in (1, -1) if lod < 2 else ():                                                                           # two scoops
        rings = [[v(sx * .20 + x * f, y, zz(sx * .20 + x * f, y) - .006 + h * up) for x, up, f in ((-.115, 0, 1), (-.09, 1, 1), (.09, 1, 1), (.115, 0, 1))] for y, h in ((1.15, .010), (1.33, .038), (1.52, .056), (1.68, .056))]; loft(hd, rings, 'carpaint', 'trim', smooth=False)
        face(hd, [v(sx * .20 + x, 1.681, zz(sx * .20 + x, 1.68) + z) for x, z in ((-.090, .006), (.090, .006), (.078, .040), (-.078, .040))], Y, 'plastic', '#08080a')
    if lod == 2: return
    K.mirror(lod, .30, .905, size=(.064, .042), color='accent', stalk=.128)
    for n_, (yy, sx) in enumerate(((1.397, 1), (1.397, -1), (-1.397, 1), (-1.397, -1))):                               # bright lip on the wheels
        turned(K.m('wheel_' + ('fr', 'fl', 'rr', 'rl')[n_], lod), v(sx * (K.C['track'] / 2 + .235 / 2 * .84), yy, R), [(-sx * .012, RIM + .006), (sx * .006, RIM + .004), (sx * .012, RIM - .010), (sx * .004, RIM - .022), (-sx * .012, RIM - .024)], (30, 12)[lod], 'chrome', '#d8dbdd', inside=(-sx * .02, RIM - .008))
    K.plate(b, S.body.P(S.L, .700)[0] + v(0, -.008, 0), (0, -1, .05), lod); K.plate(b, S.body.P(0, .305)[0] + v(0, .012, 0), (0, 1, 0), lod)
    black = ('plastic', '#111213')
    S.body.panel(b, box(L - .247, .628, L + .247, .775), *black, lod, gap=0, edge=.012 if lod == 0 else 0, off=.004, step=(.07, .09) if lod == 0 else None)       # black panel between the tail lamps
    if lod: return
    surround(K, 0, 'body', 0, .862, .616, .788, L); surround(K, 0, 'body', 0, .850, .535, .736, 0)
    r = S.body.P(np.linspace(ua(.96), ua(-.96), 14), np.full(14, .325))
    for sx in (1, -1):
        pipe(b, r * [sx, 1, 1] + v(sx * .006, 0, 0), .016, 6, *CHR)
        x = sx * .52; rod(b, (x, -2.18, .262), (x, -2.41, .248), .036, 14, 'chrome', '#8a8e91', False); disc(b, (x, -2.39, .250), .034, -Y, 14, 'plastic', '#0a0a0b'); turned(b, (x, -2.41, .248), [(0, .036), (0, .030), (-.06, .030)], 14, 'metal', '#3c3f42', axis=-Y, inside=(-.03, 9))
        for y in (2.02, 1.02): p = S.deck.P(sx * .50, y)[0]; rod(hd, p - Z * .004, p + Z * .010, .013, 10, *CHR)                                              # hood pins
    turned(tr, S.body.P(L, .858)[0], [(-.01, .033), (.006, .032), (.01, .022), (.012, 0)], 16, *CHR, axis=-Y, inside=(-.02, 0))
    # shelf, back wall and trunk
    fb = ('fabric', '#1f2022'); face(b, [v(-.64, -1.32, .895), v(.64, -1.32, .895), v(.56, -1.76, .925), v(-.56, -1.76, .925)], Z, *fb); face(b, [v(-.74, -1.22, .28), v(.74, -1.22, .28), v(.66, -1.32, .895), v(-.66, -1.32, .895)], Y, *fb)
    w, z, y0, y1, zt = .50, .42, -1.50, -2.30, .86; face(b, [v(-w, y0, z), v(w, y0, z), v(w, y1, z), v(-w, y1, z)], Z, *fb); face(b, [v(-w, y0, z), v(w, y0, z), v(w, y0, zt), v(-w, y0, zt)], -Y, *fb); face(b, [v(-w - .14, y1, z), v(w + .14, y1, z), v(w + .14, y1, .80), v(-w - .14, y1, .80)], Y, *fb)
    for sx in (1, -1): face(b, [v(sx * w, y0, z), v(sx * w, y1, z), v(sx * w, y1, zt), v(sx * w, y0, zt)], -X * sx, *fb)
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), spokes(5, w=(.27, .19), dish=.050, thick=.030, root=.27, bevel=.55), '#9da2a6', RIM, extra)
