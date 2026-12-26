"""Family sedan: four doors and a trunk, the most common car in town."""
from _car import *
NAME = 'sedan'; COLORS = [('silver', '#a9adb0', '#a9adb0'), ('dark blue', '#1f3350', '#1f3350'), ('white', '#dfe0dc', '#dfe0dc'), ('burgundy', '#5c1a22', '#5c1a22'), ('beige, old', '#9c8f76', '#9c8f76'), ('green grey', '#4c5a55', '#4c5a55')]
CLAIM = dict(like='a mid-size American market sedan of about 2012', length=(4.76, 4.86), width=(2.00, 2.16), height=(1.42, 1.50), wheelbase=(2.75, 2.80), source='published sizes of a common 2012 mid-size sedan: 4.80 m long, 1.82 m wide without mirrors, 1.47 m high, wheelbase 2.776 m, track 1.58 m, tyre 215/55R17')
def spec():
    C = dict(fine=True, half=.905, track=1.580, wheel=(.334, .215), axles=(1.388, -1.388), arch=.366, archup=.012, flare=.013, z0=.165, sill=.285, bumper=.60, drive='f', lock=37, tub2=.64, step=(.16, .085), cabstep=(.22, .15), roll=.075, roofroll=.075, bulge=.022,
        plan=[(0, 2.335), (.40, 2.305), (.66, 2.215), (.795, 2.06), (.865, 1.82), (.895, 1.45), (.905, .9), (.905, -.6), (.900, -1.4), (.880, -1.9), (.825, -2.25), (.70, -2.40), (.40, -2.455), (0, -2.467)],
        side=[(.15, .080), (.20, .048), (.27, .020), (.36, .006), (.50, 0), (.62, .002), (.72, .009), (.82, .022), (.92, .040), (1.04, .060), (1.12, .078)], front=[(.15, .13), (.20, .075), (.26, .035), (.36, .006), (.46, 0), (.54, .010), (.60, .030), (.68, .066), (.78, .13)], rear=[(.15, .15), (.22, .085), (.32, .025), (.44, 0), (.55, .002), (.615, .012), (.665, .036), (.80, .032), (.94, .028), (1.04, .040), (1.10, .060)],
        lines=[dict(z=[(2.1, .735), (1.4, .800), (.8, .842), (-.2, .885), (-1.2, .930), (-2.35, .985)], h=[(2.1, 0), (1.6, .006), (.9, .010), (-1.5, .012), (-2.35, .004)], up=.075, dn=.22), dict(z=[(1.0, .345), (-1.0, .385)], h=[(1.03, 0), (.60, .008), (-.45, .010), (-1.03, 0)], up=.24, dn=.06)],
        top=[(2.34, .700), (2.1, .770), (1.7, .850), (1.2, .915), (.8, .950), (.4, .968), (-.5, .995), (-1.2, 1.025), (-1.8, 1.060), (-2.2, 1.082), (-2.47, 1.075)], crown=[(-2.47, .012), (-1.8, .02), (.8, .062), (1.6, .068), (2.34, .035)], decklines=[([(.9, .56), (2.3, .40)], .007, .09, 1.0, 2.30)],
        belt=[(0, .99, 1.000), (.42, .955, .995), (.695, .80, .978), (.785, .50, .972), (.80, -.2, .990), (.785, -1.1, 1.022), (.705, -1.74, 1.062), (.45, -1.93, 1.080), (0, -1.975, 1.085)], roof=[(0, .17, 0), (.34, .14, 0), (.535, .05, 0), (.572, -.10, 0), (.59, -.5, 0), (.572, -.98, 0), (.505, -1.20, 0), (.34, -1.27, 0), (0, -1.30, 0)], roofline=[(.17, 1.382), (-.08, 1.424), (-.45, 1.452), (-.80, 1.446), (-1.08, 1.416), (-1.30, 1.376)], roofcrown=.062, H=.41, kA=2, back=dict(w=.60, b0=.02, top=.035), header=.035, pillar=.03,
        hood_w=[(.765, .5), (.76, 1.5), (.735, 2.0), (.62, 2.5)], prepare=prepare, floor=.27, firewall=1.0, cabin_back=-1.36, dash=(.60, .945), drive_x=-.37, wheel_at=(-.37, .42, .86), console=(-.32, .62, .27, .50), inside=('#3a3b3d', '#3f4144', '#77766f', '#bdb9ae'), posts=[-.17],
        dlo=dict(trim=('chrome', '#c4c8ca'), w=.012, outline=[(.745, .985), (-.045, 1.327), (-.17, 1.348), (-.62, 1.355), (-1.00, 1.314), (-1.30, 1.145), (-1.292, 1.036), (-.60, 1.008), (-.17, .996)]), handle=('carpaint', 'accent'), win_r=.022,
        doors=[(('f', .93, -.17, .285, [(.60, .998), (-.045, 1.318), (-.135, 1.336), (-.135, 1.006)], 'front', ('#4d4f51', '#3a3c3f', '#77766f')), dict(zb=.880)), (('r', -.17, -1.33, .285, [(-.205, 1.008), (-.205, 1.340), (-.62, 1.346), (-1.00, 1.304), (-1.285, 1.140), (-1.275, 1.046)], 'front', ('#4d4f51', '#3a3c3f', '#77766f')), dict(zb=.918))],
        seats=[('driver', -.37, -.05, .50, .50, 'single'), ('front', .37, -.05, .50, .50, 'single'), ('back', 0, -.86, .52, 1.26, 'bench')], door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('back_1', 'door_rl'), ('back_2', 'door_rr')], exhaust=[dict(point=[.55, -2.44, .22], dir=[0, -1, -.1])],
        parts=dict(hood=((0, 1.05, 1.00), (1, 0, 0), dict(lim=[0, 58])), trunk=((0, -2.0, 1.08), (-1, 0, 0), dict(lim=[0, 70]))))
    return C
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.02: poly(*p, r=r, k=3); a0, a1 = .50, float(ua(1.80)); L = S.L
    lamp = q((a0, .592), (a0 + .03, .648), (a0 + .30, .712), (a1 - .06, .784), (a1, .782), (a1 - .05, .722), (a0 + .40, .620), (a0 + .18, .586), r=.010); turn_ = lamp.intersection(box(a1 - .17, 0, 9, 9)).buffer(-.012); brow = lamp.difference(shapely.affinity.translate(lamp, 0, -.016)).intersection(box(a0 + .05, 0, a1 - .18, 9)).buffer(-.002)
    C['front_end'] = dict(lamp_y=1.70, lamps=[(lamp, 'head', dict(parts=[(turn_, 'turn', .035), (brow, 'white', .020)], bulbs=[(a0 + .14, .624, .030, 'head'), (a0 + .285, .660, .040, 'head')], depth=.060, bucket='#8b9093')), (q((.60, .255), (.745, .275), (.735, .355), (.60, .345), r=.02), 'head', dict(bulbs=[(.672, .308, .033, 'head')], depth=.06, bucket='#191a1c'))],
        grilles=[(q((-.44, .565), (.44, .565), (.485, .645), (.40, .668), (-.40, .668), (-.485, .645), r=.012), dict(kind='slats', n=2, slot='chrome', color='#b4b8ba', t=.016, frame=('chrome', '#c4c8ca'))), (q((-.50, .225), (.50, .225), (.545, .385), (.42, .430), (-.42, .430), (-.545, .385), r=.02), dict(kind='mesh', n=5, nx=16, t=.006, depth=.06))])
    t1 = float(ua(-1.99)); s0 = L - .665; tail = q((t1, .945), (t1 + .03, .972), (s0, .985), (L - .43, .962), (L - .415, .880), (L - .50, .838), (s0, .815), (float(ua(-2.22)), .845), r=.014); cutl = lambda g, x0, x1: g.intersection(box(x0, 0, x1, 9))
    up = lambda g, d: g.intersection(shapely.affinity.translate(g, 0, d)).buffer(-.007)
    side, mid = cutl(tail, 0, s0 - .003), cutl(tail, s0 + .003, 99)
    C['rear_end'] = dict(bumper=.64, part='trunk', lamps=[(side, 'tail', dict(parts=[(up(side, .055), 'brake', .018), (up(side, -.085).intersection(box(t1 + .25, 0, 99, 9)), 'turn', .024)], depth=.05, bucket='#4a0f12')), (mid, 'tail', dict(part='trunk', parts=[(up(mid, .06), 'brake', .018), (up(mid, -.085), 'reverse', .022)], depth=.05, bucket='#4a0f12'))],
        lid=lambda S: S.wrap(s0, 2 * L - s0, .645), deck=lambda S: Polygon([(-.70, -9), (.70, -9), (.672, -2.25), (.60, -2.03), (.35, -2.02), (0, -2.02), (-.35, -2.02), (-.60, -2.03), (-.672, -2.25)]))
def emblem(m, p, out, r=.036):
    """A plain chrome oval: no maker's mark."""
    p = np.asarray(p, float); out = unit(out); r_ = unit(np.cross(Z, out)); u = np.cross(out, r_); T = np.arange(20) * math.pi / 10; g = lambda f, d: [p + out * d + r_ * r * 1.35 * f * math.cos(t) + u * r * f * math.sin(t) for t in T]; quads(m, [g(1, 0), g(1, .006), g(.86, .010), g(.78, .006)], 'chrome', '#c9cdcf', inside=p - out * .1); face(m, g(.78, .006), out, 'plastic', '#17181b')
def trunk_inside(b, S, w=.50, z=.42, y0=-1.42, y1=-2.33, zt=1.02):
    face(b, [v(-.62, y0 + .12, .97), v(.62, y0 + .12, .97), v(.60, -1.93, zt + .02), v(-.60, -1.93, zt + .02)], Z, 'fabric', '#2a2b2d'); face(b, [v(-.72, y0 + .14, .28), v(.72, y0 + .14, .28), v(.66, y0 + .04, .985), v(-.66, y0 + .04, .985)], Y, 'fabric', '#2a2b2d')
    face(b, [v(-w, y0, z), v(w, y0, z), v(w, y1, z), v(-w, y1, z)], Z, 'fabric', '#232425'); face(b, [v(-w, y0, z), v(w, y0, z), v(w, y0, zt), v(-w, y0, zt)], -Y, 'fabric', '#232425'); face(b, [v(-w - .14, y1, z), v(w + .14, y1, z), v(w + .14, y1, .63), v(-w - .14, y1, .63)], Y, 'plastic', '#1b1c1e')
    for sx in (1, -1): face(b, [v(sx * x, y1 + .07, h) for x, h in ((w, z), (.70, z), (.70, zt - .03), (w, zt - .03))], -Y, 'fabric', '#232425'); face(b, [v(sx * w, y0, z), v(sx * w, y1, z), v(sx * w, y1, zt), v(sx * w, y0, zt)], -X * sx, 'fabric', '#232425')
def extra(K, lod):
    K.mirror2(lod, .585, .985); b = K.m('body', lod); S = K.S; B = S.body
    if lod == 2: return
    K.plate(K.m('trunk', lod), B.P(S.L, .745)[0] + v(0, -.004, 0), (0, -1, .04), lod); K.plate(b, B.P(0, .495)[0] + v(0, .012, 0), (0, 1, 0), lod)
    if lod: return
    val = S.wrap(S.L - .62, S.L + .62, .165, .285).buffer(-.02).buffer(.02); B.panel(b, val, 'plastic', '#17181a', 0, gap=0, edge=.012, off=.010)                         # black lower edge of the rear bumper
    rod(b, (.55, -2.25, .225), (.55, -2.385, .215), .030, 14, 'chrome', '#8a8e91', False); disc(b, (.55, -2.36, .218), .028, (0, -1, 0), 14, 'plastic', '#0a0a0b')
    emblem(b, B.P(0, .616)[0] + v(0, .012, 0), (0, 1, .15), .040); emblem(K.m('trunk', 0), B.P(S.L, .945)[0], (0, -1, .05), .034); trunk_inside(b, S)
    w = K.bl; hi = w.bounds[3]; G = S.cab; G.panel(b, box(S.cu[-1] - .13, hi - .045, S.cu[-1] + .13, hi - .022), 'lamp', LAMP['brake'], 0, gap=0, edge=0, off=-.016)     # third brake light, behind the glass
    r = S.roof.P(0, -1.10)[0]; loft(b, [[r + v(a, y, z) for a, y, z in ((.022, .07, -.004), (-.022, .07, -.004), (-.028, -.09, -.004), (.028, -.09, -.004))], [r + v(a, y, z) for a, y, z in ((.003, -.035, .045), (-.003, -.035, .045), (-.006, -.082, .048), (.006, -.082, .048))]], 'carpaint', 'accent')
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), spokes(10, w=(.15, .175), dish=.036), '#b2b6b9', .2245, extra)
