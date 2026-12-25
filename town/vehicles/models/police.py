"""Police car: the sedan in dark blue with white doors, light bar, push bar, spotlight and a cage behind the front seats. The livery is invented; only the town's name is real."""
from _car import *
import sedan
NAME = 'police'; COLORS = [('dark blue, white doors', '#1b2a44', '#e2e3df'), ('white, blue doors', '#e2e3df', '#1f3a66'), ('black, white doors, older', '#1c1d20', '#d3d2ca')]
CLAIM = dict(like='a mid-size police sedan', length=(4.80, 5.10), width=(2.00, 2.16), height=(1.50, 1.62), wheelbase=(2.70, 2.95), source='usual police sedans: 4.8 to 5.1 m long, 1.83 to 1.93 m wide without mirrors, 1.45 m high plus 0.1 m of light bar')
def spec():
    C = sedan.spec(); C.update(door_skin=('carpaint', 'trim'), console=(-.36, .62, .27, .44), inside=('#26282a', '#33363a', '#3c4045', '#c4c2ba'), prepare=prepare, k1=3.4, step=(.235, .14), cabstep=(.27, .20), lock=38); return C
def prepare(S, C): sedan.prepare(S, C); g = C['front_end']['grilles']; g[0][1].update(kind='mesh', n=2, nx=9, t=.008, slot='plastic', color='#2a2c2e', frame=('plastic', '#26282a'))
def extra(K, lod):
    sedan.extra(K, lod); S = K.S; b = K.m('body', lod); ua = S.ua; lightbar(K, lod, -.36)
    band(K, lod, S.wrap(ua(1.98), ua(-2.05), .505, .545), 'lamp' if 0 else 'paint', '#c9a23a')
    if lod == 2: b.box(-.34, .34, 2.34, 2.42, .30, .72, 'metal', '#1b1c1e', 'db'); return
    # push bar
    n = (9, 4)[lod]; bar = ('metal', '#1b1c1e')
    for sx in (1, -1): pipe(b, curve([v(sx * .30, 2.24, .30), v(sx * .30, 2.40, .30), v(sx * .30, 2.42, .52), v(sx * .28, 2.40, .74)], 3) if lod == 0 else [v(sx * .30, 2.38, .28), v(sx * .28, 2.40, .74)], .026, n, *bar)
    for z in (.36, .56, .73): rod(b, v(-.30, 2.415, z), v(.30, 2.415, z), .022, n, *bar)
    if lod: return
    words(K, 'POLICE', .33, .735, .15, 'accent', 'door_f', 'carpaint'); words(K, 'TOWN OF AMHERST', .28, .625, .052, 'accent', 'door_f', 'carpaint'); words(K, 'EMERGENCY 911', -.74, .665, .052, 'accent', 'door_r', 'carpaint'); words(K, '27', -1.78, .80, .12, 'trim', 'body', 'carpaint')
    p, n_ = S.body.P(S.L, .885)[0], S.body.N(S.L, .885)[0]; label(K.m('trunk', 0), 'POLICE', p + n_ * .006, X, np.cross(n_, X), .085, 'trim', 'carpaint', gap=0); p = S.deck.P(-.0, -2.12)[0]
    # spotlight at the left pillar, aerials
    q = S.cab.P(*S.ab(.60, 1.03)[0])[0] * [-1, 1, 1] + v(-.055, .06, .02); turned(b, q, [(-.06, .02), (-.045, .058), (.0, .066), (.012, .064), (.014, .058)], 18, 'chrome', '#8d9194', axis=Y, inside=(-.02, 0)); turned(b, q, [(.012, .058), (.02, .03), (.022, 0)], 18, 'lamp', LAMP['white'], axis=Y, inside=(-.05, 0)); rod(b, q - Y * .05, q + v(.075, -.10, .0), .009, 7, 'metal', '#5c6064'); K.lamps.append(dict(kind='spot', point=[round(float(c), 3) for c in q + Y * .02], dir=[0, 1, 0], part='body'))
    for x, y in ((.30, -2.05), (-.22, -2.05)): r = S.deck.P(x, y)[0]; rod(K.m('trunk', 0), r, r + v(0, -.06, .52), .003, 4, 'metal', BLACK); turned(K.m('trunk', 0), r, [(0, .018), (.02, .012), (.03, .004)], 10, 'plastic', BLACK, axis=Z, inside=(0, 0))
    # cage, computer, radio
    fr = ('metal', '#26282a'); y = -.47
    for x in (-.62, 0, .62): rod(b, v(x, y, .62), v(x * .88, y - .03, 1.27), .011, 6, *fr)
    for z, w in ((.86, .63), (1.27, .55)): rod(b, v(-w, y, z), v(w, y, z), .011, 6, *fr)
    face(b, [v(-.62, y, .30), v(.62, y, .30), v(.62, y, .86), v(-.62, y, .86)], -Y, 'plastic', '#1b1c1e'); face(b, [v(-.62, y + .004, .30), v(.62, y + .004, .30), v(.62, y + .004, .86), v(-.62, y + .004, .86)], Y, 'plastic', '#1b1c1e'); g = Mesh('t'); b.box(-.60, .60, y - .002, y + .002, .87, 1.26, 'glass', GLASS, 'lrud')
    rod(b, v(.06, .30, .44), v(.06, .34, .66), .016, 8, *fr); o = v(.07, .35, .70); f = unit(v(-.35, -1, .25)); r = unit(np.cross(Z, f)) ; u = np.cross(f, r); Q = lambda a, c, e: o + r * a + u * c + f * e; loft(b, [[Q(a, c, e) for a, c in ((-.13, -.02), (.13, -.02), (.13, .17), (-.13, .17))] for e in (-.02, 0)], 'plastic', '#17181a', smooth=False); face(b, [Q(a, c, .001) for a, c in ((-.12, -.008), (.12, -.008), (.12, .158), (-.12, .158))], f, 'lamp', '#2a5570'); k = o - u * .02; loft(b, [[k + r * a + v(0, d, e) for a, e in ((-.13, 0), (.13, 0), (.13, .018), (-.13, .018))] for d in (-.15, .0)], 'plastic', '#17181a', smooth=False)
    for i in range(3): b.box(-.085, .085, .415, .43, .46 + i * .042, .495 + i * .042, 'plastic', '#101113'); b.box(-.05, -.0, .413, .415, .47 + i * .042, .485 + i * .042, 'lamp', ['#c8402a', '#3a7a4a', '#c98a2a'][i])
def vehicle():
    V = assemble(NAME, __doc__.strip(), spec(), steel, '#3a3d40', .222, extra, cap='#a9adaf', deep=.03); return V
