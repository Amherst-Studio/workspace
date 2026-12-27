"""Highlander inside: dashboard, stack, wheel, seats, doors, lining, boot. After the owner's picture from the back seat; what it does not show follows public pictures of the 2004 to 2007 Limited."""
import outside as O
from outside import *
from parts import *
IN = 'interior'
LINE, SILVER, LOWER, TOP, HIDE, HIDE2, CARPET, DOORG, KNOB = '#aeaba3', '#b2b4b3', '#a39f95', '#3b3d3f', '#858783', '#797b77', '#66635d', '#9a9b97', '#232425'
S1 = lambda f, *a: A(f([a])[0])
b4 = lambda x, w: np.exp(-(np.abs(x) / w) ** 4)
TT = lambda x: 1.066 + .058 * b4(x, .205) + .080 * b4(x + .372, .225)                       # height of the dash top
EE = lambda x: .735 - .040 * b4(x, .21) - .080 * b4(x + .372, .23) + .055 * sstep(.52, .76, np.abs(x))      # its edge towards the seats
HH = lambda x: .014 + .088 * b4(x + .372, .195)                                               # how far the face lies back under that edge
def dash(car):
    xs = np.r_[np.linspace(-.815, -.62, 4)[:-1], np.linspace(-.62, .22, 23), np.linspace(.22, .815, 9)[1:]]; T, E, H = TT(xs), EE(xs), HH(xs); yf = Y0(xs) - .055; row = lambda y, z: np.c_[xs, np.broadcast_to(y, len(xs)), np.broadcast_to(z, len(xs))]
    XB = lambda y, z: (lambda q: np.where((q[:, 0] > .3), B.side(q)[:, 0], .9) - .030)(np.c_[np.broadcast_to(y, len(xs)), np.broadcast_to(z, len(xs))]); row = lambda y, z: (lambda k: np.c_[np.clip(xs, -k, k), np.broadcast_to(y, len(xs)), np.broadcast_to(z, len(xs))])(XB(y, z)); yf = Y0(np.clip(xs, -.715, .715)) - .0455; w = TS(np.c_[np.clip(xs, -.715, .715), yf])[:, 2] - .0072; top = [row(yf, w), row(yf - .012, w - .022), row(yf - .05, w - .024), row(.965, (T * .75 + w * .25)), row(E + .125, T - .001), row(E + .055, T + .001), row(E + .020, T - .004), row(E + .004, T - .013), row(E, T - .025), row(E + H * .5 + .002, T - .035), row(E + H, T - .037)]
    car.solid(IN, 'soft', TOP, facing(grid(np.stack(top, 1)), [0, -.3, 1]), 60); e2 = np.minimum(E + H, .80); lo = lambda t: (E + H) * (1 - t) + (E - .004) * t
    band = [row(lo(0), T - .037), row(lo(.25), T - .062), row(lo(.62), 1.000), row(lo(.95), .955), row(E - .004, .925), row(E + .001, .908), row(E + .010, .902)]; car.solid(IN, 'satin', SILVER, facing(grid(np.stack(band, 1)), [0, -1, 0]), 50)
    bot = [row(E + .010, .902), row(E + .002, .896), row(E - .002, .86), row(E + .006, .79), row(E + .030, .735), row(E + .075, .700), row(E + .30, .680)]; car.solid(IN, 'plastic', LOWER, facing(grid(np.stack(bot, 1)), [0, -1, -.2]), 50)
    # airbag line in the top, vents along the glass
    k = [(.24, .85), (.62, .85), (.63, .93), (.23, .93)]; z = lambda x, y: np.interp(y, [EE(x) + .055, EE(x) + .125, .965, Y0(x) - .055], [TT(x) + .001, TT(x) - .001, TT(x) * .75 + 1.112 * .25, 1.100]) + .0012; L = line(k + k[:1], .06); car.solid(IN, 'soft', '#232425', tube([(x, y, z(x, y)) for x, y in L], .0016, 4, caps=False), 70)
    for x0, x1 in ((-.62, -.10), (.10, .62)):
        x = np.linspace(x0, x1, 7); a = np.c_[x, Y0(x) - .10, 0 * x]; b = np.c_[x, Y0(x) - .078, 0 * x]; a[:, 2] = [z(*q[:2]) for q in a]; b[:, 2] = [z(*q[:2]) for q in b]; car.solid(IN, 'plastic', '#0b0b0c', facing(grid(np.stack([a, b], 1)), [0, 0, 1]))
    # glove box: raised lid with a gap round it, latch
    g = Polygon(np.r_[rrect(.345, .150, (.03, .045, .035, .02), 4) + [.425, .812]]); f = lambda q: np.c_[q[:, 0], EE(q[:, 0]) - .012 + .5 * (np.maximum(.80 - q[:, 1], 0)) ** 1.5 * 1.3, q[:, 1]]; nn = fdn(f, [0, -1., 0]); s = mesh_region(f, nn, g, tol=.0015, ang=9, edge=.0012, nmax=90); car.add(IN, 'plastic', '#aca89e', s.P, s.N, s.T); P, N, T = flange(s, .003, .012); car.add(IN, 'plastic', '#8f8b82', P, N, T)
    b = Board(car, IN, (.375, float(EE(.375)) - .0125, .858), (0, -1, 0)); b.box('plastic', '#b5b1a7', .070, .026, .006, .004); b.box('plastic', '#8a877f', .040, .015, .004, .003, (-.008, 0), .006); b.disc('chrome', CHROME, .0045, (.026, 0), .0065, 10)
    # TRD emblem on the silver band before the passenger
    fy = lambda x, z_: np.array([np.interp(q, (z__ := [.925, .955, 1.0, 1.004]), [EE(v) - .004, EE(v) - .0035, EE(v) + HH(v) * .38 - .0015, EE(v) + HH(v) * .38]) for v, q in zip(np.atleast_1d(x), np.atleast_1d(z_))])
    pl = lambda q: (np.c_[q[:, 0] + .455, fy(q[:, 0] + .455, q[:, 1] + .972) - .0015, q[:, 1] + .972], np.broadcast_to([0, -1., 0], (len(q), 3))); put_text(car, IN, 'chrome', '#cfd2d4', 'TRD', .029, pl, slant=.55, raised=.003, side='#202224', space=1.18); bx = lambda x0, col, w: car.solid(IN, 'gloss', col, move(facing((A([(0, 0, 0), (w, 0, 0), (w + .017, 0, .029), (.017, 0, .029)]), A([(0, 1, 2), (0, 2, 3)])), [0, -1, 0]), (x0, float(EE(.39)) - .0065, .972)))
    bx(.352, '#c4161c', .024); bx(.379, '#1b1c1e', .006)
    # outer vents, left and right
    for s in (1, -1): vent(car, Board(car, IN, (s * .700, float(EE(.700)) + .000, 1.004), (-s * .20, -1, .06)), .098, .072, 7, .012)
    # lower left: hood release, small tray, knee pad line
    b = Board(car, IN, (-.60, float(EE(.6)) - .004, .845), (.05, -1, 0)); b.box('plastic', '#8f8b82', .085, .05, .006, .006); b.btn('plastic', KNOB, .03, .018, .004, (.0, 0), .006); b = Board(car, IN, (-.375, float(EE(-.375)) - .006, .83), (0, -1, 0)); b.frame('plastic', '#8f8b82', rrect(.33, .12, .02, 3), rrect(.324, .114, .018, 3), .001)
    # bulkhead and footwells
    bx = np.linspace(-.835, .835, 6)
    for s in (1, -1): car.solid(IN, 'plastic', '#6f6d67', facing(grid(np.stack([np.c_[np.full(5, s * (.822 if y < .83 else .815)), np.minimum(y, [.905, .945, 1.02, 1.03, 1.03]), [.40, .56, .72, .90, 1.02]] for y in (.798, .87, 1.04)], 1)), [-s, 0, 0]))
    car.solid(IN, 'fabric', '#4a4844', facing(grid(np.stack([np.c_[bx, np.full(6, 1.03), np.full(6, .72)], np.c_[bx, np.full(6, .935), np.full(6, .56)], np.c_[bx, np.full(6, .90), np.full(6, .413)]], 1)), [0, -1, .3]), 50); car.solid(IN, 'plastic', '#2a2a2a', facing(grid(np.stack([row(E + .30, .680)[::3], row(1.03, .72)[::3]], 1)), [0, 0, -1]))
def vent(car, b, w, h, n, rim, vertical=False, slot='satin'):
    """Air vent: silver rim, dark hole, slats, a small thumb slide."""
    o, i = rrect(w + rim, h + rim, .014, 3), rrect(w, h, .009, 3); b.frame(slot, SILVER, o, i, .006); b.put('plastic', '#060607', facing(grid(np.stack([np.c_[i, np.zeros(len(i))], np.c_[i * .97, np.full(len(i), -.028)]], 1), close_u=True), lambda c: -c * [1, 1, 0])); b.face('plastic', '#050506', i * .97, -.0275)
    for k in range(n): y = -h / 2 + h * (k + .5) / n; b.put('plastic', '#2c2e30', join(facing(grid(A([[(-w / 2, y - .0036, .003), (-w / 2, y + .0018, -.008)], [(w / 2, y - .0036, .003), (w / 2, y + .0018, -.008)]])), [0, 1, .5]), facing(grid(A([[(-w / 2, y - .0036, .003), (-w / 2, y - .0058, .0005)], [(w / 2, y - .0036, .003), (w / 2, y - .0058, .0005)]])), [0, 0, 1])))
    b.btn('plastic', '#17181a', .010, .016, .006, (0, 0), .002)
SY = lambda x, z: .612 + (z - .84) * .34 - .020 * (1 - (x / .18) ** 2) + .05 * np.maximum(z - 1.075, 0)          # face of the centre stack
def stack(car):
    f = lambda q: np.c_[q[:, 0], SY(q[:, 0], q[:, 1]), q[:, 1]]; nn = fdn(f, [0, -1., .3]); br = lambda x, z, d=0.: (lambda p: Board(car, IN, p + nn(A([[x, z]]), p[None])[0] * d, nn(A([[x, z]]), p[None])[0]))(f(A([[x, z]]))[0])
    hw = CubicSpline([.818, .86, .92, 1.0, 1.08, 1.118], [.101, .124, .150, .169, .180, .160]); z = np.linspace(.818, 1.112, 26); o = np.r_[np.c_[hw(z), z], np.c_[-hw(z[::-1]), z[::-1]]]; o = Polygon(o).buffer(-.034).buffer(.034, quad_segs=4); wood = Polygon(np.r_[np.c_[np.interp((q := np.linspace(.858, 1.066, 9)), [.858, 1.066], [.100, .1135]), q], np.c_[-np.interp(q[::-1], [.858, 1.066], [.100, .1135]), q[::-1]]]).buffer(-.012).buffer(.012, quad_segs=3); vt = [Polygon(rrect(.034, .118, .012, 2) + [s * .1345, 1.018]) for s in (1, -1)]; vt = [affinity.rotate(affinity.skew(v, 0, 0), -s * 5) for v, s in zip(vt, (1, -1))]; tp = Polygon(rrect(.196, .028, .009, 2) + [0, 1.089])
    s = mesh_region(f, nn, o.difference(unary_union([wood, *vt, tp])), tol=.0014, ang=11, edge=.0011, maxlen=.10, nmax=300); car.add(IN, 'satin', '#c2c4c3', s.P, s.N, s.T); P, N, T = flange(s, .0035, .016, which=[0]); car.add(IN, 'satin', '#b0b2b1', P, N, T); P, N, T = flange(s, .0018, .010, which=range(1, len(s.rings))); car.add(IN, 'satin', '#9c9e9d', P, N, T); P, N, T = flange(s, .0035, .075, which=[0]); car.add(IN, 'plastic', LOWER, P - N * .0004, N, T)
    # vents beside the wood
    for g, sg in zip(vt, (1, -1)):
        back = mesh_region(offset(f, nn, .024), nn, g.buffer(.002), tol=.01, ang=30, edge=.003, nmax=20); car.add(IN, 'plastic', '#050506', back.P, back.N, back.T); b = br(sg * .1345, 1.018); M = rot((0, 0, 1), sg * 5.)
        for k in range(11): y = -.052 + .0104 * k; b.put('plastic', '#2e3032', move(join(facing(grid(A([[(-.016, y - .003, -.002), (-.016, y + .0015, -.013)], [(.016, y - .003, -.002), (.016, y + .0015, -.013)]])), [0, 1, .5]), facing(grid(A([[(-.016, y - .003, -.002), (-.016, y - .0048, -.004)], [(.016, y - .003, -.002), (.016, y - .0048, -.004)]])), [0, 0, 1])), M=M))
        b.btn('plastic', '#131415', .008, .014, .005, (0, .004), -.004)
    # top strip: small display with the hazard switch and the passenger bag light
    s = mesh_region(offset(f, nn, .006), nn, tp.buffer(.002), tol=.01, ang=30, edge=.002, nmax=20); car.add(IN, 'plastic', '#2a2c2e', s.P, s.N, s.T); b = br(0, 1.089, -.006); b.box('gloss', '#0b0c0d', .108, .020, .004, .004); b.text('glow_radio', '#5fc8a4', '10 42', .010, z=.0046); [b.btn('glow_radio', '#5fc8a4', .0014, .0014, .0003, (-.0018, y), .0044, 0) for y in (-.0022, .0022)]
    for x, t, c in ((-.077, 'tri', '#b5302a'), (.077, 'PASS', '#c9c9c5')):
        b.box('plastic', '#1d1f21', .034, .020, .004, .004, (x, 0)); 
        if t == 'tri': b.frame('gloss', c, A([(x - .0065, -.005), (x + .0065, -.005), (x, .0065)]), A([(x - .0035, -.0033), (x + .0035, -.0033), (x, .0030)]), .0002, .0042)
        else: b.text('gloss', c, t, .0048, (x, 0), .0044)
    # burl wood with the climate control
    s = mesh_region(offset(f, nn, .004), nn, wood.buffer(.002).difference(Polygon(rrect(.186, .090, .004, 2) + [0, .912])), tol=.0015, ang=9, edge=.001, nmax=120); car.add(IN, 'wood', '#6b2214', s.P, s.N, s.T, s.uv); b = br(0, 1.017, -.004)
    b.box('gloss', '#101213', .086, .017, .003, .003, (0, .031)); b.face('glow_radio', '#8fa58c', rrect(.066, .011, .001, 1) + [0, .031], .0033); b.text('gloss', '#1b211a', '72', .008, (-.018, .031), .0036); b.text('gloss', '#1b211a', 'AUTO', .004, (.012, .031), .0036)
    for x, t in ((-.066, 'REC'), (.057, 'FRS'), (.083, 'MODE')): b.btn('plastic', '#25272a', .022, .013, .0035, (x, .031)); b.text('glow_radio', '#9db0a6', t, .0034, (x, .031), .0039)
    for x, t in ((-.028, 'AUTO'), (0, 'OFF'), (.028, 'A/C')): b.btn('plastic', '#25272a', .026, .014, .0035, (x, .004)); b.text('glow_radio', '#c5d0ca', t, .0043, (x, .004), .0039)
    for x, t in ((-.019, 'FRONT'), (.019, 'REAR')): b.btn('plastic', '#25272a', .036, .013, .0035, (x, -.018)); b.text('glow_radio', '#c5d0ca', t, .0042, (x, -.018), .0039)
    for x, t in ((-.073, 'TEMP'), (.073, 'FAN')):
        b.ring('satin', '#8d8f90', .0195, .0245, .004, (x, -.004), 0, 26); b.knob('plastic', KNOB, .0195, .017, (x, -.004), 0, 26); b.btn('glow_radio', '#e8ebe6', .0016, .009, .0006, (x, .007), .0171, 0); b.text('satin', '#d8d3c6', t, .0045, (x, -.0345), .0006)
        for a in range(-120, 121, 40): b.disc('satin', '#d8d3c6', .0009, (x + .0272 * math.sin(math.radians(a)), -.004 + .0272 * math.cos(math.radians(a))), .0006, 5)
    # the later radio: single height, blue light, red cable
    b = br(0, .912, -.012); b.frame('plastic', '#101112', rrect(.190, .094, .004, 2), rrect(.182, .086, .003, 2), .010); b.face('plastic', '#050506', rrect(.184, .088, .003, 1), -.022); b.put('plastic', '#0c0d0e', facing(grid(np.stack([np.c_[rrect(.182, .086, .003, 1), np.full(8, .004)], np.c_[rrect(.182, .086, .003, 1), np.full(8, -.022)]], 1), close_u=True), lambda c: -c * [1, 1, 0]))
    r = b.sub(0, .018); r.box('gloss', '#0a0b0e', .180, .050, .010, .003); z = .0104; r.face('gloss', '#05060a', rrect(.104, .017, .002, 1) + [.006, .009], z); r.text('glow_radio', '#7fb4ff', 'WMUA 91.1', .0075, (-.002, .009), z + .0004); r.text('glow_radio', '#3f6bff', 'FM1', .0036, (.047, .0125), z + .0004); r.text('glow_radio', '#3f6bff', 'BT', .0036, (.047, .006), z + .0004)
    r.ring('glow_radio', '#2438ff', .0128, .0150, .001, (-.066, .002), z - .0004, 22); r.knob('plastic', '#17181c', .0125, .014, (-.066, .002), z, 20); r.btn('glow_radio', '#7f95ff', .0012, .006, .0004, (-.066, .009), z + .0141, 0)
    for k in range(6): x = -.034 + .0165 * k; r.btn('plastic', '#14161c', .0145, .0075, .0016, (x, -.0085), z); r.text('glow_radio', '#5a7bff', str(k + 1), .0045, (x, -.0085), z + .002); r.btn('glow_radio', '#1c2cff', .0145, .0011, .0004, (x, -.0142), z, 0)
    for x, y, t in ((.072, .014, 'SRC'), (.072, .0045, 'DSP'), (-.066, -.0185, 'EQ'), (.050, -.0195, 'RDM'), (-.040, .0205, 'BAND')): r.btn('plastic', '#14161c', .017, .0072, .0014, (x, y), z); r.text('glow_radio', '#6f8cff', t, .0036, (x, y), z + .0018)
    r.btn('glow_radio', '#1c2cff', .150, .0010, .0004, (0, -.0236), z, 0); r.text('satin', '#c9ccd2', 'Nobody', .0042, (.0, .0208), z + .0002); r.box('plastic', '#050506', .012, .008, .002, .002, (.072, -.011), z)
    b.put('rubber', '#060607', facing(grid(A([[(-.088, -.013, .004), (-.088, -.013, -.02)], [(.088, -.013, .004), (.088, -.013, -.02)]])), [0, 1, 0])); b.box('plastic', '#131415', .178, .004, .004, .001, (0, -.041), 0, 1)
    j = r.pt(.072, -.011, .012); v = CubicSpline([0, .12, .3, .55, .8, 1], [j, j + [.006, -.022, -.004], j + [.020, -.030, -.055], [.112, .545, .80], [.106, .43, .745], [.088, .33, .735]])(np.linspace(0, 1, 18)); car.solid(IN, 'gloss', '#d81f1c', tube(v, .0021, 5), 80); car.solid(IN, 'gloss', '#e8e6e2', tube([j - [0, -.004, 0], j + [.0055, -.020, -.003]], .0042, 8), 50)
    # second small holder on the left vent
    b = br(-.158, .945, .004); b.box('plastic', '#151617', .034, .040, .012, .006); b.box('rubber', '#0c0c0d', .040, .046, .006, .008, (0, 0), .012)
def cluster(car):
    c = A([-.372, .6955, 1.050]); b = Board(car, IN, c, (0, -.86, .50)); o = rrect(.350, .112, (.05, .05, .03, .03), 5); b.box('satin', '#c0c2c1', .350, .112, .006, .045, (0, 0), -.004, 5)
    for x, r, mx, st, lab, a0 in ((-.066, .0475, 8, 1, 'RPM', 130), (.066, .0475, 140, 20, 'MPH', 130)):
        b.ring('chrome', '#c9ccce', r - .003, r + .003, .005, (x, .002), .002, 34); b.disc('plastic', '#0a0b0c', r, (x, .002), .0024, 30); n = int(mx / st)
        for k in range(n * 2 + 1):
            a = math.radians(-a0 + 2 * a0 * k / (2 * n)); q = A([math.sin(a), math.cos(a)]); p, s_ = q * (r - .006), A([q[1], -q[0]]); L = .006 if k % 2 == 0 else .0035; w = .0007; pts = [p - s_ * w, p + s_ * w, p - q * L + s_ * w, p - q * L - s_ * w]; b.put('glow_dials', '#e9ece9', facing((np.c_[A(pts) + [x, .002], np.full(4, .0028)], A([(0, 1, 2), (0, 2, 3)])), [0, 0, 1]))
            if k % 2 == 0: b.text('glow_dials', '#eef0ee', str(k // 2 * st), .0058 if mx > 99 else .0070, (x + q[0] * (r - .0175), .002 + q[1] * (r - .0175)), .0029)
        b.text('glow_dials', '#aab3ae', lab, .0045, (x, .015), .0029); a = math.radians(-a0 + (0 if mx > 99 else 24)); q = A([math.sin(a), math.cos(a)]); s_ = A([q[1], -q[0]]); b.put('glow_dials', '#ff4a1c', facing((np.c_[A([-s_ * .0013 - q * .008, s_ * .0013 - q * .008, q * (r - .009)]) + [x, .002], np.full(3, .0045)], A([(0, 1, 2)])), [0, 0, 1])); b.knob('plastic', '#141516', .0065, .005, (x, .002), .003, 14); b.face('gloss', '#10140f', rrect(.030, .009, .001, 1) + [x, -.026], .0028); b.text('glow_dials', '#b9d6a0', '148302' if mx > 99 else 'P', .0055, (x, -.026), .0031)
    for x, t in ((-.142, 'H C'), (.142, 'F E')):
        b.ring('chrome', '#c9ccce', .019, .0215, .003, (x, -.004), .002, 20); b.disc('plastic', '#0a0b0c', .0195, (x, -.004), .0024, 18); b.text('glow_dials', '#e9ece9', t, .0055, (x, .002), .0029); b.put('glow_dials', '#ff4a1c', facing((A([(x - .001, -.014, .004), (x + .001, -.014, .004), (x + .005, .006, .004)]), A([(0, 1, 2)])), [0, 0, 1]))
SW, SA = A([-.372, .405, .985]), unit(A([0, -.905, .425]))                                       # steering wheel: middle, axis towards the driver
def steering(car):
    p = 'steering'; b = Board(car, p, SW, SA, (0, 0, 1)); n = 40; t = np.arange(n) * 2 * np.pi / n; R = .1875; a = np.arange(9) * 2 * np.pi / 9; ro = .0150 + .0022 * (np.abs(np.sin(t)) ** 6)[:, None] * 0
    ring = np.stack([np.stack([(R + ro[i] * np.cos(a)) * math.cos(t[i]), (R + ro[i] * np.cos(a)) * math.sin(t[i]), .0135 * np.sin(a) * 1.05], 1) for i in range(n)]); b.put('leather', '#2a2b2d', outward(grid(ring, close_u=True, close_v=True)), 70)
    k = np.stack([np.stack([(R - .0138 + .0012 * np.cos(q)) * np.cos(t[::1]), (R - .0138 + .0012 * np.cos(q)) * np.sin(t[::1]), np.full(n, .0045 + .0012 * np.sin(q))], 1) for q in np.linspace(0, 2 * np.pi, 3, False)], 1); b.put('soft', '#4c4e50', outward(grid(k, close_u=True, close_v=True)))
    # pad with the bag, a slightly raised shield
    pad = [(-.098, .040), (-.085, .056), (-.045, .066), (0, .068), (.045, .066), (.085, .056), (.098, .040), (.100, .010), (.088, -.030), (.066, -.062), (.040, -.076), (0, -.080), (-.040, -.076), (-.066, -.062), (-.088, -.030), (-.100, .010)]; pad = A(pad)[::-1] if not Polygon(pad).exterior.is_ccw else A(pad); lv = [(1.0, -.028), (1.02, .004), (.985, .016), (.90, .0225), (.55, .0290), (.2, .0305)]; b.put('soft', '#36383a', outward(loft([np.c_[pad * k, np.full(len(pad), z)] for k, z in lv])), 50); b.put('chrome', CHROME, move(emblem(.056, 26, 4), (0, .012, .0312), rot((1, 0, 0), 90) @ np.diag([1, 1, -1]) if False else A([[1, 0, 0], [0, 0, 1], [0, 1, 0]]).T), 70); b.text('soft', '#5a5c5e', 'SRS AIRBAG', .0050, (.0, -.040), .0286)
    for x, y0, y1, w0, w1 in ((1, .012, .020, .062, .040), (-1, .012, .020, .062, .040), (.62, -.055, -.128, .046, .036), (-.62, -.055, -.128, .046, .036)):
        a, e = A([x * .085, y0, .004]), A([x * (.180 if abs(x) == 1 else .218), y1, .0]); d = unit(e - a); u = unit(np.cross([0, 0, 1], d)); rr = [];
        for q, w, h in ((a, w0, .018), (a * .5 + e * .5 + [0, 0, -.006], (w0 + w1) / 2 * .92, .014), (e, w1, .011)): s = rrect(w, h, .005, 2); rr.append(q + np.outer(s[:, 0], u) + np.outer(s[:, 1], [0, 0, 1]))
        b.put('soft', '#2e3032', outward(loft(rr)), 45)
    for s, L in ((1, ('RES', 'SET')), (-1, ('VOL', 'CH'))):
        q = b.sub(s * .128, .016, .013); q.box('plastic', '#1b1c1e', .046, .036, .007, .006); [(q.btn('plastic', '#2b2d30', .036, .013, .003, (0, o), .007), q.text('satin', '#c9ccca', t, .0045, (0, o), .0104)) for o, t in zip((.008, -.008), L)]
    b.put('plastic', '#141516', outward(tube([(.080, -.050, .0), (.118, -.078, .012), (.140, -.092, .013)], [.006, .006, .009], 8)), 50); b.sub(.142, -.093, .022).text('satin', '#d0d3d1', 'CRUISE', .0036)
    # column, stalks, ignition with the red key tag (these stay still)
    c0, c1 = SW - SA * .035, SW - SA * .33; car.solid(IN, 'plastic', '#4a4c4e', outward(loft([q + rrect(w, h, .03, 3)[:, :1] * A([1., 0, 0]) + rrect(w, h, .03, 3)[:, 1:] * unit(np.cross([1., 0, 0], SA)) * -1 for q, w, h in ((c0, .10, .10), (c0 * .6 + c1 * .4, .115, .125), (c1, .12, .14))])), 50)
    for s in (1, -1): e = c0 + A([s * .045, .02, .012]); car.solid(IN, 'plastic', '#232527', outward(tube([e, e + A([s * .06, 0, .012]), e + A([s * .120, -.006, .024]), e + A([s * .150, -.008, .029])], [.0065, .006, .0085, .0095], 8)), 50); Board(car, IN, e + A([s * .128, -.0165, .025]), (0, -1, 0)).btn('satin', '#cfd1cf', .022, .004, .0005, (0, 0), 0, 0)
    k = c0 + A([.060, .045, -.030]); car.solid(IN, 'plastic', '#101112', outward(tube([k, k + A([.026, -.010, 0])], .017, 14)), 50); e = k + A([.030, -.012, 0]); car.solid(IN, 'steel', '#c8cacb', rbox((.030, .003, .010), .001, e + A([.008, 0, 0]), n=1)); car.solid(IN, 'plastic', '#17181a', rbox((.026, .009, .034), .004, e + A([.028, 0, -.006]), n=1)); car.solid(IN, 'steel', '#c8cacb', tube([e + [.034, 0, -.020], e + [.034, -.002, -.045]], .0012, 4)); car.solid(IN, 'fabric', '#cf1f24', outward(loft([e + A([.034, -.002, -.045]) + rrect(.020, .003, .001, 1)[:, :1] * A([1., 0, 0]) + rrect(.020, .003, .001, 1)[:, 1:] * A([0, 1., 0]) + A([0, y, z]) for y, z in ((0, 0), (-.003, -.030), (.002, -.062))])))
    for x, w, z in ((-.30, .045, .52), (-.43, .085, .53)): car.solid(IN, 'rubber', '#141414', rbox((w, .012, .06 if w > .05 else .11), .006, (x, .86, z), rot((1, 0, 0), 22), n=1)); car.solid(IN, 'steel', '#444', tube([(x, .87, z + .02), (x, .97, .72)], .007, 5)) if False else car.solid(IN, 'steel', '#55565a', tube([(x, .87, z + .02), (x, .97, .72)], .007, 5))
CP = lambda y: np.interp(y, [-.30, -.02, .10, .22, .30, .46, .56], [.690, .690, .668, .676, .705, .775, .835])             # height of the console along the car
def console(car):
    ys = np.r_[np.linspace(.60, .30, 9), np.linspace(.27, -.04, 9)]; hw = np.interp(ys, [-.1, .25, .5, .6], [.100, .104, .112, .118]); f = lambda q: np.c_[q[:, 0], q[:, 1], CP(q[:, 1]) + .000 * q[:, 0]]; nn = fdn(f, [0, 0, 1.])
    R = np.stack([np.c_[-hw - .012, ys, np.full(len(ys), .42)], np.c_[-hw - .006, ys, CP(ys) - .05], np.c_[-hw, ys, CP(ys) - .010], np.c_[-hw + .012, ys, CP(ys)], np.c_[-hw + .022, ys, CP(ys) - .002]], 1); m = facing(grid(R), [-1, 0, .5]); car.solid(IN, 'satin', '#b1b3b1', m, 50); car.solid(IN, 'satin', '#b1b3b1', (m[0] * [-1, 1, 1], m[1][:, ::-1]), 50)
    wy = lambda a, b, w: Polygon(rrect(w, b - a, .022, 4) + [0, (a + b) / 2]); W = wy(.268, .565, .186); plate_ = wy(.312, .470, .108); s = mesh_region(f, nn, W.difference(plate_), tol=.0015, ang=10, edge=.0012, maxlen=.09, nmax=160); car.add(IN, 'wood', '#6b2214', s.P + s.N * .0025, s.N, s.T, s.uv); P, N, T = flange(s, .0012, .006); car.add(IN, 'wood', '#4d170d', P + 0, N, T)
    s = mesh_region(offset(f, nn, .001), nn, plate_.buffer(.002), tol=.0012, ang=9, edge=.001, nmax=60); car.add(IN, 'gloss', '#0d0e10', s.P, s.N, s.T); at = lambda x, y, up=.0028: Board(car, IN, f(A([[x, y]]))[0] + nn(None, f(A([[x, y]])))[0] * up if False else f(A([[x, y]]))[0] + fdn(f, [0, 0, 1.])(A([[x, y]]), f(A([[x, y]])))[0] * up, fdn(f, [0, 0, 1.])(A([[x, y]]), f(A([[x, y]])))[0], (0, 1, 0))
    for k, (t, col) in enumerate((('P', '#e8ebe8'), ('R', '#ff3a2c'), ('N', '#57e3a0'), ('D', '#57e3a0'), ('3', '#e8ebe8'), ('2', '#e8ebe8'))): at(-.040, .446 - .0190 * k).text('glow_shift', col, t, .0088, z=.0002)
    at(-.012, .340).text('glow_shift', '#e8ebe8', 'L', .0088, z=.0002); b = at(.036, .350); b.btn('plastic', '#1b1d20', .022, .030, .003); b.text('glow_shift', '#d9dcd9', 'ECT', .0055, (0, .006), .0034); b.text('glow_shift', '#d9dcd9', 'SNOW', .0050, (0, -.005), .0034); at(.004, .392).box('plastic', '#050506', .030, .118, .001, .012, n=3)
    for x, t in ((-.072, '12V'), (.072, 'PASS')): b = at(x, .520); b.ring('chrome', '#b9bcbe', .0165, .0200, .004, n=22); b.disc('plastic', '#1a1b1d', .0168, z=.0022, n=20); b.text('satin', '#bcbfbd', t, .0050, (0, 0), .0026)
    # gear lever: boot and knob, own part, tilts forward and back
    g = 'gear'; c = f(A([[.004, .430]]))[0]; d = unit(A([0, .28, 1.])); fr = lambda t, w, l, r: c + d * t + rrect(w, l, r, 3)[:, :1] * A([1., 0, 0]) + rrect(w, l, r, 3)[:, 1:] * unit(np.cross(d, [1., 0, 0])); car.solid(g, 'steel', '#8d9092', outward(loft([fr(-.02, .012, .012, .005), fr(.05, .012, .012, .005)])), 60); car.solid(g, 'leather', '#1b1b1d', outward(loft([fr(.030, .028, .034, .010), fr(.050, .038, .050, .015), fr(.080, .046, .062, .020), fr(.105, .048, .066, .022), fr(.122, .042, .058, .020), fr(.131, .026, .036, .012)])), 60); car.solid(g, 'soft', '#5d5e60', tube([c + d * t + A([0, -.034, 0]) * k for t, k in ((.048, .75), (.08, .95), (.105, .98), (.124, .84))], .0016, 4), 60); car.solid(g, 'chrome', '#a9acae', rbox((.012, .020, .012), .004, c + d * .108 + A([-.025, 0, 0]), n=1))
    # tray, two cup holders, the dark bottle, armrest box
    t = Polygon(rrect(.178, .278, .020, 3) + [0, .119]); cups = [Point(-.0, .165).buffer(.043, quad_segs=5), Point(0, .062).buffer(.043, quad_segs=5)]; s = mesh_region(offset(f, nn, .001), nn, t.difference(unary_union(cups)), tol=.0015, ang=10, edge=.0009, maxlen=.06, nmax=160); car.add(IN, 'plastic', '#2b2c2e', s.P, s.N, s.T)
    for y in (.165, .062): z = float(CP(y)); car.solid(IN, 'plastic', '#191a1b', move(facing(revolve([(.043, 0), (.040, -.055), (0, -.056)], 20, 'z'), lambda c: A([0, 0, 0]) - c * [1, 1, 0] + [0, 0, .01]), (0, y, z)), 40)
    z = float(CP(.165)) - .052; prof = [(0, .0), (.034, .0), (.037, .004), (.037, .100), (.0365, .106), (.034, .112), (.0375, .114), (.0380, .136), (.034, .143), (.020, .146), (.018, .158), (0, .160)]; car.solid(IN, 'gloss', '#1a1c1f', move(facing(revolve(prof, 20, 'z'), lambda c: c * [1, 1, .3] + [0, 0, -.02]), (0, .165, z)), 40); car.solid(IN, 'plastic', '#2a2d31', tube([(-.028, .165, z + .143), (-.024, .165, z + .176), (.0, .165, z + .188), (.026, .165, z + .178), (.030, .165, z + .143)], .0045, 6), 60); car.solid(IN, 'plastic', '#101113', rbox((.018, .050, .012), .004, (0, .155, z + .164), n=1))
    car.solid(IN, 'satin', '#a6a8a6', rbox((.205, .30, .24), .012, (0, -.185, .555), n=2, bottom=False), 45); car.solid(IN, 'leather', HIDE2, rbox((.198, .300, .060), .022, (0, -.185, .705), n=3, k=2), 60); b = Board(car, IN, (0, -.336, .60), (0, -1, 0)); b.box('plastic', '#8f918f', .15, .10, .004, .010); [b.btn('plastic', '#3a3c3e', .13, .006, .002, (0, y), .004) for y in (.03, .018, .006)]; b.box('plastic', '#6c6e6d', .14, .035, .004, .008, (0, -.025), .004)
def seats(car):
    for s in (1, -1):
        x = s * .372; hh = lambda y: .600 + .16 * (y + .25)
        L = [((x, y, z), w, a, b, bo, 1) for y, z, w, a, b, bo in ((.222, .590, .205, .012, .012, 0), (.215, .600, .235, .045, .060, .004), (.170, .605, .250, .060, .080, .014), (.090, .602, .256, .058, .085, .022), (-.02, .590, .258, .052, .080, .028), (-.13, .578, .256, .050, .075, .028), (-.22, .570, .250, .045, .065, .020), (-.262, .568, .230, .012, .020, .0))]; car.solid(IN, 'leather', HIDE, cushion(L, -1), 62)
        d = unit(A([0, -.36, 1.])); o = A([x, -.215, .615]); L = [((o + d * t), w, a, b, bo) for t, w, a, b, bo in ((-.02, .205, .02, .03, 0), (.01, .232, .050, .050, .010), (.08, .246, .056, .060, .026), (.17, .254, .056, .062, .036), (.26, .256, .052, .060, .036), (.34, .248, .046, .056, .028), (.41, .228, .040, .050, .016), (.455, .198, .032, .042, .006), (.482, .150, .016, .024, 0))]; car.solid(IN, 'leather', HIDE, cushion(L, -1, fine=2), 62)
        # The driver sits upright. The posts rise from the shoulder into the pad behind the head.
        h = A([x, -.358, 1.259])
        pad = rot((1,0,0), 9)
        car.solid(IN, 'leather', HIDE, pillow((.284, .132, .205), h, pad, 3.2, 28, 13), 75)
        for q in (-.06,.06):
            stem = o + d*.458 + [q,0,0]
            car.solid(IN, 'chrome', '#b9bcbe', tube([stem, h+[q,-.01,-.074]], .006, 7), 60)
            car.solid(IN, 'plastic', '#565853', tube([stem, stem+[0,0,.029]], .012, 8), 55)
        M = np.stack(([1., 0, 0], np.cross(d, [1.,0,0]), d), 1)
        # Closed map pocket and welt embedded in the back shell.
        car.solid(IN, 'leather', HIDE2, rbox((.36,.045,.20), .018, o + M @ [0,-.065,.17], M))
        car.solid(IN, 'leather', '#6b6d69', rbox((.34,.016,.012), .005, o + M @ [0,-.085,.25], M))
        car.solid(IN, 'plastic', '#7f817d', rbox((.030, .36, .075), .012, (x + s * .262, -.03, .545), n=2), 50); car.solid(IN, 'plastic', '#4a4b4a', rbox((.40, .42, .10), .01, (x, -.02, .475), n=1, bottom=False)); car.solid(IN, 'plastic', '#55575a', rbox((.012, .055, .018), .004, (x + s * .280, .02, .565), n=1))
        # belt: from the pillar down to the seat, buckle at the inner side
        px = float(B.side([(-.262, 1.30)])[0, 0]) - .062; p = [(s * px, -.262, 1.315), (s * (px + .012), -.262, 1.05), (s * (px + .03), -.262, .75), (s * (px + .03), -.262, .52)]; car.solid(IN, 'fabric', '#6e6f6d', belt_strap(p), 60); car.solid(IN, 'plastic', '#8d8e8a', rbox((.028, .070, .05), .008, (s * px, -.262, 1.322), n=2), 50); i = A([s * .118, -.17, .625]); car.solid(IN, 'plastic', '#2a2b2c', rbox((.022, .034, .075), .006, i, rot((1, 0, 0), 18), n=1)); car.solid(IN, 'plastic', '#c8201e', rbox((.013, .022, .012), .003, i + [0, -.012, .036], rot((1, 0, 0), 18), n=1))
        for q in (-.17, .17):
            car.solid(IN, 'steel', '#4c4d4f', rbox((.029, .41, .025), .004, (x+q, -.02, .403)))
    # back bench 60/40 with three head restraints
    for x0, x1 in ((-.640, .158), (.164, .640)):
        x, w = (x0 + x1) / 2, (x1 - x0) / 2; k = w / .24; q = .012
        L = [((x, y, z), w * v, a, b, bo) for y, z, v, a, b, bo in ((-.705, .625, .94, .01, .01, 0), (-.712, .640, .99, .045, .070, .003), (-.76, .655, 1., .062, .080, .008), (-.86, .652, 1., .060, .08, .014), (-1.0, .640, 1., .052, .08, .014), (-1.13, .630, .99, .040, .07, .008), (-1.17, .63, .95, .01, .02, 0))]; car.solid(IN, 'leather', HIDE, cushion(L, -1), 62)
        d = unit(A([0, -.42, 1.])); o = A([x, -1.145, .665]); L = [((o + d * t), w * v, a, b, bo) for t, v, a, b, bo in ((-.02, .94, .01, .02, 0), (.01, .99, .045, .045, .004), (.10, 1., .055, .05, .014), (.24, 1., .054, .05, .016), (.36, 1., .046, .046, .012), (.43, .985, .034, .040, .005), (.46, .94, .012, .02, 0))]; car.solid(IN, 'leather', HIDE, cushion(L, -1), 62)
        car.solid(IN, 'plastic', '#55575a', rbox((2*w-.07, .33, .14), .018, (x, -.96, .535)))
    # Stowed centre armrest on the wide half of the 60/40 bench. The middle seat stays usable.
    arm = Board(car, IN, A([0, -1.145, .665]) + d*.246, np.cross(d,[1.,0.,0.]), d)
    arm.put('leather', '#51534f', rbox((.280,.345,.029),.014,(0,0,.0535)))
    arm.put('leather', HIDE, rbox((.269,.334,.040),.019,(0,0,.052)))
    arm.btn('fabric', '#5b5c58', .039, .057, .005, (0,.143), .072)
    for x, w in ((-.43, .25), (0, .20), (.43, .25)):
        h = A([x, -1.145, .665]) + d * (.545 if x else .51); M = np.stack([A([1., 0, 0]), np.cross(d, [1., 0, 0]), d], 1); car.solid(IN, 'leather', HIDE, pillow((w, .095, .145 if x else .11), h, M, 3.4, 16, 7), 70); [car.solid(IN, 'chrome', '#b9bcbe', tube([h - d * .11 + A([q, 0, 0]), h - d * .05 + A([q, 0, 0])], .005, 5), 60) for q in (-.045, .045)]
    car.solid(IN, 'fabric', '#6e6f6d', belt_strap([(-.15,-1.32,1.08), (-.15,-1.23,1.01),
        (-.15,-1.10,.73), (-.15,-1.10,.68)], side=(1,0,0)))
    # Put each height adjuster on the narrow C-pillar ahead of the quarter glass.
    for side in (-1,1):
        top = A([side*.644, -1.167, 1.285])
        width = float(B.side([(-1.167,1.285)])[0,0]) - .036
        anchor = ((width+.634)*side/2, -1.167, 1.285)
        car.solid(IN,'plastic',LINE,rbox((width-.634,.047,.083),.011,anchor))
        car.solid(IN,'plastic','#666663',rbox((.027,.063,.037),.008,top))
        belt = [top, (side*.600,-1.158,1.052), (side*.549,-1.087,.838), (side*.52,-1.038,.674)]
        car.solid(IN,'fabric','#6e6f6d',belt_strap(belt,side=(1,.16,0)),60)
        car.solid(IN,'satin','#7a7c7b',rbox((.061,.016,.028),.004, belt[2],n=1))
    for x in (-.20, .06, .24): car.solid(IN, 'plastic', '#2a2b2c', rbox((.030, .020, .060), .005, (x, -1.065, .725), rot((1, 0, 0), 25), n=1)); car.solid(IN, 'plastic', '#c8201e', rbox((.020, .012, .010), .003, (x, -1.082, .757), rot((1, 0, 0), 25), n=1))
    for x in (-.20,.06,.24):
        car.solid(IN, 'fabric', '#2a2b2c', tube([(x,-1.05,.65),(x,-1.06,.71)], .009, 5))
    third_row(car)

def third_row(car):
    # Two stitched seating areas on one folding frame. X cross spine points
    # aft on an upright back, so use -1 for the bolstered face throughout.
    M = rot((1,0,0), 15)
    d = M[:,2]
    o = A([0,-1.855,.69])
    car.solid(IN, 'plastic', '#55575a', rbox((.96,.36,.14), .02, (0,-1.67,.57)))
    car.solid(IN, 'fabric', CARPET, rbox((.94,.04,.43), .015, o + M @ [0,-.051,.20], M))
    for s in (-1,1):
        x = s*.25
        base = o + [x,0,0]
        pan = [((x,y,.674), w, a, a+.015, .014) for y,w,a in
               ((-1.455,.218,.012), (-1.49,.246,.054), (-1.57,.249,.062),
                (-1.74,.249,.051), (-1.83,.245,.04), (-1.875,.22,.012))]
        back = [(base+d*t,w,a,a,.016) for t,w,a in
                ((-.035,.23,.015), (.01,.246,.045), (.14,.249,.055),
                 (.31,.249,.046), (.40,.24,.036), (.43,.21,.014))]
        for rows in (pan,back):
            car.solid(IN, 'leather', HIDE, cushion(rows,-1), 62)
        car.solid(IN, 'leather', HIDE, pillow((.24,.093,.14), base+d*.518, M, 3.4))
        for q in (-.05,.05):
            car.solid(IN, 'chrome', '#b9bcbe', tube([base+[q,0,0]+d*t for t in (.407,.48)], .006, 6))
        car.solid(IN, 'steel', '#55575a', tube([(s*r,-1.84,.676) for r in (.43,.509)], .033, 10))
        # Retracted webbing from quarter trim to outboard hinge
        car.solid(IN, 'plastic', LINE, rbox((.105,.065,.054), .01, (s*.623,-1.94,1.295)))
        path = [(s*.58,-1.94,1.29),(s*.52,-1.88,1.04),(s*.514,-1.81,.77),(s*.505,-1.84,.68)]
        car.solid(IN, 'fabric', '#6e6f6d', belt_strap(path), 60)
        car.solid(IN,'satin','#7a7c7b',rbox((.018,.064,.030),.004,path[2],n=1))
        b = A([s*.04,-1.785,.73])
        car.solid(IN, 'plastic', '#2a2b2c', rbox((.038,.032,.08), .006, b, M))
        car.solid(IN, 'plastic', '#c8201e', rbox((.026,.019,.012), .003, b+d*.043, M))
        # Molded wheel-house armrest, with a dark well and a raised retaining rim.
        shelf = Board(car,IN,(s*.483,-1.625,.965),(0,0,1),(0,1,0))
        shelf.box('plastic','#989790',.188,.357,.075,.023,z=-.074)
        shelf.ring('plastic','#777773',.040,.052,.008,(0,.071),.001)
        shelf.disc('rubber','#202120',.042,(0,.071),.002)
        shelf.ring('rubber','#434541',.032,.040,.004,(0,.071),.002)
        if s > 0:
            shelf.box('plastic','#585954',.074,.086,.009,.004,(0,-.074),.001)
            shelf.knob('plastic','#30312f',.022,.014,(0,-.074),.01)
            shelf.btn('plastic','#cdcdc8',.003,.012,.002,(0,-.064),.024)

    panel = Board(car, IN, o+M@[0,-.071,.20], -M[:,1], d)
    panel.box('plastic','#373733',.139,.043,.009,.004,(.29,.131))
    panel.btn('plastic','#83837c',.114,.017,.006,(.29,.136),.008)

def rim(car, part, slot, col, loop, top, prof, crease=50, d=(0, 0, -1), two=False):
    """Strip round a loop in the plan view. prof: (outwards, below the roof skin)."""
    g = Polygon(loop); q = [A(r) for r in [loop]][0]; t = unit(np.roll(q, -1, 0) - np.roll(q, 1, 0)); o = np.c_[t[:, 1], -t[:, 0]] * (1 if g.exterior.is_ccw else -1); R = []
    for a, b in prof: p = top(q + o * a); R.append(p - [0, 0, 1] * np.full((len(p), 3), b))
    m = facing(grid(np.stack(R, 1), close_u=True), d); car.solid(part, slot, col, both(m) if two else m, crease)
def lining(car):
    # roof lining with a rolled edge at the sunroof
    ytop = G['ytop']; xt = np.linspace(0, .575, 14); r = Polygon(np.r_[np.c_[xt, ytop(xt) + .014], np.c_[xt[::-1], np.full(14, -1.955)], np.c_[-xt, np.full(14, -1.955)], np.c_[-xt[::-1], ytop(xt[::-1]) + .014]]).buffer(0); hole = rrect(.800 + .10, .465 + .10, .101, 5) + [0, -.075]; bul = lambda q: .046 + .005 * np.clip((q[:, 1] - .06) / .2, 0, 1) - .006 * np.clip((-q[:, 1] - 1.6) / .3, 0, 1); S = offset(TS, B.nrm, bul); s = mesh_region(S, B.nrm, r.difference(Polygon(hole)), tol=.003, ang=6, edge=.002, maxlen=.22, nmax=230, cand=.05); car.add(IN, 'fabric', LINE, s.P, -s.N, s.T[:, ::-1])
    lp = rrect(.800 - .004, .465 - .004, .05, 5) + [0, -.075]; rim(car, IN, 'fabric', LINE, lp, TS, [(.058, .0475), (.040, .054), (.030, .056), (.022, .052), (.019, .044), (.019, .034)], 70, lambda c: A([0, -.075, 0]) - c * [1, 1, 0] + [0, 0, -.3]); rim(car, IN, 'gloss', '#0b0b0d', lp, TS, [(.019, .036), (.012, .040), (.010, .030), (.004, .030), (.002, .022), (.0005, .004)], 40, lambda c: A([0, -.075, 1.6]) - c)
    rim(car, 'body', 'frame', '#0d0d0e', lp, TS, [(.014, .0100), (.0035, .0112), (-.004, .010), (-.002, .0025), (.003, .0008)], 60, lambda c: A([0, -.075, 1.8]) - c)
    for x in (-.405, .405): car.solid(IN, 'plastic', '#17181a', rbox((.014, .42, .010), .003, (x, -.075, float(TS(A([[abs(x), -.075]]))[0, 2]) - .036), n=1))
    # glass panel and shade, standing open: pushed back under the roof skin
    for part, dz, slot, col, th in (('sunroof_glass', .0165, 'glass_dark', '#3a4240', .004), ('sunroof_shade', .0335, 'fabric', '#a7a49b', .006)):
        p = Polygon(rrect(.790, .455, .045, 4) + [0, -.075 - .45]); s = mesh_region(offset(TS, B.nrm, dz), B.nrm, p, tol=.003, ang=8, edge=.0015, nmax=60); car.add(part, slot, col, s.P, s.N, s.T); car.add(part, slot, col, s.P - s.N * th, -s.N, s.T[:, ::-1]); P, N, T = flange(s, .0005, th); car.add(part, 'rubber' if 'glass' in part else 'plastic', '#101011' if 'glass' in part else '#8f8c84', P, N, T)
    b = Board(car, 'sunroof_shade', S1(TS, 0, -.355) - [0, 0, .040], (0, 0, -1), (0, 1, 0)); b.box('plastic', '#8f8c84', .10, .022, .004, .005)
    # the same side frame seen from within: pillars, roof edge, quarter
    g = largest(G['frame'].difference(box(-9, 0, 99, 1.02))); f = offset(B.surf, B.nrm, .043); s = mesh_region(f, B.nrm, g, tol=.004, ang=12, edge=.004, maxlen=.35, nmax=240, squash=.9, cand=.03); up = s.P[:, 2]
    for sg in (1, -1): car.add(IN, 'plastic', '#b0ada5', s.P * [sg, 1, 1], -s.N * [sg, 1, 1], s.T[:, ::-1] if sg > 0 else s.T)
    for k in ('door_f', 'door_r'): ribbon(car, IN, '#26282a', G[k], [(.021, .0485), (.031, .0515), (.018, .060), (-.004, .058), (-.010, .0425)], IN, slot='rubber', inner=True)
    ribbon(car, IN, '#26282a', G['gate'], [(.024, .054), (.034, .057), (.018, .066), (-.004, .062), (-.012, .042)], slot='rubber', inner=True)
    rim(car, IN, 'frame', '#aeaba3', rings_of(G['screen'])[0][::2], TS, [(-.013, .0074), (-.001, .051)], 40, lambda c: A([0, .75, .8]) - c)
    q = G['quarter_hole']; ribbon(car, IN, '#9c9992', q, [(.026, .0100), (.010, .014), (-.004, .046)], IN, slot='frame')
    # overhead console: two lamps, switches, glasses box
    b = Board(car, IN, (0, .272, 1.500), (0, -.393, -.919), (0, -.919, .393)); b.box('plastic', '#a3a19a', .206, .188, .066, .034, (0, 0), -.05, 4); b.put('plastic', '#a3a19a', facing(fan(np.c_[rrect(.200, .182, .032, 3), np.full(16, -.048)]), [0, 0, -1]))
    for x in (-.056, .056): b.box('plastic', '#8f8d87', .058, .050, .001, .010, (x, .038 * -1 + .07), .016, 3); b.box('glow_dome', '#f3efdf', .050, .040, .003, .008, (x, .032), .0165, 3)
    b.box('plastic', '#85837d', .046, .056, .002, .006, (0, .032), .016); [b.btn('plastic', '#4b4c4d', .015, .030, .005, (x, .032), .018) for x in (-.010, .010)]; b.frame('plastic', '#7f7d77', rrect(.150, .062, .012, 3) + [0, -.040], rrect(.146, .058, .011, 3) + [0, -.040], .0012, .0157); b.btn('plastic', '#8f8d87', .040, .008, .002, (0, -.060), .016)
    p = box(.545, .22, .68, .43).difference(G['screen'].buffer(-.010)); s = mesh_region(offset(TS, B.nrm, .050), B.nrm, largest(p), tol=.004, ang=14, edge=.004, nmax=30, cand=.03)
    for sg in (1, -1): car.add(IN, 'plastic', '#aeaba3', s.P * [sg, 1, 1], -s.N * [sg, 1, 1], s.T[:, ::-1] if sg > 0 else s.T)
    # visors with their warning labels
    for sg in (1, -1):
        c = A([sg * .356, .285, 1.497]); b = Board(car, IN, c, (0, -.393, -.919), (0, -.919, .393)); b.box('soft', '#9d9b95', .425, .195, .018, .032, (0, 0), -.009, 4); b.put('soft', '#9d9b95', facing(fan(np.c_[rrect(.420, .190, .032, 3), np.full(16, -.009)]), [0, 0, -1])); b.box('plastic', '#83817c', .040, .075, .004, .010, (-sg * .160, -.012), .009, 3); b.box('plastic', '#6f6d69', .016, .06, .003, .006, (-sg * .160, -.012), .013)
        car.solid(IN, 'plastic', '#8f8d87', tube([b.pt(-.205, -.090, 0), b.pt(.205, -.090, 0)], .008, 6), 60); z = .0094; x0 = -.045 if sg < 0 else -.030
        w = .100 if sg > 0 else .115; b.btn('gloss', '#e9e8e2', w, .060, .0003, (x0, .002), z, 0); b.btn('gloss', '#f2c21d', w, .0125, .0004, (x0, .026), z + .0001, 0); b.text('gloss', '#15161a', 'WARNING', .0068, (x0, .026), z + .0008)
        for k in range(5): b.btn('gloss', '#5b5c60', w * (.50 if k % 2 else .56), .0018, .0002, (x0 + .016, .0145 - .0052 * k), z + .0003, 0)
        b.btn('gloss', '#2a2b30', .020, .016, .0002, (x0 - w * .34, .006), z + .0003, 0)
        if sg < 0: b.btn('gloss', '#1d2f52', w, .022, .0004, (x0, -.019), z + .0001, 0); b.text('gloss', '#f2c21d', 'AIRBAG WARNING', .0062, (x0 + .006, -.014), z + .0008); b.text('gloss', '#f2c21d', 'FLIP VISOR OVER', .0040, (x0 + .006, -.024), z + .0008)
    # mirror on the glass with the compass letter
    c = A([.0, .455, 1.408]); n = unit(A([-.13, -1., -.06])); b = Board(car, IN, c, n); o = rrect(.252, .072, (.030, .030, .034, .034), 5); b.put('plastic', '#1a1b1c', outward(loft([np.c_[o * [.80, .60], np.full(len(o), -.034)], np.c_[o * [.95, .88], np.full(len(o), -.022)], np.c_[o, np.full(len(o), -.004)], np.c_[o * [.985, .96], np.full(len(o), .002)]])), 50); b.face('mirror', '#7f8a90', o * [.965, .90], .0024); b.btn('gloss', '#0a0c0b', .022, .013, .0004, (.092, .014), .0026, 0); b.text('glow_compass', '#45f0b8', 'S', .0088, (.092, .014), .0034); [b.btn('plastic', '#0c0d0e', .012, .005, .002, (x, -.0318), .0025) for x in (-.02, .02)]
    g_ = S1(TS, 0, .515); car.solid(IN, 'plastic', '#1a1b1c', tube([c + [0, .02, .02], c + [0, .035, .055], g_ - [0, .006, .012]], [.009, .008, .012], 8), 60); Board(car, IN, g_ - [0, .002, .007], (0, -.55, -.85), (0, 1, 0)).disc('frame', '#1a1b1c', .022, n=14)
    # grab handles over the doors
    for sg in (1, -1):
        for y in ((.20, -.62) if sg > 0 else (-.62,)):
            t = np.linspace(-1, 1, 9); p = B.surf(np.c_[B.uv(B.side(np.c_[y + .11 * t, np.full(9, 1.50)]))]); p = B.surf(np.c_[B.u2 + B.YF0 - (y + .11 * t), np.full(9, 1.63)]); n = B.grad(p); p = p - n * (.046 + .036 * (1 - np.abs(t) ** 5))[:, None]; car.solid(IN, 'plastic', '#a7a49c', outward(sweep(p * [sg, 1, 1], rrect(.018, .016, .006, 2), up=(0, 0, 1))), 60)
    # inspection sticker low in the right corner of the glass, phone holder left on the glass
    c = S1(TS, .545, .985); n = -B.grad(c[None])[0]; b = Board(car, IN, c + n * .009, n, (0, -.6, .8)); b.btn('plate', '#d9e7ec', .070, .046, .0004, (0, 0), 0, 0); b.btn('gloss', '#2a86b8', .070, .010, .0003, (0, .018), .0003, 0); b.btn('gloss', '#2a86b8', .070, .004, .0003, (0, -.021), .0003, 0); b.text('gloss', '#10202a', '8', .018, (0, 0), .0008)
    c = S1(TS, -.545, .84); n = -B.grad(c[None] * [-1, 1, 1])[0] * [-1, 1, 1]; b = Board(car, IN, c + n * .008, n, (0, -.6, .8)); b.turn('rubber', '#111213', [(0, .022), (.012, .021), (.018, .012), (.034, .004), (.036, 0)], n=20); e = c + n * .030; h = A([-.560, .735, 1.165]); car.solid(IN, 'plastic', '#17181a', tube([e, (e + h) / 2 + [0, 0, .010], h + [0, .012, 0]], [.010, .008, .009], 8), 60); b = Board(car, IN, h, (.22, -1, .05)); b.box('plastic', '#1b1d1f', .066, .105, .016, .010, (0, 0), -.008, 3); b.box('rubber', '#2a2d30', .044, .080, .003, .006, (0, .0), .008, 2); [b.box('plastic', '#101112', .010, .050, .030, .004, (x, .008), -.006, 2) for x in (-.040, .040)]; b.box('plastic', '#101112', .040, .010, .028, .003, (0, -.056), -.006, 1)
def floor(car):
    ys = [.92, .60, .30, 0, -.35, -.62, -.70, -1.18]; z = [.415, .405, .40, .40, .40, .405, .47, .50]; xs = np.linspace(-.76, .76, 13); tn = .09 * np.exp(-(xs / .13) ** 4); R = np.stack([np.c_[xs, np.full(13, y), h + tn] for y, h in zip(ys, z)], 1); car.solid(IN, 'fabric', CARPET, facing(grid(R), [0, 0, 1]), 50)
    for x, y, w, l in ((-.40, .50, .44, .62), (.40, .50, .44, .62), (-.38, -.50, .46, .36), (.38, -.50, .46, .36)):
        car.solid(IN, 'rubber', '#262728', rbox((w, l, .008), .004, (x, y, .412), n=2, bottom=False)); [Board(car, IN, (x, y - l * .38 + l * .76 * k / 7, .416), (0, 0, 1), (0, 1, 0)).btn('rubber', '#1b1c1d', w * .8, .010, .004) for k in range(8)] if y > 0 else None
    # sill trim inside the door openings
    for s in (1, -1): R = np.stack([np.c_[np.full(6, s * .755), np.linspace(.90, -1.0, 6), np.full(6, .40)], np.c_[np.full(6, s * .765), np.linspace(.90, -1.0, 6), np.full(6, .435)], np.c_[np.full(6, s * .84), np.linspace(.90, -1.0, 6), np.full(6, .435)], np.c_[np.full(6, s * .855), np.linspace(.90, -1.0, 6), np.full(6, .39)]], 1); car.solid(IN, 'plastic', '#7e7c76', facing(grid(R), [0, 0, 1]), 50)
    # boot: carpet, side trims over the wheel houses, sill at the back, cover for the spare
    zc = .705; yb = -2.255
    # Continuous carpet from under row two, with returns to the arch liners.
    lip = R[:,-1].copy()
    lip[:,1:] = [-1.20,.50]
    car.solid(IN, 'fabric', CARPET, grid(np.stack([lip,R[:,-1]],1)))
    profile = [(-1.20,.50),(-1.83,.50),(-1.89,zc),(yb,zc)]
    car.solid(IN, 'fabric', CARPET, grid(A([[(x,y,z) for y,z in profile] for x in (.60,-.60)])))
    for s in (-1,1):
        car.solid(IN, 'plastic', '#a29f97', rbox((.078,.78,.25), .014, (s*.569,-1.50,.61)))
        car.solid(IN, 'plastic', '#a29f97', rbox((.05,.46,.24), .014, (s*.578,-1.84,.87)))
    b = Board(car, IN, (.25,-2.13,zc), (0,0,1), (0,1,0))
    b.box('plastic', '#3a3936', .10,.028,.004,.008)
    xb = np.linspace(-.60, .60, 7); yr = B.rear(np.c_[xb, np.full(7, .738)])[:, 1]
    car.solid(IN, 'plastic', '#55534e', facing(grid(np.stack([np.c_[xb, np.full(7, yb), np.full(7, zc + .001)], np.c_[xb, np.full(7, yb - .012), np.full(7, zc + .026)], np.c_[xb, yr + .030, np.full(7, zc + .026)], np.c_[xb, yr + .008, np.full(7, .738)], np.c_[xb, yr + .006, np.full(7, .70)]], 1)), [0, 0, 1]), 45)
    for s in (1, -1):
        y = np.linspace(-1.28, -2.17, 9); hump = .030 * np.exp(-((y + 1.40) / .30) ** 4); a = np.c_[.585 - hump, y, np.full(9, zc - .004)]; w = B.side(np.c_[y, np.full(9, 1.125)])[:, 0] - .05; R = np.stack([a, a + np.c_[-.012 + 0 * y, 0 * y, .06 + 0 * y], np.c_[.575 - hump, y, np.full(9, .98)], np.c_[.590 - hump, y, np.full(9, 1.030)], np.c_[.62 + 0 * y, y, np.full(9, 1.050)], np.c_[w, y, np.full(9, 1.085)], np.c_[w + .02, y, np.full(9, 1.15)]], 1); zz = R[-1, :, 2]; R = tuck(R, .046); xe = np.interp(zz, [.70, .762, .85, .98, 1.08, 1.15], [.545, .562, .580, .620, .656, .664]); e = B.rear(np.c_[xe, np.maximum(zz, .75)]) + [0, .050, 0]; e[:, 2] = zz; R = np.concatenate([R, e[None]]) * [s, 1, 1]; car.solid(IN, 'plastic', '#a29f97', facing(grid(R), [-s, 0, .3]), 50); b = Board(car, IN, (s * .553, -1.80, .87), (-s, 0, .06)); b.frame('plastic', '#8a8780', rrect(.26, .20, .03, 3), rrect(.25, .19, .028, 3), .002); b.box('plastic', '#85827b', .05, .02, .005, .005, (0, .07)); Board(car, IN, (s * .56, -2.02, .92), (-s, 0, .06)).box('glow_dome', '#efe9d8', .07, .035, .008, .006)
CARD = lambda y, z: .070 + .012 * np.exp(-((z - .85) / .07) ** 2) - .010 * sstep(1.0, 1.08, z)
def NB(c): return -B.grad(B.side([(c[1], c[2])]))[0]
def beside(car):
    """Trim between the back bench and the door opening, over the wheel house."""
    z = A([.42, .60, .74, .88, 1.05, 1.16]); y = A([-.860, -.940, -1.035, -1.128, -1.160, -1.160]); x = B.side(np.c_[y, z])[:, 0] - .046; R = np.stack([np.c_[x, y + .024, z], np.c_[x - .03, y + .004, z], np.c_[np.full(6, .66), y - .045, z], np.c_[np.full(6, .54), [-1.10, -1.14, -1.18, -1.22, -1.28, -1.31], z]], 1); R = tuck(R, .045)
    for s in (1, -1): car.solid(IN, 'plastic', '#a29f97', both(facing(grid(R * [s, 1, 1]), [-s * .4, 1, 0])), 50)
def doorcards(car):
    saved = B.dents, B.cups; B.dents = []; B.cups = []; f0 = B.surf; J = lambda y, z: B.side(np.c_[np.atleast_1d(y), np.atleast_1d(z)]) - np.c_[CARD(np.atleast_1d(y), np.atleast_1d(z)), np.zeros((len(np.atleast_1d(y)), 2))]
    for k, nm, r, arm, hy, sy in (('f', 'door_fr_in', G['skin_f'], (.62, -.10), .52, .60), ('r', 'door_rr_in', G['skin_r'], (-.33, -.84), -.40, -.42)):
        ml = nm.replace('r_in', 'l_in'); P = B.surf(dense(rings_of(r)[0], .02)); q = Polygon(P[:, 1:]).buffer(0).buffer(-.024); q = largest(q.intersection(box(-9, .40, 9, 1.10))); f = lambda p: J(p[:, 0], p[:, 1]); nn = fdn(f, [-1., 0, 0]); lowr = box(-9, 0, 9, .800); mid = box(-9, .800, 9, .905); hi = box(-9, .905, 9, 9)
        for z, col, sl, nm_ in ((lowr, '#94928b', 'plastic', 80), (mid, HIDE2, 'leather', 50), (hi, DOORG, 'soft', 80)): s = mesh_region(f, nn, largest(q.intersection(z)), tol=.003, ang=12, edge=.003, maxlen=.25, nmax=nm_, cand=.025); car.add(nm, sl, col, s.P, s.N, s.T, None, ml)
        ribbon(car, nm, '#77756f', r, [(.020, .080), (.004, .040), (.003, .012)], ml, slot='plastic') if False else None
        ribbon(car, nm, JAMB, G['door_' + k], [(.0035, .010), (.0065, .037), (.028, .0412)], ml, inner=True)
        # outer rim of the card to the skin
        s = mesh_region(f, nn, q, tol=.05, ang=90, edge=.004, nmax=10); P, N, T = flange(s, .0, .052); car.add(nm, 'frame', '#6d6b66', P, N, T, None, ml)
        # armrest top with the burl switch panel
        ya, yb = arm; t = np.linspace(0, 1, 9); w = .052 * np.minimum(1, np.minimum(t / .16, (1 - t) / .10)) ** .5 + .006; yy = ya + (yb - ya) * t; e = J(yy, np.full(9, .88)); zt = .892 + .012 * np.cos(t * math.pi); R9 = np.stack([e * [1, 1, 0] + np.c_[a * w + .004, 0 * t, zt + h] for a, h in ((0, .006), (-.75, .004), (-.97, -.008), (-1, -.030), (-.80, -.070), (-.30, -.110), (.0, -.120))], 1); car.solid(nm, 'leather', '#3b3e42', join(facing(grid(R9), [-1, 0, .2]), facing(fan(R9[0]), [0, 1, 0]), facing(fan(R9[-1]), [0, -1, 0])), 50, ml)
        c = J((ya + yb) / 2 + .10 * np.sign(ya - yb) * (1 if k == 'f' else .6), .905)[0]; b = Board(car, nm, c + [-.026, 0, -.002], (-.22, 0, .97), (1, 0, 0), ml); L = .30 if k == 'f' else .17; b.box('wood', '#6b2214', L, .050, .006, .018, (0, .0), -.001, 3); n = 4 if k == 'f' else 1
        for i in range(n): x = (i - (n - 1) / 2) * .046; b.btn('plastic', '#1a1b1d', .032, .024, .003, (x, -.002), .004); b.btn('plastic', '#34373a', .018, .014, .005, (x, -.001), .007)
        # handle: dark cup with a chrome lever
        c = J(hy, .985)[0]; b = Board(car, nm, c, (-1, 0, .05), (0, 0, 1), ml); b.frame('plastic', '#8f908c', rrect(.128, .062, .022, 3), rrect(.112, .046, .018, 3), .005); b.face('plastic', '#3d3e3e', rrect(.114, .048, .018, 3), .0006); b.put('chrome', '#cfd2d4', outward(sweep([(-.045, -.002, .004), (-.030, 0, .012), (0, .002, .014), (.030, .003, .011), (.042, .003, .004)], rrect(.016, .007, .003, 1), up=(0, 0, 1))), 60)
        # speaker, pull pocket, lower map pocket
        c = J(sy, .60 if k == 'f' else .62)[0]; b = Board(car, nm, c + [-.002, 0, 0], NB(c), (0, 0, 1), ml); R_ = .082 if k == 'f' else .070; b.ring('plastic', '#85837d', R_, R_ + .010, .006, n=18); b.disc('plastic', '#4a4a48', R_ + .002, z=.0022, n=18); [b.ring('plastic', '#66655f', R_ * a, R_ * a + .003, .001, (0, 0),   .0024, 14) for a in (.55,)]
        c = J((sy - .42) if k == 'f' else sy - .26, .52)[0]; b = Board(car, nm, c + [-.004, 0, 0], NB(c), (0, 0, 1), ml); b.box('plastic', '#8a8881', .40 if k == 'f' else .22, .13, .028, .02, (0, 0), -.004, 3); b.box('plastic', '#3b3a37', .37 if k == 'f' else .19, .014, .002, .004, (0, .056), .023)
        # window frame from within, rubber at the glass
        g = G['frame_' + k]; s = mesh_region(offset(f0, B.nrm, .040), B.nrm, largest(g.intersection(inset(G['door_' + k], .024, B.surf))), tol=.004, ang=14, edge=.0035, nmax=110, cand=.02); car.add(nm, 'frame', '#3a3b3c', s.P, -s.N, s.T[:, ::-1], None, ml)
        for w in (('win_f',) if k == 'f' else ('win_r', 'win_r2')): ribbon(car, nm, '#141516', G[w], [(-.006, .0150), (.0045, .0153), (.0035, .042)], ml, slot='rubber')
        y = np.linspace(P0 := q.bounds[0] + .02, q.bounds[2] - .03, 8); a = J(y, np.minimum(belt(y) - .004, 1.098)); e = B.side(np.c_[y, belt(y) + .008]) - [.030, 0, 0]; car.solid(nm, 'frame', '#777873', facing(grid(np.stack([a + [0, 0, -.006], a + [.008, 0, .006], e], 1)), [-.5, 0, 1]), 60, ml)
    c = J(.56, 1.035)[0]; b = Board(car, 'door_fl_in', c * [-1, 1, 1] + [.004, 0, .004], (1, 0, .3)); [b.btn('plastic', '#25272a', .016, .012, .003, (x, 0)) for x in (-.02, .0)]; B.dents, B.cups = saved
def tuck(P, d):
    """Pull points inwards until they lie at least d below the skin."""
    P = A(P, float).copy(); s = P.shape; P = P.reshape(-1, 3)
    for _ in range(6): g = A([(B.F(P + e) - B.F(P - e)) / 8e-4 for e in np.eye(3) * 4e-4]).T; L = np.maximum(np.linalg.norm(g, axis=1), 1e-6); P -= g / L[:, None] * np.maximum(B.F(P) / L + d, 0)[:, None]
    return P.reshape(s)
def boot(car):
    p = 'tailgate_in'; f = offset(B.surf, B.nrm, .046); g = inset(G['gate'], .026, B.surf).difference(G['gate_glass'].buffer(-.024)); g = largest(g); s = mesh_region(f, B.nrm, g, tol=.003, ang=8, edge=.002, maxlen=.2, nmax=260, cand=.02); car.add(p, 'plastic', '#b3b1aa', s.P, -s.N, s.T[:, ::-1]); ribbon(car, p, JAMB, G['gate'], [(.0035, .011), (.012, .030), (.028, .0465)], inner=True); P, N, T = flange(s, 0, -.036); car.add(p, 'plastic', '#918f89', P, N, T); ribbon(car, p, '#191a1b', G['gate_glass'], [(.006, .008), (.010, .046)], slot='rubber') if False else None
    b = Board(car, p, S1(B.rear, 0, .80) + [0, .050, 0], (0, 1, 0)); b.frame('plastic', '#8c8a84', rrect(.24, .06, .02, 3), rrect(.21, .04, .014, 3), .006); b.face('plastic', '#4a4946', rrect(.212, .042, .014, 3), .001); b.box('steel', '#8d9092', .05, .03, .006, .004, (0, -.045)); [Board(car, p, S1(B.rear, x, .95) + [0, .049, 0], (0, 1, 0)).frame('plastic', '#9c9a94', rrect(.30, .14, .03, 3), rrect(.29, .13, .027, 3), .0015) for x in (-.30, .30)]
    # Shallow removable bin in the remaining space behind the upright back.
    q = 'cargo_box'
    c = A(car.parts[q]['pivot'])
    def ring(w,l,z):
        return np.c_[rrect(w,l,.018,3), np.full(16,z)] + c
    car.solid(q, 'clear', '#e6ecec', loft([ring(.48,.174,0), ring(.51,.204,.20),
        ring(.50,.194,.20), ring(.47,.164,.006)]))
    for i,col in enumerate(('#32466b','#8c2f35','#d8d3c6')):
        car.solid(q, 'fabric', col, rbox((.42,.15,.06), .018, c+[0,0,.036+i*.06]))

def engine(car):
    """What shows when the hood is up: dark bay, engine cover, battery, caps."""
    g = 'body'; car.solid(g, 'under', '#1d1d1e', facing(grid(np.stack([np.c_[[-.495, -.495, .495, .495], [y] * 4, [.80, .55, .55, .80]] for y in (1.97, 1.16)], 1)), [0, 0, 1]), 40); [car.solid(g, 'under', '#1d1d1e', facing(grid(A([[(s * x, y, .803) for x in (.495, .74)] for y in (1.94, 1.16)])), [0, 0, 1])) for s in (1, -1)]; car.solid(g, 'under', '#161617', facing(grid(A([[(x, 1.972, z) for z in (.55, .90)] for x in (-.60, .60)])), [0, -1, 0])); car.solid(g, 'under', '#1a1a1b', facing(grid(np.stack([np.c_[np.linspace(-.72, .72, 5), np.full(5, 1.165), np.full(5, z)] for z in (.55, 1.05)], 1)), [0, 1, 0])); car.solid(g, 'plastic', '#17181a', rbox((1.05, .10, .05), .01, (0, 2.03, .865), n=1))
    for s in (1, -1): y = np.linspace(1.94, 1.16, 5); top = B.top(np.c_[np.full(5, .70), y])[:, 2] - .03; car.solid(g, 'paint', JAMB, facing(grid(np.stack([np.c_[np.full(5, s * .725), y, np.full(5, .80)], np.c_[np.full(5, s * .70), y, top]], 1)), [-s, 0, 0]))
    car.solid(g, 'under', '#1a1a1b', both(facing(grid(tuck(A([[(x, y, z) for y, z in ((1.94, .80), (1.94, .865), (2.02, .875))] for x in np.linspace(-.72, .72, 7)]), .055)), [0, -1, .4]))); car.solid(g, 'plastic', '#2a2c2f', rbox((.58, .42, .16), .03, (.04, 1.58, .82), n=2, bottom=False), 45); b = Board(car, g, (.04, 1.58, .901), (0, 0, 1), (0, -1, 0)); b.text('satin', '#b9bcbe', 'V6', .06, (0, .03), .001, slant=.2); [b.box('plastic', '#3a3d41', .42, .012, .008, .003, (0, -.06 - .03 * k)) for k in range(4)]; car.solid(g, 'plastic', '#121314', rbox((.19, .24, .19), .01, (-.50, 1.66, .80), n=1)); [car.solid(g, 'plastic', c, tube([(-.50 + x, 1.60, .895), (-.50 + x, 1.60, .915)], .012, 6)) for x, c in ((-.05, '#b3201c'), (.05, '#222'))] if False else [car.solid(g, 'plastic', c, tube([(-.50 + x, 1.60, .895), (-.50 + x, 1.60, .915)], .012, 6)) for x, c in ((-.05, '#b3201c'), (.05, '#222222'))]
    car.solid(g, 'plastic', '#1b1c1e', rbox((.22, .30, .16), .02, (.50, 1.52, .82), n=1)); car.solid(g, 'clear', '#d9dccf', rbox((.12, .16, .14), .02, (.54, 1.86, .80), n=1)); car.solid(g, 'plastic', '#c9a21d', tube([(.30, 1.80, .86), (.30, 1.80, .905)], .022, 8)); car.solid(g, 'rubber', '#111112', tube([(.38, 1.52, .84), (.30, 1.60, .88), (.24, 1.66, .84)], .035, 8), 60)
def ends(car):
    """Side trim between the ends of the dashboard and the pillars."""
    y, z = np.meshgrid([.80, .86, .93, 1.0], [.93, 1.0, 1.07, 1.13], indexing='ij'); q = np.c_[y.ravel(), z.ravel()]; P = tuck(B.side(q), .034).reshape(4, 4, 3)
    for s in (1, -1): car.solid(IN, 'plastic', '#a7a49c', facing(grid(P * [s, 1, 1]), [-s, 0, 0]), 60)
def struts(car):
    """Gas struts of the tailgate: tube turns on the body, rod slides out of it."""
    bm, gm = A([.638, -2.015, 1.115]), A([.604, -1.995, 1.475]); pv = A(car.parts['tailgate']['pivot']); M = rot((1, 0, 0), car.parts['tailgate']['openAngle']); go = pv + M @ (gm - pv); a, b = gm - bm, go - bm
    ang = math.degrees(math.atan2(b[2], b[1]) - math.atan2(a[2], a[1])); L0, L1 = np.linalg.norm(a), np.linalg.norm(b); d = unit(a)
    for n, s in (('strut_r', 1), ('strut_l', -1)):
        m = A([s, 1, 1.]); car.parts[n].update(openAngle=ang, opensWith='tailgate'); car.parts[n + '_rod'].update(slide=[float(round(q, 4)) for q in d * m], travel=float(round(L1 - L0, 4)), opensWith='tailgate'); car.solid(n, 'plastic', '#18191a', tube([bm * m, (bm + d * (L0 * .72)) * m], .0095, 10), 60); car.solid(n + '_rod', 'steel', '#c3c6c8', tube([(bm + d * L0 * .10) * m, gm * m], .0042, 7), 60)
    return ang, L0, L1
def inside(car):
    if O.Q: return simple(car)
    for f in (dash, stack, cluster, steering, console, seats, lining, floor, beside, doorcards, boot, engine, struts, ends): f(car)
def simple(car):
    """Middle level: what shows dimly through the windows."""
    p = IN; xs = np.linspace(-.74, .74, 7); car.solid(p, 'soft', TOP, facing(grid(np.stack([np.c_[xs, Y0(xs) - .06, np.full(7, 1.10)], np.c_[xs, EE(xs), TT(xs)], np.c_[xs, EE(xs), TT(xs) - .03]], 1)), [0, -.3, 1])); car.solid(p, 'satin', SILVER, facing(grid(np.stack([np.c_[xs, EE(xs), TT(xs) - .03], np.c_[xs, EE(xs) - .02, np.full(7, .88)], np.c_[xs, EE(xs) + .1, np.full(7, .68)]], 1)), [0, -1, 0])); car.solid('steering', 'leather', '#232425', move(tube([(.1875 * math.cos(t), .1875 * math.sin(t), 0) for t in np.arange(13) * math.pi / 6], .014, 4), SW, Board(car, 'steering', SW, SA).M), 80)
    # Protect closed silhouettes and restraint necks from middle-level collapse.
    start = len(car.ch)
    def block(size, at, M=None, slot='leather'):
        w,l,h = size
        rect = A([[-w,-l],[w,-l],[w,l],[-w,l]])/2
        mesh = loft([np.c_[rect, np.full(4,z)] for z in (-h/2,h/2)])
        car.solid(p, slot, HIDE if slot=='leather' else CARPET, move(mesh,at,M))
    for x,w,y,z,lean,h,depth,heads in (
            (-.372,.50,-.215,.615,20,.48,.44,(-.372,)),
            (.372,.50,-.215,.615,20,.48,.44,(.372,)),
            (0,1.28,-1.145,.665,23,.46,.44,(-.43,0,.43)),
            (0,1.,-1.855,.69,15,.43,.40,(-.25,.25))):
        M = rot((1,0,0), lean)
        d = M[:,2]
        block((w,.105,h), A([x,y,z])+d*h/2,M)
        block((w,depth,.125), (x,y+depth/2,z-.025))
        block((w-.06,depth-.06,.21), (x,y+depth/2,z-.18), slot='plastic')
        for q in heads:
            top = A([q,y,z])+d*h
            if y > -.5:
                block((.09,.04,.16), top+[0,.013,.062],slot='plastic')
                block((.284,.132,.205), (q,-.358,1.259),rot((1,0,0),9))
                continue
            block((.09,.04,.08), top+d*.02,M,'plastic')
            block((.24 if q else .19,.095,.15 if q else .11), top+d*(.09 if q else .055),M)
    car.freeze(start)
    s = mesh_region(offset(TS, B.nrm, .014), B.nrm, box(-.60, -1.97, .60, .33).difference(Polygon(rrect(.84, .5, .05, 1) + [0, -.075])), tol=.01, ang=25, edge=.01, nmax=40, cand=.1); car.add(p, 'frame', LINE, s.P, -s.N, s.T[:, ::-1]); car.solid(p, 'fabric', CARPET, facing(grid(A([[(x, y, z) for y, z in ((.9, .42), (-.7, .42), (-1.2, .50), (-1.83, .50), (-1.89, .705), (-2.25, .705))] for x in (-.78, .78)])), [0, 0, 1]))
    g = largest(G['frame'].difference(box(-9, 0, 99, .62))); s = mesh_region(offset(B.surf, B.nrm, .012), B.nrm, g, tol=.02, ang=40, edge=.012, maxlen=.8, nmax=70, squash=.5, cand=.08); car.add(p, 'frame', '#b0ada5', s.P, -s.N, s.T[:, ::-1], None, p)
    for k in 'fr': s = sheet(G['skin_' + k], offset(B.surf, B.nrm, .010), B.nrm, tol=.03, ang=50, edge=.02, nmax=20, cand=.15); [car.add(f'door_{k}{e}_in', 'frame', '#9a9890', s.P * [m, 1, 1], -s.N * [m, 1, 1], s.T[:, ::-m]) for e, m in (('r', 1), ('l', -1))]
    s = sheet(G['gate'].difference(G['gate_glass']), offset(B.surf, B.nrm, .010), B.nrm, tol=.02, ang=50, edge=.012, nmax=30, cand=.15); car.add('tailgate_in', 'frame', '#9a9890', s.P, -s.N, s.T[:, ::-1])
