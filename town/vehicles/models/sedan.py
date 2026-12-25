"""Family sedan: four doors and a trunk, the most common car in town. Base of the taxi and the police car."""
from _car import *
NAME = 'sedan'; COLORS = [('silver', '#a9adb0', '#a9adb0'), ('dark blue', '#1f3350', '#1f3350'), ('white', '#dfe0dc', '#dfe0dc'), ('burgundy', '#5c1a22', '#5c1a22'), ('beige, old', '#9c8f76', '#9c8f76'), ('green grey', '#4c5a55', '#4c5a55')]
CLAIM = dict(like='a mid-size American market sedan', length=(4.70, 4.95), width=(2.00, 2.16), height=(1.40, 1.48), wheelbase=(2.70, 2.85), source='usual mid-size sedans: 4.8 to 4.9 m long, 1.83 to 1.86 m wide without mirrors, 1.45 m high, 2.78 to 2.83 m wheelbase')
def spec():
    C = dict(half=.915, track=1.575, wheel=(.335, .215), axles=(1.40, -1.40), arch=.385, z0=.17, sill=.30, bumper=.60, drive='f', lock=37,
        plan=[(0, 2.33), (.38, 2.30), (.66, 2.19), (.815, 1.99), (.885, 1.70), (.912, 1.25), (.915, .3), (.915, -.9), (.905, -1.6), (.865, -2.12), (.76, -2.39), (.42, -2.485), (0, -2.50)],
        side=[(.15, .07), (.22, .035), (.30, .012), (.45, 0), (.62, .003), (.72, 0), (.82, .012), (.92, .03), (1.02, .045)], front=[(.15, .10), (.24, .03), (.36, 0), (.50, 0), (.58, .012), (.66, .04), (.78, .075), (.9, .12)], rear=[(.15, .12), (.28, .05), (.40, .01), (.5, 0), (.575, .004), (.615, .03), (.80, .045), (.92, .06), (1.02, .08)],
        top=[(2.4, .70), (2.1, .755), (1.6, .84), (1.0, .905), (.6, .925), (-.5, .945), (-1.3, .975), (-1.9, .99), (-2.55, .985)], crown=[(-2.5, .02), (-1.8, .03), (.9, .05), (1.8, .055), (2.35, .03)],
        belt=[(0, 1.02, .93), (.42, .97, .925), (.68, .82, .92), (.775, .55, .93), (.80, -.2, .935), (.785, -1.0, .955), (.70, -1.45, .97), (.45, -1.72, .985), (0, -1.80, .985)], roof=[(0, .28, 1.375), (.34, .25, 1.372), (.52, .17, 1.368), (.575, .02, 1.378), (.60, -.35, 1.388), (.585, -.85, 1.378), (.52, -1.08, 1.36), (.34, -1.17, 1.35), (0, -1.20, 1.35)], H=.445, kA=2, back=dict(w=.62, b0=.02),
        hood_w=[(.74, .5), (.74, 1.6), (.70, 2.05), (.60, 2.5)], prepare=prepare, floor=.27, firewall=1.0, cabin_back=-1.30, dash=(.60, .93), drive_x=-.37, wheel_at=(-.37, .42, .84), console=(-.32, .62, .27, .50), inside=('#3a3b3d', '#4b4d50', '#7a7b7a', '#c9c5ba'), posts=[-.28],
        doors=[(('f', .80, -.28, .30, [(.60, .965), (.02, 1.312), (-.235, 1.318), (-.235, .965)], 'front', ('#5a5c5e', '#3f4144', '#7a7b7a')), {}), (('r', -.28, -1.17, .30, [(-.325, .965), (-.325, 1.32), (-.80, 1.31), (-1.13, 1.09), (-1.16, .985)], 'front', ('#5a5c5e', '#3f4144', '#7a7b7a')), {})],
        seats=[('driver', -.37, -.05, .50, .50, 'single'), ('front', .37, -.05, .50, .50, 'single'), ('back', 0, -.88, .52, 1.26, 'bench')], door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('back_1', 'door_rl'), ('back_2', 'door_rr')], exhaust=[dict(point=[.55, -2.47, .25], dir=[0, -1, -.1])],
        parts=dict(hood=((0, 1.05, .93), (1, 0, 0), dict(lim=[0, 58])), trunk=((0, -1.86, .99), (-1, 0, 0), dict(lim=[0, 70]))))
    return C
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.02: poly(*p, r=r, k=3); a0, a1 = .47, ua(1.86); L = S.L
    lamp = q((a0, .60), (a0 + .06, .655), (a1 - .12, .725), (a1, .735), (a1 - .10, .66), (a0 + .22, .59), r=.012); turn_ = lamp.intersection(box(a1 - .24, 0, 9, 9)).buffer(-.012)
    C['front_end'] = dict(lamp_y=1.86, lamps=[(lamp, 'head', dict(parts=[(turn_, 'turn', .03)], bulbs=[(a0 + .17, .632, .036, 'head'), (a0 + .28, .656, .034, 'head')], depth=.07)), (q((.56, .30), (.70, .32), (.70, .38), (.56, .38)), 'head', dict(bulbs=[(.63, .345, .028, 'head')], depth=.05))],
        grilles=[(q((-.40, .545), (.40, .545), (.44, .655), (-.44, .655)), dict(kind='slats', n=3, slot='chrome', color='#a4a8aa', frame=('chrome', '#b9bdbf'))), (q((-.46, .27), (.46, .27), (.40, .40), (-.40, .40)), dict(kind='mesh', n=3, nx=18, t=.007))])
    t0, t1 = L - .72, L - .97 - .10; tail = q((L - .44, .70), (L - .44, .85), (t0 - .1, .885), (t1 - .10, .875), (t1 - .02, .76), (t0, .70), r=.02); cutl = lambda g, x0, x1: g.intersection(box(L - x0, 0, L - x1, 9)); part = lambda x0, x1, z0=0, z1=9: tail.intersection(box(L - x0, z0, L - x1, z1)).buffer(-.008)
    C['rear_end'] = dict(bumper=.60, part='trunk', lamps=[(cutl(tail, 9, .705), 'tail', dict(parts=[(part(1.3, .712, .785), 'brake', .018), (part(1.3, .712, 0, .775), 'turn', .022)], depth=.045)), (cutl(tail, .695, 0), 'tail', dict(part='trunk', parts=[(part(.688, .56, .785), 'brake', .018), (part(.688, .56, 0, .775), 'tail', .02), (part(.55, .4), 'reverse', .02)], depth=.045))], lid=lambda S: S.wrap(L - .70, L + .70, .605).difference(box(-9, .60, 99, .605)), deck=lambda S: Polygon([(-.70, -9), (.70, -9), (.66, -2.3), (.62, -1.87), (0, -1.90), (-.62, -1.87), (-.66, -2.3)]))
def extra(K, lod):
    K.mirror(lod, .60, .945); b = K.m('body', lod); S = K.S
    if lod == 2: return
    K.plate(K.m('trunk', lod), S.body.P(S.L, .74)[0] + v(0, -.004, 0), (0, -1, .08), lod); K.plate(b, S.body.P(0, .47)[0] + v(0, .012, 0), (0, 1, 0), lod)
    if lod == 0:
        rod(b, (.55, -2.30, .255), (.55, -2.425, .245), .032, 14, 'chrome', '#8a8e91', False); disc(b, (.55, -2.40, .248), .03, (0, -1, 0), 14, 'plastic', '#0a0a0b'); turned(b, (.55, -2.425, .245), [(0, .032), (0, .027), (-.06, .027)], 14, 'metal', '#3c3f42', axis=(0, -1, 0), inside=(-.03, 9))
        face(b, [v(-.62, -1.24, .90), v(.62, -1.24, .90), v(.60, -1.80, .955), v(-.60, -1.80, .955)], Z, 'fabric', '#2a2b2d'); face(b, [v(-.72, -1.22, .28), v(.72, -1.22, .28), v(.66, -1.32, .92), v(-.66, -1.32, .92)], Y, 'fabric', '#2a2b2d')
        w = .50; z = .42; y0, y1 = -1.36, -2.36; face(b, [v(-w, y0, z), v(w, y0, z), v(w, y1, z), v(-w, y1, z)], Z, 'fabric', '#232425'); face(b, [v(-w, y0, z), v(w, y0, z), v(w, y0, .94), v(-w, y0, .94)], -Y, 'fabric', '#232425'); face(b, [v(-w - .14, y1, z), v(w + .14, y1, z), v(w + .14, y1, .60), v(-w - .14, y1, .60)], Y, 'plastic', '#1b1c1e')
        for sx in (1, -1): face(b, [v(sx * x, -2.29, h) for x, h in ((w, z), (.71, z), (.71, .93), (w, .93))], -Y, 'fabric', '#232425')
        for sx in (1, -1): face(b, [v(sx * w, y0, z), v(sx * w, y1, z), v(sx * w, y1, .96), v(sx * w, y0, .94)], -X * sx, 'fabric', '#232425')
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), five, '#a7abae', .222, extra)
