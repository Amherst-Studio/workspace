"""Station wagon: long roof, five doors, roof rails, a dog or a kayak in the back. The professors' car."""
from _car import *
import sedan
NAME = 'wagon'; COLORS = [('dark green', '#25402f', '#25402f'), ('blue grey', '#5b6e7c', '#5b6e7c'), ('white', '#dcdcd6', '#dcdcd6'), ('maroon', '#5a1f26', '#5a1f26'), ('sand, old', '#a39474', '#a39474')]
CLAIM = dict(like='a mid-size station wagon', length=(4.70, 5.00), width=(2.00, 2.16), height=(1.45, 1.56), wheelbase=(2.70, 2.85), source='usual mid-size wagons: 4.7 to 4.85 m long, 1.76 to 1.85 m wide without mirrors, 1.47 to 1.53 m high with rails, 2.65 to 2.8 m wheelbase')
CARD = ('#6a6256', '#3f4144', '#8a8272')
def spec():
    C = sedan.spec(); C.update(prepare=prepare, bumper=.58, inside=('#4a443a', '#4b4842', '#8a8272', '#cfc9ba'), step=(.225, .135), cabstep=(.27, .20), k1=3.4, console=(-.32, .62, .27, .50),
        rear=[(.15, .12), (.28, .05), (.40, .01), (.5, 0), (.56, .004), (.60, .03), (.80, .040), (.96, .055)], top=[(2.4, .70), (2.1, .755), (1.6, .84), (1.0, .905), (.6, .925), (-.5, .945), (-1.3, .955), (-2.55, .965)], crown=[(-2.5, .006), (.6, .01), (.9, .05), (1.8, .055), (2.35, .03)],
        belt=[(0, 1.02, .93), (.42, .97, .925), (.68, .82, .92), (.775, .55, .93), (.80, -.2, .935), (.80, -1.3, .955), (.765, -2.10, .96), (.48, -2.27, .965), (0, -2.31, .965)], roof=[(0, .28, 1.385), (.34, .25, 1.382), (.52, .17, 1.378), (.575, .02, 1.392), (.605, -.35, 1.405), (.605, -1.25, 1.40), (.575, -1.78, 1.385), (.36, -1.88, 1.375), (0, -1.91, 1.375)], H=.445, roofcrown=.045, back=dict(w=.60, b0=.035, top=.07),
        doors=[(('f', .80, -.28, .30, [(.60, .965), (.02, 1.325), (-.235, 1.335), (-.235, .965)], 'front', CARD), {}), (('r', -.28, -1.17, .30, [(-.325, .965), (-.325, 1.337), (-1.04, 1.332), (-1.06, .985)], 'front', CARD), {})],
        parts=dict(hood=((0, 1.05, .93), (1, 0, 0), dict(lim=[0, 58])), hatch=((0, -1.88, 1.40), (-1, 0, 0), dict(lim=[0, 82]))))
    return C
def prepare(S, C):
    sedan.prepare(S, C); q = lambda *p, r=.014: poly(*p, r=r, k=3); L = S.L; C['sideglass'] = [S.side_poly([(-1.215, .99), (-1.195, 1.325), (-1.66, 1.312), (-1.93, .995)], .03)]
    t = q((L - .90, .66), (L - .93, .915), (L - .74, .92), (L - .70, .66)); part = lambda z0, z1: t.intersection(box(-9, z0, 99, z1)).buffer(-.008)
    C['front_end']['grilles'][0][1].update(kind='bars', nx=20, slot='chrome', color='#a4a8aa', t=.009)
    C['rear_end'] = dict(bumper=.575, part='hatch', cabpart='hatch', lamps=[(t, 'tail', dict(parts=[(part(.835, 9), 'brake', .018), (part(.76, .828), 'turn', .02), (part(0, .752), 'reverse', .02)], depth=.045))], lid=lambda S: S.wrap(L - .685, L + .685, .59), deck=lambda S: box(-.70, -9, .70, -2.10), hatch=lambda S: shapely.box(S.cu[-1] - .665, -.05, S.cu[-1] + .665, S.H - .025))
def extra(K, lod):
    K.mirror(lod, .60, .945); b = K.m('body', lod); S = K.S; h = K.m('hatch', lod)
    for sx in (1, -1):
        ys = [.0, -.12, -.5, -1.0, -1.5, -1.66]; P = [v(sx * (abs(float(S.cab.P(*S.ab(y, 1.38)[0])[0, 0])) - .03), y, float(S.roof.P(.53, y)[0, 2])) for y in ys]; lift = [.0, .045, .05, .05, .045, .0]
        if lod < 2: pipe(b, curve([p + Z * l for p, l in zip(P, lift)], 3) if lod == 0 else [p + Z * l for p, l in zip(P, lift)][::(1, 1)[lod]], .0125, (7, 4)[lod], 'metal', '#2b2d2f')
        if lod == 0: [rod(b, p - Z * .01, p + Z * .045, .013, 7, 'plastic', DARK) for p in P[1:5:3]]
    band(K, lod, S.wrap(S.ua(.98), S.ua(-.98), .50, .545), 'plastic', '#2b2d2f') if lod < 2 else None
    if lod == 2: return
    K.plate(h, S.body.P(S.L, .77)[0] + v(0, -.004, 0), (0, -1, .08), lod, '55H 10'); K.plate(b, S.body.P(0, .47)[0] + v(0, .012, 0), (0, 1, 0), lod, '55H 10')
    if lod == 0:
        rod(b, (.55, -2.30, .255), (.55, -2.425, .245), .028, 12, 'metal', '#5d4c40', False); disc(b, (.55, -2.42, .245), .026, (0, -1, 0), 12, 'plastic', '#0a0a0b')
        w, z, y0, y1 = .50, .50, -1.30, -2.30; cl = ('fabric', '#3a362f'); face(b, [v(-w - .2, y0, z), v(w + .2, y0, z), v(w + .2, y1, z), v(-w - .2, y1, z)], Z, *cl); face(b, [v(-.72, y0 + .04, .30), v(.72, y0 + .04, .30), v(.66, y0 - .06, .92), v(-.66, y0 - .06, .92)], -Y, *cl); face(b, [v(-w - .15, y1 + .02, z), v(w + .15, y1 + .02, z), v(w + .15, y1 + .02, .59), v(-w - .15, y1 + .02, .59)], Y, 'plastic', '#26282a')
        for sx in (1, -1): face(b, [v(sx * (w + .16), y0, z), v(sx * (w + .16), -2.24, z), v(sx * (w + .12), -2.20, .945), v(sx * (w + .16), y0, .945)], -X * sx, 'plastic', '#4b4842'); face(b, [v(sx * a, -2.235, c) for a, c in ((.52, .50), (.72, .50), (.70, .93), (.52, .93))], -Y, 'plastic', '#3a362f')
        p = S.cab.P(S.cu[-1], .06)[0]; q = S.cab.P(S.cu[-1] - .40, .10)[0]; rod(h, p + v(0, -.012, 0), q + v(0, -.012, 0), .005, 5, 'rubber', BLACK); label(h, 'WAGON', S.body.P(S.L - .50, .89)[0] - Y * .006, -X * -1 if 0 else X, Z, .001, '#b9bdbf') if 0 else None
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), seven, '#a7abae', .222, extra)
