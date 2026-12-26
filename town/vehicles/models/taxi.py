"""Taxi: a full-size sedan in yellow with a checker band, a lit sign on the roof and a meter. The company is invented."""
from _car import *
import _fullsize as F
NAME = 'taxi'; COLORS = [('yellow', '#d9a21b', '#1b1c1e'), ('white and green', '#dcdcd5', '#2f6b48'), ('yellow, tired', '#c0963a', '#2b2b2b')]
CLAIM = dict(like='a full-size American sedan used as a taxi', length=(5.375, 5.395), width=(2.14, 2.20), height=(1.60, 1.65), wheelbase=(2.90, 2.92), source=F.SIZES + '; a roof sign added')
def spec(): C = F.spec(); C.update(inside=('#2c2d2f', '#4b4d50', '#2f3133', '#c9c5ba'), handle=('chrome', '#b9bdc0'), k1=3.8, step=(.20, .105), cabstep=(.27, .17)); return C
def extra(K, lod):
    F.extra(K, lod); F.hubcaps(K, lod, .125, '#c3c7ca'); S = K.S; b = K.m('body', lod); ua = S.ua; y = -.34; zr = float(S.roof.P(0, y)[0, 2])
    if lod == 2: b.box(-.21, .21, y - .06, y + .06, zr, zr + .15, 'lamp', LAMP['roof'], 'd'); band(K, 2, S.wrap(ua(1.0), ua(-1.1), .69, .78), 'carpaint', 'trim'); return
    # checkers: two rows of squares; one plain band further away
    if lod: band(K, 1, S.wrap(ua(.95), ua(-1.0), .69, .78), 'carpaint', 'trim')
    else:
        s = .05; C = unary_union([S.wrap(ua(1.90 - i * s), ua(1.90 - i * s - s), .690 + s * (i % 2), .690 + s * (i % 2) + s).buffer(1e-4) for i in range(78)]); band(K, 0, C.intersection(S.wrap(ua(.98), ua(-1.95), .6, .85)), 'carpaint', 'trim')
        words(K, 'VALLEY TAXI', .33, .578, .085, 'trim', 'door_f', 'carpaint'); words(K, '14', -2.12, .76, .11, 'trim', 'body', 'carpaint'); words(K, 'TOWN  AIRPORT', -.66, .595, .05, 'trim', 'door_r', 'carpaint')
        for sx in (1, -1): b.box(*sorted((sx * .17, sx * .20)), y - .04, y + .04, zr - .02, zr + .02, 'plastic', '#17181a', 'du')
        rbox(b, -.045, .045, .590, .622, .962, 1.017, .008, 'plastic', '#17181a', along='x'); face(b, [v(a, .589, z) for a, z in ((-.035, .975), (.035, .975), (.035, 1.002), (-.035, 1.002))], -Y, 'lamp', '#c8402a'); label(b, '3.50', v(0, .588, .988), X, Z, .02, '#ffd9b0', 'lamp', gap=0)
    loft(b, [[v(x * f, y + d, z) for x, d in ((-.23, -.055), (.23, -.055), (.23, .055), (-.23, .055))] for z, f in ((zr + .018, 1.), (zr + .10, .97), (zr + .145, .86))], 'lamp', LAMP['roof'], smooth=False)
    if lod == 0: [label(b, 'TAXI', v(0, y + s * .057, zr + .062), X * -s, Z, .075, '#1b1c1e', 'paint', gap=.002) for s in (1, -1)]; K.lamps.append(dict(kind='roof', point=[0, y, round(zr + .09, 3)], dir=[0, 1, 0], part='body'))
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), steel, '#8d9194', .2245, extra, cap='#b9bdbf', deep=.03)
