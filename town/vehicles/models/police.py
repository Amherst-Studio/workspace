"""Police car: a full-size sedan in dark blue with white doors, light bar, push bar, spotlight and a cage behind the front seats. The livery is invented; only the town's name is real."""
from _car import *
import _fullsize as F
NAME = 'police'; COLORS = [('dark blue, white doors', '#1b2a44', '#e2e3df'), ('white, blue doors', '#e2e3df', '#1f3a66'), ('black, white doors, older', '#1c1d20', '#d3d2ca')]
CLAIM = dict(like='a full-size American police sedan of about 2008', length=(5.39, 5.50), width=(2.14, 2.20), height=(1.56, 1.61), wheelbase=(2.90, 2.92), source=F.SIZES + '; a push bar in front and a light bar on the roof added')
TRIM = ('plastic', '#17181a')
def spec():
    C = F.spec(); C.update(door_skin=('carpaint', 'trim'), console=(-.40, .62, .27, .44), inside=('#26282a', '#33363a', '#3c4045', '#c4c2ba'), prepare=prepare, k1=3.6, step=(.21, .11), cabstep=(.28, .18), handle=TRIM)
    C['dlo'] = dict(C['dlo'], trim=TRIM); return C
def prepare(S, C):
    F.prepare(S, C); g = C['front_end']['grilles']; g[0][1].update(kind='mesh', n=3, nx=11, t=.009, slot='plastic', color='#2a2c2e', frame=TRIM)
def extra(K, lod):
    F.extra(K, lod, chrome=False); F.hubcaps(K, lod, .082, '#a9adaf'); S = K.S; b = K.m('body', lod); ua = S.ua; lightbar(K, lod, -.36, w=.62)
    band(K, lod, S.wrap(ua(2.20), ua(-2.45), .585, .625), 'paint', '#c9a23a')
    if lod == 2: b.box(-.36, .36, 2.53, 2.60, .30, .76, 'metal', '#1b1c1e', 'db'); return
    # push bar
    n = (8, 4)[lod]; bar = ('metal', '#1b1c1e')
    for sx in (1, -1): pipe(b, curve([v(sx * .31, 2.42, .31), v(sx * .31, 2.57, .31), v(sx * .31, 2.595, .53), v(sx * .29, 2.57, .77)], 3) if lod == 0 else [v(sx * .31, 2.55, .29), v(sx * .29, 2.57, .77)], .028, n, *bar)
    for z in (.38, .59, .76): rod(b, v(-.31, 2.585, z), v(.31, 2.585, z), .023, n, *bar)
    if lod: return
    words(K, 'POLICE', .47, .735, .125, 'accent', 'door_f', 'carpaint'); words(K, 'TOWN OF AMHERST', .47, .655, .055, 'accent', 'door_f', 'carpaint'); words(K, 'EMERGENCY 911', -.70, .690, .055, 'accent', 'door_r', 'carpaint'); words(K, '27', -2.12, .76, .13, 'trim', 'body', 'carpaint')
    p, n_ = S.body.P(S.L - .37, .925)[0], S.body.N(S.L - .37, .925)[0]; label(K.m('trunk', 0), 'POLICE', p + n_ * .007 + v(0, -.002, 0), X, np.cross(n_, X), .06, 'trim', 'carpaint', gap=0)
    # spotlight at the left pillar, aerials
    q = S.cab.P(*S.ab(.66, 1.05)[0])[0] * [-1, 1, 1] + v(-.06, .07, .02); turned(b, q, [(-.06, .02), (-.045, .058), (.0, .066), (.012, .064), (.014, .058)], 16, 'chrome', '#8d9194', axis=Y, inside=(-.02, 0)); turned(b, q, [(.012, .058), (.02, .03), (.022, 0)], 16, 'lamp', LAMP['white'], axis=Y, inside=(-.05, 0)); rod(b, q - Y * .05, q + v(.085, -.11, -.01), .010, 7, 'metal', '#5c6064'); K.lamps.append(dict(kind='spot', point=[round(float(c), 3) for c in q + Y * .02], dir=[0, 1, 0], part='body'))
    for x, y in ((.38, -2.45), (-.34, -2.55)): r = S.deck.P(x, y)[0]; rod(K.m('trunk', 0), r, r + v(0, -.06, .46), .003, 4, 'metal', BLACK); turned(K.m('trunk', 0), r, [(0, .018), (.02, .012), (.03, .004)], 10, 'plastic', BLACK, axis=Z, inside=(0, 0))
    # cage, computer, radio
    fr = ('metal', '#26282a'); y = -.47
    for x in (-.70, 0, .70): rod(b, v(x, y, .62), v(x * .86, y - .03, 1.30), .011, 6, *fr)
    for z, w in ((.86, .71), (1.30, .60)): rod(b, v(-w, y, z), v(w, y, z), .011, 6, *fr)
    face(b, [v(-.70, y, .30), v(.70, y, .30), v(.70, y, .86), v(-.70, y, .86)], -Y, 'plastic', '#1b1c1e'); face(b, [v(-.70, y + .004, .30), v(.70, y + .004, .30), v(.70, y + .004, .86), v(-.70, y + .004, .86)], Y, 'plastic', '#1b1c1e'); b.box(-.68, .68, y - .002, y + .002, .87, 1.29, 'glass', GLASS, 'lrud')
    rod(b, v(.06, .30, .44), v(.06, .34, .66), .016, 8, *fr); o = v(.07, .35, .70); f = unit(v(-.35, -1, .25)); r = unit(np.cross(Z, f)); u = np.cross(f, r); Q = lambda a, c, e: o + r * a + u * c + f * e; loft(b, [[Q(a, c, e) for a, c in ((-.13, -.02), (.13, -.02), (.13, .17), (-.13, .17))] for e in (-.02, 0)], 'plastic', '#17181a', smooth=False); face(b, [Q(a, c, .001) for a, c in ((-.12, -.008), (.12, -.008), (.12, .158), (-.12, .158))], f, 'lamp', '#2a5570'); k = o - u * .02; loft(b, [[k + r * a + v(0, d, e) for a, e in ((-.13, 0), (.13, 0), (.13, .018), (-.13, .018))] for d in (-.15, .0)], 'plastic', '#17181a', smooth=False)
    for i in range(3): b.box(-.085, .085, .415, .43, .46 + i * .042, .495 + i * .042, 'plastic', '#101113'); b.box(-.05, -.0, .413, .415, .47 + i * .042, .485 + i * .042, 'lamp', ['#c8402a', '#3a7a4a', '#c98a2a'][i])
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), steel, '#2f3235', .2245, extra, cap='#a9adaf', deep=.03)
