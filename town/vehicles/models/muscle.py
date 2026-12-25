"""Muscle car of the early 1970s: long hood with a scoop, short tail, two doors, four round headlamps, chrome bumpers, stripes. Its shape is our own."""
from _car import *
NAME = 'muscle'; COLORS = [('orange, black stripes', '#c2501b', '#17181a'), ('dark green, white stripes', '#24432f', '#dedcd2'), ('blue, white stripes', '#1f3f7a', '#dedcd2'), ('plum, black stripes', '#4a2348', '#17181a'), ('grey primer, unfinished', '#7d7f7e', '#6a6c6b')]
CLAIM = dict(like='a two-door coupe with a large V8, built about 1970', length=(4.70, 5.10), width=(1.88, 2.20), height=(1.25, 1.36), wheelbase=(2.70, 2.95), source='usual big coupes of 1968 to 1973: 4.75 to 5.05 m long, 1.88 to 1.95 m wide without mirrors, 1.29 to 1.35 m high, 2.74 to 2.92 m wheelbase')
CARD = ('#1f2022', '#2b2c2e', '#3a3b3d'); CHR = ('chrome', '#c3c8cb')
def spec():
    return dict(half=.955, track=1.55, wheel=(.342, .235), axles=(1.42, -1.42), arch=.385, z0=.19, sill=.30, bumper=.50, drive='r', lock=36, rail=.03,
        plan=[(0, 2.40), (.42, 2.385), (.74, 2.32), (.875, 2.16), (.915, 1.80), (.935, 1.2), (.925, .2), (.945, -.8), (.955, -1.4), (.925, -2.0), (.83, -2.36), (.45, -2.455), (0, -2.47)],
        side=[(.17, .085), (.24, .045), (.32, .02), (.45, .004), (.58, 0), (.70, .012), (.82, .035), (.92, .06)], front=[(.17, .14), (.26, .06), (.38, .02), (.50, 0), (.66, 0), (.72, .01), (.80, .06)], rear=[(.17, .16), (.28, .07), (.40, .02), (.52, 0), (.74, .015), (.84, .03), (.95, .06)],
        top=[(2.45, .735), (2.1, .765), (1.5, .815), (.9, .855), (.4, .868), (-.4, .868), (-.8, .875), (-1.4, .905), (-1.9, .90), (-2.5, .865)], crown=[(-2.5, .02), (-1.8, .025), (.7, .035), (1.8, .045), (2.35, .025)],
        belt=[(0, .74, .885), (.44, .69, .88), (.70, .54, .872), (.785, .30, .872), (.815, -.3, .875), (.815, -1.0, .89), (.76, -1.55, .908), (.47, -1.83, .912), (0, -1.89, .912)], roof=[(0, .05, 1.262), (.34, .03, 1.258), (.50, -.05, 1.252), (.555, -.20, 1.262), (.575, -.50, 1.272), (.555, -.84, 1.262), (.49, -1.0, 1.245), (.32, -1.08, 1.237), (0, -1.10, 1.237)], H=.385, kA=2, back=dict(w=.58, b0=.03), roofcrown=.04,
        hood_w=[(.70, .3), (.70, 1.6), (.70, 2.05), (.66, 2.5)], prepare=prepare, floor=.27, firewall=.88, cabin_back=-1.12, dash=(.405, .845), drive_x=-.37, wheel_at=(-.37, .26, .775), wheel_r=.19, console=(-.40, .46, .27, .44), inside=('#1f2022', '#26272a', '#3a3b3d', '#26272a'), posts=[], screen=False, rear_heads=False, cowl_w=.60, k1=3.6,
        doors=[(('f', .60, -.66, .29, [(.36, .905), (-.07, 1.205), (-.615, 1.225), (-.615, .905)], 'front', CARD), {})],
        seats=[('driver', -.37, -.20, .43, .50, 'single'), ('front', .37, -.20, .43, .50, 'single'), ('back', 0, -.92, .44, 1.10, 'bench')], door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('back_1', 'door_fl'), ('back_2', 'door_fr')], exhaust=[dict(point=[s * .52, -2.44, .25], dir=[0, -1, -.1]) for s in (1, -1)],
        parts=dict(hood=((0, .80, .87), (1, 0, 0), dict(lim=[0, 55])), trunk=((0, -1.95, .92), (-1, 0, 0), dict(lim=[0, 70]))))
def prepare(S, C):
    L = S.L; q = lambda *p, r=.02: poly(*p, r=r, k=3); C['sideglass'] = [S.side_poly([(-.69, .915), (-.69, 1.222), (-.86, 1.205), (-1.14, .925)], .02)]
    lamp = q((.44, .535), (.44, .705), (.83, .705), (.83, .535), r=.03); C['front_end'] = dict(lamp_y=2.2, lamps=[(lamp, 'head', dict(bucket='#141516', bulbs=[(.535, .62, .064, 'head'), (.725, .62, .064, 'head')], depth=.07, lens=False)), (q((.56, .355), (.72, .36), (.72, .41), (.56, .405), r=.012), 'turn', dict(depth=.025))], grilles=[(q((-.415, .535), (.415, .535), (.415, .705), (-.415, .705)), dict(kind='mesh', n=4, nx=15, t=.006, slot='plastic', color='#2b2d2f', frame=CHR)), (q((-.44, .29), (.44, .29), (.42, .385), (-.42, .385)), dict(kind='slats', n=2, color='#17181a'))])
    t = q((L - .84, .625), (L - .84, .775), (L - .25, .785), (L - .25, .625), r=.015); part = lambda a, b: t.intersection(box(L - a, 0, L - b, 9)).buffer(-.012)
    C['rear_end'] = dict(bumper=.50, part='trunk', lamps=[(t, 'tail', dict(parts=[(part(.84, .655), 'turn', .015), (part(.650, .46), 'brake', .015), (part(.455, .25), 'tail', .015)], depth=.035, bucket='#141516'))], lid=lambda S: S.wrap(L - .66, L + .66, .80), deck=lambda S: Polygon([(-.66, -9), (.66, -9), (.64, -2.3), (.60, -1.955), (0, -1.985), (-.60, -1.955), (-.64, -2.3)]))
def bar(K, lod, a0, a1, z, h=.062, out=.055, n=(26, 17, 6), part='body', z_=None):
    """Chrome bumper that follows the outline from length a0 to a1."""
    S = K.S.body; R = []; out += (0, .008, .03)[lod]
    for a in np.linspace(a0, a1, n[lod]):
        p, k = S.P(a, z)[0], S.N(a, z)[0]; k = unit(k * [1, 1, 0]); pr = [(-.03, -h), (out * .6, -h), (out, -h * .45), (out, h * .35), (out * .7, h), (-.03, h)]; R.append([p + k * d + Z * e for d, e in (pr if lod == 0 else [pr[0], pr[2], pr[3], pr[5]])])
    loft(K.m(part, lod), R, *CHR, smooth=False)
def extra(K, lod):
    S = K.S; b = K.m('body', lod); ua = S.ua; L = S.L; hd, tr = K.m('hood', lod), K.m('trunk', lod)
    bar(K, lod, -ua(1.90), ua(1.90), .468); bar(K, lod, L - .98, L + .98, .535)
    off = (.004, .008, .02)[lod]; st = [(.08, .08), (.14, .2), (9, 1.1)][lod]
    for sx in (1, -1):
        w = box(sx * .19 - .10, .84, sx * .19 + .10, 2.36); S.deck.panel(hd if lod < 2 else b, w.intersection(S.ringp.buffer(-.02)), 'carpaint', 'trim', lod, gap=0, edge=0, off=off, step=st); w = box(sx * .19 - .10, -2.41, sx * .19 + .10, -2.0); S.deck.panel(tr if lod < 2 else b, w.intersection(S.ringp.buffer(-.03)), 'carpaint', 'trim', lod, gap=0, edge=0, off=off, step=st)
        w = box(sx * .19 - .10, -1.06, sx * .19 + .10, .02).intersection(S.rringp.buffer(-.025)); S.roof.panel(b, w, 'carpaint', 'trim', lod, gap=0, edge=0, off=off + (.004, .008, .01)[lod], step=st)
    y0, y1 = 1.05, 1.62; zz = lambda y: float(S.deck.P(0, y)[0, 2])                                                            # scoop
    R = [[v(x * f, y, zz(y) - .01 + (h if up else 0)) for x, up, f in ((-.24, 0, 1), (-.19, 1, 1), (.19, 1, 1), (.24, 0, 1))] for y, h in ((y0, .012), (1.25, .055), (1.5, .078), (y1, .072))]; loft(hd if lod < 2 else b, R, 'carpaint', 'accent', smooth=False)
    if lod == 2: return
    K.mirror(lod, .34, .885, size=(.068, .042), color='chrome' if 0 else 'accent', stalk=.055)
    face(hd, [v(x, y1 + .003, zz(y1) + z) for x, z in ((-.20, .004), (.20, .004), (.165, .052), (-.165, .052))], Y, 'plastic', '#0a0a0b')
    K.plate(b, S.body.P(S.L, .70)[0] + v(0, -.012, 0), (0, -1, .05), lod, '70 GS 4'); K.plate(b, S.body.P(0, .36)[0] + v(0, .05, 0), (0, 1, 0), lod, '70 GS 4')
    if lod: return
    r = S.body.P(np.linspace(ua(.95), ua(-.95), 14), np.full(14, .335))
    for sx in (1, -1):
        pipe(b, r * [sx, 1, 1] + v(sx * .004, 0, 0), .012, 6, *CHR)
        x = sx * .52; rod(b, (x, -2.2, .262), (x, -2.44, .245), .036, 14, 'chrome', '#8a8e91', False); disc(b, (x, -2.42, .247), .034, -Y, 14, 'plastic', '#0a0a0b'); turned(b, (x, -2.44, .245), [(0, .036), (0, .030), (-.06, .030)], 14, 'metal', '#3c3f42', axis=-Y, inside=(-.03, 9))
        for y in (2.0, 1.92): rod(hd, S.deck.P(sx * .52, y)[0] - Z * .004, S.deck.P(sx * .52, y)[0] + Z * .012, .014, 10, *CHR) if y == 2.0 else None
    turned(tr, S.body.P(L, .845)[0], [(-.01, .035), (.006, .034), (.01, .024), (.012, 0)], 16, *CHR, axis=-Y, inside=(-.02, 0)); words(K, '455', 1.08, .60, .055, '#c3c8cb', slot='chrome')
    # shelf, back wall and trunk
    fb = ('fabric', '#1f2022'); face(b, [v(-.62, -1.24, .84), v(.62, -1.24, .84), v(.56, -1.86, .89), v(-.56, -1.86, .89)], Z, *fb); face(b, [v(-.74, -1.18, .28), v(.74, -1.18, .28), v(.66, -1.30, .86), v(-.66, -1.30, .86)], Y, *fb)
    w, z, y0, y1 = .50, .42, -1.36, -2.32; face(b, [v(-w, y0, z), v(w, y0, z), v(w, y1, z), v(-w, y1, z)], Z, *fb); face(b, [v(-w, y0, z), v(w, y0, z), v(w, y0, .87), v(-w, y0, .87)], -Y, *fb); face(b, [v(-w - .14, y1, z), v(w + .14, y1, z), v(w + .14, y1, .79), v(-w - .14, y1, .79)], Y, *fb)
    for sx in (1, -1): face(b, [v(sx * w, y0, z), v(sx * w, y1, z), v(sx * w, y1, .87), v(sx * w, y0, .87)], -X * sx, *fb); turned(b, v(sx * .30, -1.75, .80), [(0, .001), (0, .085), (-.03, .06)], 4, *fb, axis=Z, inside=(-.02, 0)) if 0 else None
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), rally, '#a9aeb1', .200, extra, deep=.05)
