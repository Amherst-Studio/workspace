"""Taxi: the sedan in yellow with a checker band, a lit sign on the roof and a meter. The company is invented."""
from _car import *
import sedan
NAME = 'taxi'; COLORS = [('yellow', '#d9a21b', '#1b1c1e'), ('white and green', '#dcdcd5', '#2f6b48'), ('yellow, tired', '#c0963a', '#2b2b2b')]
CLAIM = dict(like='a mid-size sedan used as a taxi', length=(4.70, 4.95), width=(2.00, 2.16), height=(1.52, 1.66), wheelbase=(2.70, 2.85), source='usual mid-size sedans: 4.8 to 4.9 m long, 1.83 to 1.86 m wide without mirrors, 1.45 m high plus the roof sign')
def spec(): C = sedan.spec(); C.update(inside=('#2c2d2f', '#4b4d50', '#2f3133', '#c9c5ba'), handlec='#1b1c1e', k1=3.8, cabstep=(.22, .17), step=(.2, .12)); return C
def extra(K, lod):
    sedan.extra(K, lod); S = K.S; b = K.m('body', lod); ua = S.ua; y = -.34; zr = float(S.roof.P(0, y)[0, 2])
    if lod == 2: b.box(-.21, .21, y - .06, y + .06, zr, zr + .15, 'lamp', LAMP['roof'], 'd'); band(K, 2, S.wrap(ua(1.0), ua(-1.0), .66, .73), 'carpaint', 'trim'); return
    # checkers: two rows of squares; one plain band further away
    if lod: band(K, 1, S.wrap(ua(.95), ua(-.95), .66, .73), 'carpaint', 'trim')
    else:
        s = .05; C = unary_union([S.wrap(ua(1.75 - i * s), ua(1.75 - i * s - s), .645 + s * (i % 2), .645 + s * (i % 2) + s) .buffer(1e-4) for i in range(70)]); band(K, 0, C.intersection(S.wrap(ua(.97), ua(-1.75), .6, .8)), 'carpaint', 'trim')
        words(K, 'VALLEY TAXI', .28, .535, .085, 'trim', 'door_f', 'carpaint'); words(K, '14', -1.92, .80, .10, 'trim', 'body', 'carpaint'); words(K, 'CAMPUS  TOWN  AIRPORT', -.72, .545, .05, 'trim', 'door_r', 'carpaint')
        for sx in (1, -1): b.box(*sorted((sx * .17, sx * .20)), y - .04, y + .04, zr - .02, zr + .02, 'plastic', '#17181a', 'du')
        rbox(b, -.045, .045, .568, .60, .945, 1.0, .008, 'plastic', '#17181a', along='x'); face(b, [v(a, .567, z) for a, z in ((-.035, .958), (.035, .958), (.035, .985), (-.035, .985))], -Y, 'lamp', '#c8402a'); label(b, '3.50', v(0, .566, .971), X, Z, .02, '#ffd9b0', 'lamp', gap=0) if 1 else None
    loft(b, [[v(x * f, y + d, z) for x, d in ((-.23, -.055), (.23, -.055), (.23, .055), (-.23, .055))] for z, f in ((zr + .018, 1.), (zr + .10, .97), (zr + .145, .86))], 'lamp', LAMP['roof'], smooth=False)
    if lod == 0: [label(b, 'TAXI', v(0, y + s * .057, zr + .062), X * -s, Z, .075, '#1b1c1e', 'paint', gap=.002) for s in (1, -1)]; K.lamps.append(dict(kind='roof', point=[0, y, round(zr + .09, 3)], dir=[0, 1, 0], part='body'))
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), steel, '#8d9194', .222, extra, cap='#b9bdbf', deep=.03)
