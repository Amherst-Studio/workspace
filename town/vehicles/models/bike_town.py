"""Town bicycle: step-through frame, mudguards, rack, basket, chain guard, stand. For errands, campus and the racks."""
from _bike import *
NAME = 'bike_town'; COLORS = [('sage', '#6f8a76', '#d8d2c0'), ('cream', '#d9d0b4', '#7a4a30'), ('dark blue', '#26405c', '#26405c'), ('rust red', '#8c3a2c', '#8c3a2c'), ('black, old', '#26282a', '#26282a')]
CLAIM = dict(like='a city bicycle with 28 inch wheels', length=(1.75, 1.90), wheelbase=(1.05, 1.15), width=(.55, .68), source='ISO 4210 city bicycles; 700C x 40 tyre')
B = dict(wb=1.105, r=.348, tyre=.042, rim=.016, rimc=ALU, spokes=36, head=69.5, seat=69, stay=.455, drop=.058, rake=.062, fork=.385, headtube=.15, st=.46, sit=.70, ss=.4, tt=.3, tube=.0165, step=True, stack=.06, stem=.03, rise=.075, stemc=ALU, barc=ALU, gripc='#6b4630', saddle=(.265, .21), saddlec='#5a3b28',
         bar=[(0, 0, 0), (.07, .03, .02), (.17, .035, .045), (.255, -.06, .05), (.29, -.19, .04)], far=(0, 2, 4), grip=[(.268, -.085, .049), (.29, -.19, .04)], hand=v(.281, -.135, .046), arm=.170, ring=.082, cog=.036, crank_at=8, ringc=ALU, pose='upright', lean=32, pedal=.042,
         parts=[('stand', (-.075, -.37, .295), (1, 0, 0), dict(kind='turn', lim=[0, 78]))])
def extra(V, l, B):
    P = V.P; b, s = V.m('body', l), V.m('steer', l); R, F = P['R'], P['F']; r = B['r'] + .02; c = 'trim'
    V.parts.setdefault('stand', {}); guard(b, R, r, .029, 4, 196, l, c); guard(s, F, r, .029, 62, 200, l, c)
    # rack
    z = R[2] + r + .035; k = (7, 4, 3)[l]
    for x in ((.06, -.06) if l < 2 else ()): rod(b, (x, R[1] + .2, z), (x, R[1] - .19, z), .0055, k, 'metal', DARK, l == 0); rod(b, (x, R[1] - .06, z), R + v(x * 1.05, -.012, .02), .005, k, 'metal', DARK, False)
    if l == 0:
        for i in range(5): y = R[1] + .19 - i * .093; rod(b, (-.06, y, z), (.06, y, z), .0045, 6, 'metal', DARK, False)
        for x in (.06, -.06): rod(b, (x, R[1] + .2, z), P['bb'] + unit(P['st'] - P['bb']) * .41 + v(x * .3, 0, 0), .0045, 6, 'metal', DARK, False)
        rbox(b, -.045, .045, R[1] - .205, R[1] - .19, z - .025, z + .012, .008, 'lamp', LAMP['tail'], along='y')
        for q, w, m in ((R, (150, 100), b), (F, (170,), s)):
            for a in w:
                a = math.radians(a); e = q + r * v(0, -math.cos(a) * 1, math.sin(a))
                for x in (1, -1): rod(m, q + v(x * .06, 0, .01), q + v(x * .03, (r - .004) * math.cos(a), (r - .004) * math.sin(a)), .0021, 4, 'metal', STEEL, False)
    # chain guard
    g0, g1 = P['bb'] + v(.058, 0, 0), R + v(.058, 0, 0)
    if l < 2:
        up = B['ring'] + .022; dn = B['ring'] * .2; L = [g0 + v(0, up * math.cos(a), up * math.sin(a)) for a in np.linspace(-.5, 1.5, (7, 3)[l])] + [g1 + v(0, .05, .055), g1 + v(0, -.02, .05), g1 + v(0, -.03, .02), g1 + v(0, .06, .012)] + [g0 + v(0, -.05, .015)]
        loft(b, [L, [p - v(.004, 0, 0) for p in L]], 'carpaint', c, smooth=False)
    # basket on the steering
    e = P['hi'] + P['hd'] * .03 + v(0, .2, .02); w0, w1, d0, d1, h = .12, .165, .085, .12, .2; Cn = lambda w, d, z: [e + v(a * w, b_ * d, z) for a, b_ in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; lo, hi = Cn(w0, d0, -.04), Cn(w1, d1, h - .04); wood = '#a5804f'
    if l == 0:
        for q, rr in ((lo, .004), (hi, .0075)): [rod(s, q[i], q[(i + 1) % 4], rr, 5, 'wood', wood, False) for i in range(4)]
        for a, b_, c_, d in zip(lo, lo[1:] + lo[:1], hi, hi[1:] + hi[:1]):
            for i in range(8): t = i / 7; rod(s, a + (b_ - a) * t, c_ + (d - c_) * t, .0024, 3, 'wood', wood, False)
            for t in (.18, .34, .5, .66, .82): u = [a + (c_ - a) * t, b_ + (d - b_) * t]; n = unit(np.cross(u[1] - u[0], Z)); q = v(0, 0, .009); two(s, [u[0] - q, u[1] - q, u[1] + q, u[0] + q], 'wood', '#94703f' if t in (.34, .66) else wood)
        for i in range(6): t = i / 5; y = -d0 + 2 * d0 * t; rod(s, e + v(-w0, y, -.04), e + v(w0, y, -.04), .003, 4, 'wood', wood, False)
    elif l == 2: s.box(e[0] - .15, e[0] + .15, e[1] - .1, e[1] + .1, e[2] - .04, e[2] + .16, 'wood', wood, 'd')
    else:
        for a, b_, c_, d in zip(lo, lo[1:] + lo[:1], hi, hi[1:] + hi[:1]): two(s, [a, b_, d, c_], 'wood', wood)
        two(s, lo, 'wood', wood)
    g = P['hi'] + P['hd'] * .02 + v(0, .06, -.075)
    if l < 2:
        rod(s, g, g + v(0, .05, -.004), .03, (16, 6)[l], 'metal', ALU, False, .034); disc(s, g + v(0, .047, -.004), .031, Y, (16, 6)[l], 'lamp', LAMP['head']); disc(s, g, .03, -Y, (16, 6)[l], 'metal', ALU); rod(s, P['hi'] + P['hd'] * .01, g + v(0, .01, 0), .006, 5, 'metal', DARK, False)
    if l == 0: q = P['hi'] + P['hd'] * B['stack'] + v(.09, .05, .12); turned(s, q, [(0, .026), (.012, .024), (.02, .014), (.023, 0)], 14, 'chrome', ALU, axis=Z, inside=(0, 0)); disc(s, q, .026, -Z, 14, 'metal', DARK); rod(s, q, q - v(0, 0, .016), .006, 6, 'metal', DARK)
    K = V.m('stand', l); a = v(-.03, -.37, .295); f = v(-.2, -.40, .009)
    if l < 2: pipe(K, [a, a + v(-.045, 0, -.01), f, f + v(-.02, .012, .001)], .0085, (8, 4)[l], 'metal', STEEL)
    if l == 0: rbox(b, -.045, .02, -.39, -.35, .285, .31, .006, 'metal', DARK, along='x')
def more(V, B):
    P = V.P; r = lambda p: [round(float(c), 3) for c in p]
    return dict(lamps=[dict(kind='head', point=r(P['hi'] + P['hd'] * .02 + v(0, .11, -.08)), dir=[0, 1, -.1], part='steer'), dict(kind='tail', point=[0, r(P['R'])[1] - .206, r(P['R'])[2] + .4], dir=[0, -1, 0], part='body')], plate=None, exhaust=None, cargo=[dict(name='basket', point=r(P['hi'] + P['hd'] * .03 + v(0, .2, 0)), size=[.26, .18, .2], part='steer'), dict(name='rack', point=r(P['R'] + v(0, 0, B['r'] + .06)), size=[.14, .38, .3], part='body')],
        collision=[dict(name='frame', lo=[-.10, -.92, .06], hi=[.10, .92, .74]), dict(name='bars', lo=[-.31, .10, .74], hi=[.31, .62, 1.14])], crumple=[])
def vehicle(): return make(NAME, __doc__.strip(), B, extra, more)
