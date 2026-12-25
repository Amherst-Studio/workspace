"""Ambulance: the high-roof van with a stretcher, a bench, cabinets and lights all round. Invented livery; only the town's name is real."""
from _car import *
import van
NAME = 'ambulance'; COLORS = [('white and orange', '#e6e6e1', '#c4501e'), ('white and red', '#e6e6e1', '#a3241f'), ('white and blue', '#e2e3df', '#274b84')]
CLAIM = dict(like='a type II van ambulance', length=(5.75, 6.10), width=(2.30, 2.55), height=(2.60, 2.90), wheelbase=(3.55, 3.80), source='usual high-roof van ambulances: 5.9 to 6.0 m long, 2.02 to 2.06 m wide without mirrors, 2.65 to 2.85 m high with lights, 3.66 to 3.75 m wheelbase')
def spec():
    C = van.spec(); C.update(bumper_skin=('carpaint', 'accent'), rbumper_skin=('plastic', '#2a2c2e'), sill_skin=('carpaint', 'accent'), lip=('carpaint', 'accent'), lipout=.004); d = C['doors'][1]; C['doors'][1] = (('s', .60, -.66, .43, [(.44, 1.62), (.44, 2.12), (-.50, 2.12), (-.50, 1.62)], 'front', van.CARD), d[1])
    C['seats'] = C['seats'] + [('medic', .60, -1.42, 1.02, .46, 'single', 6)]; C['door_of'] = C['door_of'] + [('medic', 'door_sr')]; C['posts'] = []; return C
def extra(K, lod):
    van.outside(K, lod); van.hold(K, lod, '#d9dbd8'); S = K.S; ua = S.ua; b = K.m('body', lod); L = S.L
    band(K, lod, S.wrap(ua(2.0), ua(-3.02), .86, 1.10), 'carpaint', 'trim'); lightbar(K, lod, .78, .70, kinds=('red', 'white', 'red', 'red', 'white', 'red'), d=.15, h=.12)
    zt = float(S.roof.P(0, -2.6)[0, 2]); lightbar(K, lod, -2.66, .66, kinds=('red', 'turn', 'red'), d=.07, h=.10)
    if lod == 2: return
    # lamps high on the sides
    for sx in (1, -1):
        for y in (-1.0, -2.45):
            p = S.cab.P(*S.ab(y, 2.28)[0])[0] * [sx, 1, 1]; b.box(*sorted((p[0] - sx * .01, p[0] + sx * .03)), y - .13, y + .13, 2.22, 2.34, 'lamp', LAMP['red'], 'l' if sx > 0 else 'r')
            if lod == 0: K.lamps.append(dict(kind='red', point=[round(float(p[0] + sx * .03), 3), y, 2.28], dir=[sx, 0, 0], part='body', flash=1))
    # inside: stretcher, bench, cabinets, rail with bags
    zf = K.C['floor'] + .03; bl, wh = '#2c4a66', '#dfe1de'
    rbox(b, -.34, .24, -2.85, -.95, zf + .42, zf + .52, .04, 'fabric', bl, along='y', k=2 if lod == 0 else 1); loft(b, [[v(x, y, z) for y, z in ((-.98, zf + .52), (-.42, zf + .86), (-.38, zf + .80), (-.95, zf + .44))] for x in (-.34, .24)], 'fabric', bl, smooth=False)
    b.box(-.88, -.50, -2.9, -.75, zf, zf + .95, 'plastic', wh, 'dl'); b.box(-.86, -.55, -2.9, -.75, 1.75, 2.25, 'plastic', wh, 'l')
    if lod: return
    for y in (-2.75, -1.05):
        for x in (-.30, .20): rod(b, v(x, y, zf + .42), v(x, y + (.3 if y < -2 else -.3), zf + .06), .014, 6, 'metal', ALU); turned(b, v(x, y + (.3 if y < -2 else -.3), zf + .05), [(-.012, .05), (.012, .05)], 12, 'rubber', BLACK, inside=(0, 0)); disc(b, v(x + .012, y + (.3 if y < -2 else -.3), zf + .05), .05, X, 12, 'plastic', DARK); disc(b, v(x - .012, y + (.3 if y < -2 else -.3), zf + .05), .05, -X, 12, 'plastic', DARK)
    for sx, x in ((1, .27), (-1, -.37)): pipe(b, [v(x, -2.2, zf + .50), v(x, -2.2, zf + .70), v(x, -1.3, zf + .70), v(x, -1.3, zf + .50)], .011, 6, 'metal', ALU)
    for y in (-2.0, -1.45): b.box(-.35, .25, y - .025, y + .025, zf + .521, zf + .527, 'fabric', '#c98a2a', 'd')
    rbox(b, -.20, .10, -.82, -.62, zf + .80, zf + .88, .03, 'fabric', '#e4e6e2', along='x')
    for i in range(4):
        y0 = -2.86 + i * .53; b.box(-.505, -.492, y0, y0 + .49, zf + .06, zf + .90, 'plastic', '#c9ccc8', 'l'); b.box(-.494, -.480, y0 + .20, y0 + .30, zf + .76, zf + .78, 'metal', '#8d9194'); b.box(-.555, -.545, y0, y0 + .49, 1.79, 2.21, 'glass', GLASS, 'l'); [b.box(-.80, -.58, y0 + .04 + j * .15, y0 + .15 + j * .15, 1.78, 1.92 + .05 * ((i + j) % 3), 'plastic', ['#c4501e', '#dfe1de', '#3f6f8f'][(i + j) % 3], 'dl') for j in range(3)]
    rod(b, v(.02, -2.8, 2.34), v(.02, -.5, 2.34), .012, 7, 'metal', ALU); [rbox(b, .0, .04, y - .05, y + .05, 2.08, 2.26, .02, 'glass', '#dfe8ea', along='z') for y in (-1.2, -1.7)]; [rod(b, v(.02, y, 2.26), v(.02, y, 2.34), .003, 4, 'metal', ALU) for y in (-1.2, -1.7)]
    for sx in (1, -1): face(b, [v(sx * a, y, 2.385) for a, y in ((.30, -2.8), (.42, -2.8), (.42, -.4), (.30, -.4))], -Z, 'lamp', '#eef0ea')
    b.box(.48, .88, -2.9, -1.85, zf, zf + .42, 'plastic', wh, 'dr'); rbox(b, .48, .88, -2.9, -1.85, zf + .42, zf + .50, .03, 'fabric', bl, along='y')
    # words
    words(K, 'AMBULANCE', -1.92, 1.93, .22, 'trim', cab=True, slot='carpaint'); words(K, 'AMHERST FIRE DEPARTMENT', -1.92, 1.55, .085, '#24345c', cab=True); words(K, 'A2', 2.0 - .85, 1.21, .11, '#24345c', 'door_f')
    p, n = S.deck.P(0, 2.40)[0], S.deck.N(0, 2.40)[0]; u = unit(np.cross(n, X)); u = u if u[2] > 0 else -u; o = p + n * .012 - u * .05
    import letters
    W, pos, _ = letters._layout('AMBULANCE', 'sans'); h = .125
    for ch, x in pos:
        for t in letters.glyph(ch, 'sans')[1]: face(K.m('hood', 0), [o + X * (W * h / 2 - 0 - (W * h - (x + px) * h)) + u * pz * h for px, pz in t] if 0 else [o + X * ((x + px) * h - W * h / 2) + u * pz * h for px, pz in t], n, 'carpaint', 'trim')
    for nme, sx in (('back_r', 1), ('back_l', -1)): q = S.body.P(L - sx * .45, .97)[0]; k = S.body.N(L - sx * .45, .97)[0]; r = unit(np.cross(Z, k)); label(K.m(nme, 0), 'AMHERST' if sx < 0 else 'FIRE', q + k * .006, r, np.cross(k, r), .10, 'trim', 'carpaint', gap=0)
def vehicle():
    V = assemble(NAME, __doc__.strip(), spec(), steel, '#a9adaf', .208, extra, cap='#54585a', deep=.02); return V
