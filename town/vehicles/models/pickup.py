"""Work pickup: two doors, a bench for three, a long bed with a tailgate. Plain, a little tired, everywhere in the valley."""
from _car import *
NAME = 'pickup'; COLORS = [('white', '#d9dad5', '#d9dad5'), ('red', '#8e2420', '#8e2420'), ('dark green', '#2b4236', '#2b4236'), ('two-tone blue', '#3a5876', '#3a5876'), ('black', '#1d1f21', '#1d1f21'), ('tan, old', '#94836a', '#94836a')]
CLAIM = dict(like='a full-size half-ton pickup, regular cab, long bed', length=(5.55, 5.95), width=(2.10, 2.50), height=(1.80, 1.98), wheelbase=(3.35, 3.65), source='usual full-size regular cab long bed trucks of the 1990s and 2000s: 5.6 to 5.9 m long, 2.0 m wide without mirrors, 1.85 to 1.92 m high, 3.4 to 3.6 m wheelbase')
CARD = ('#5b5a56', '#42423f', '#77746c'); RAIL = 1.245
def spec():
    return dict(half=.99, track=1.68, wheel=(.39, .255), axles=(1.76, -1.76), arch=.47, archup=.03, z0=.40, sill=.52, bumper=.80, drive='r', lock=36, tub=.52,
        plan=[(0, 2.68), (.50, 2.66), (.84, 2.58), (.95, 2.42), (.982, 2.05), (.99, 1.2), (.99, -2.2), (.985, -2.72), (.955, -2.86), (.86, -2.91), (.4, -2.92), (0, -2.92)],
        side=[(.38, .05), (.46, .025), (.56, .008), (.72, 0), (.90, .004), (.96, .014), (1.02, .012), (1.15, .02), (1.28, .035)], front=[(.38, .06), (.46, .015), (.56, 0), (.68, 0), (.715, .035), (.73, .06), (.95, .068), (1.06, .085), (1.14, .12)], rear=[(.38, .05), (.46, .01), (.58, 0), (.66, .0), (.70, .05), (.8, .055), (1.28, .065)],
        top=[(2.75, 1.03), (2.3, 1.085), (1.6, 1.14), (1.0, 1.19), (.6, RAIL), (0, RAIL), (-3, RAIL)], crown=[(-2.95, .004), (-.6, .006), (.9, .05), (1.8, .06), (2.7, .035)], roll=.045,
        belt=[(0, 1.12, 1.20), (.46, 1.07, 1.20), (.76, .93, 1.205), (.86, .70, 1.225), (.875, .3, 1.235), (.87, -.20, 1.235), (.83, -.36, 1.235), (.50, -.405, 1.235), (0, -.41, 1.235)], roof=[(0, .46, 1.80), (.40, .435, 1.80), (.62, .36, 1.795), (.705, .22, 1.80), (.735, .0, 1.805), (.73, -.16, 1.80), (.68, -.27, 1.795), (.42, -.30, 1.79), (0, -.305, 1.79)], H=.58, kA=2, roofcrown=.055, back=dict(w=.60, b0=.07, top=.10), pillar=.05,
        hood_w=[(.80, .5), (.80, 1.9), (.78, 2.4), (.74, 2.9)], prepare=prepare, cowl_w=.74, floor=.54, firewall=1.22, cabin_back=-.37, dash=(.82, 1.215), drive_x=-.40, wheel_at=(-.40, .60, 1.13), tilt=30, dash_deep=.28, wheel_r=.19, console=None, screen=False, inside=('#4a4742', '#4c4b47', '#716c62', '#bdb8aa'), posts=[],
        doors=[(('f', .98, -.17, .52, [(.72, 1.265), (.30, 1.715), (-.115, 1.72), (-.115, 1.265)], 'front', CARD), dict(zb=1.10))], bumper_skin=('chrome', '#b3b6b8'), rbumper_skin=('chrome', '#b3b6b8'), nose_split=.722, handlec='#1b1c1e', lip=('plastic', '#1b1c1e'), lipout=.012,
        seats=[('driver', -.42, .02, .83, .52, 'single', 14), ('middle', .06, .02, .83, .38, 'single', 14), ('front', .48, .02, .83, .44, 'single', 14)], seatback=.56, door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('middle', 'door_fr')], exhaust=[dict(point=[.62, -2.62, .42], dir=[.3, -1, -.2])], pose='truck', deckcut=lambda S: box(-.80, -2.845, .80, -.53), sidecut=lambda S: box(S.ua(-.468), 0, S.ua(-.480), 9), trim_from=-.2, boxes=BOXES,
        parts=dict(hood=((0, 1.13, 1.2), (1, 0, 0), dict(lim=[0, 55])), tailgate=((0, -2.86, .735), (1, 0, 0), dict(lim=[0, 90]))))
BOXES = [dict(name='front', lo=[-.97, 1.2, .40], hi=[.97, 2.69, 1.2]), dict(name='cab', lo=[-.99, -.47, .40], hi=[.99, 1.2, 1.25]), dict(name='roof', lo=[-.76, -.38, 1.25], hi=[.76, .75, 1.86]), dict(name='bed', lo=[-.99, -2.86, .40], hi=[.99, -.47, .80]), dict(name='bed left', lo=[-.99, -2.93, .8], hi=[-.79, -.47, 1.25]), dict(name='bed right', lo=[.79, -2.93, .8], hi=[.99, -.47, 1.25])]
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.014: poly(*p, r=r, k=3); L = S.L; a1 = float(ua(2.40)); lamp = q((.585, .80), (a1, .80), (a1, 1.0), (.585, 1.0)); amb = lamp.intersection(box(a1 - .17, 0, 9, 9)).buffer(-.012)
    C['front_end'] = dict(lamp_y=2.40, lamps=[(lamp, 'head', dict(parts=[(amb, 'turn', .03)], bulbs=[(.695, .90, .066, 'head')], depth=.075))], grilles=[(q((-.555, .80), (.555, .80), (.555, 1.0), (-.555, 1.0)), dict(kind='mesh', n=3, nx=11, t=.018, slot='plastic', color='#2a2c2e', frame=('chrome', '#b3b6b8'))), (q((-.36, .47), (.36, .47), (.36, .56), (-.36, .56)), dict(kind='open'))])
    t = q((L - .955, .80), (L - .955, 1.17), (L - .80, 1.17), (L - .80, .80)); part = lambda z0, z1: t.intersection(box(-9, z0, 99, z1)).buffer(-.01)
    C['rear_end'] = dict(bumper=.68, part='tailgate', thick=.055, inside='#c9c9c4', lamps=[(t, 'tail', dict(parts=[(part(1.04, 9), 'brake', .018), (part(.93, 1.035), 'turn', .02), (part(0, .925), 'reverse', .02)], depth=.045))], lid=lambda S: S.wrap(L - .775, L + .775, .735), deck=lambda S: box(-.775, -9, .775, -2.845))
def extra(K, lod):
    K.mirror(lod, .74, 1.235, size=(.085, .115), stalk=.10, color='#1b1c1e'); b = K.m('body', lod); S = K.S; P = ('carpaint', 'accent'); x, y0, y1, z = .80, -2.845, -.53, .80
    if lod == 2: b.box(-x, x, y0, y1, 1.25, 1.262, 'plastic', '#1a1b1c', 'dlrfb'); return
    # bed: floor with ribs, walls, wheel boxes
    face(b, [v(-x, y0, z), v(x, y0, z), v(x, y1, z), v(-x, y1, z)], Z, *P); face(b, [v(-x, y1, z), v(x, y1, z), v(x, y1, RAIL), v(-x, y1, RAIL)], -Y, *P); face(b, [v(-x, y1 + .05, z), v(x, y1 + .05, z), v(x, y1 + .05, RAIL), v(-x, y1 + .05, RAIL)], Y, *P)
    for sx in (1, -1):
        face(b, [v(sx * x, y0, z), v(sx * x, y1, z), v(sx * x, y1, RAIL + .004), v(sx * x, y0, RAIL + .004)], -X * sx, *P); a = [(-1.76 + .42 * math.cos(t), z + .26 * min(1., 1.35 * math.sin(t))) for t in np.linspace(0, math.pi, (11, 6)[lod])]; quads(b, [[v(sx * x, *p) for p in a], [v(sx * .60, *p) for p in a]], *P, close=False, inside=v(sx * .7, -1.76, z)); face(b, [v(sx * .60, *p) for p in a], -X * sx, *P)
        if lod == 0:
            rbox(b, *sorted((sx * .802, sx * .955)), y0 + .03, y1 - .02, RAIL - .01, RAIL + .017, .008, 'plastic', '#1b1c1e', along='y'); [b.box(*sorted((sx * .795, sx * .765)), yy - .02, yy + .02, 1.06, 1.10, 'metal', '#6b6e70') for yy in (-.75, -2.6)]
    if lod == 0:
        for i in range(9): c = -.72 + i * .18; loft(b, [[v(c + a, yy, z + h) for a, h in ((-.05, .001), (-.035, .014), (.035, .014), (.05, .001))] for yy in (y0 + .01, y1 - .02)], *P, smooth=False)
        g = K.m('tailgate', 0); S.body.panel(g, poly((S.L - .09, 1.04), (S.L + .09, 1.04), (S.L + .09, 1.12), (S.L - .09, 1.12), r=.015), 'plastic', '#141516', 0, gap=0, edge=.01, off=.004); rbox(g, -.07, .07, -2.872, -2.862, 1.055, 1.085, .008, 'plastic', '#2c2e30', along='y')
        S.body.panel(b, S.wrap(S.ua(-.458), S.ua(-.490), .42), 'rubber', '#141516', 0, gap=0, edge=0, off=-.019, inner=(.002, 'rubber', '#141516'), mirror=True)
        rod(b, (.62, -2.2, .47), (.62, -2.62, .43), .034, 12, 'metal', '#5a4a40'); rbox(b, .22, .60, -1.2, -.55, .40, .55, .06, 'metal', '#5b5e60', along='y'); b.box(-.10, .10, -2.96, -2.86, .43, .50, 'metal', '#26282a'); turned(b, v(0, -2.96, .56), [(-.06, .012), (-.022, .014), (-.02, .025), (0, .029), (.022, .018), (.029, 0)], 14, 'chrome', ALU, axis=Z, inside=(0, 0))
        for sx in (1, -1): b.box(*sorted((sx * .36, sx * .46)), -2.75, 2.45, .46, .58, 'metal', '#232527')
        rod(b, (.80, .78, 1.24), (.83, .74, 1.85), .0028, 4, 'metal', DARK); face(b, [v(-.80, -.375, .54), v(.80, -.375, .54), v(.80, -.375, 1.25), v(-.80, -.375, 1.25)], Y, 'fabric', '#4a4742')
        for yy in (-.06, .06): b.box(-.02 + yy, .02 + yy, -.16, -.10, .95, .97, 'metal', '#8c2a24')
    face(b, [v(-.80, -.42, .56), v(.80, -.42, .56), v(.80, -.42, 1.25), v(-.80, -.42, 1.25)], -Y, *P)
    K.plate(b, S.body.P(S.L + .34, .575)[0] + v(0, -.008, 0), (0, -1, 0), lod, '71K 408'); K.plate(b, S.body.P(0, .61)[0] + v(0, .01, 0), (0, 1, 0), lod, '71K 408')
    rod(b, (0, 1.2, .5), (0, -1.7, .42), .04, (8, 4)[lod], 'metal', '#26282a'); turned(b, v(0, -1.76, .39), [(-.16, .06), (-.08, .14), (.08, .14), (.16, .06)], (12, 6)[lod], 'metal', '#26282a', inside=(0, 0))
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), steel, '#8d9194', .222, extra, cap='#a9adaf', deep=.02)
