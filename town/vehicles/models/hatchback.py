"""Old hatchback: small, boxy, black bumpers, five doors. The car of students."""
from _car import *
NAME = 'hatchback'; COLORS = [('faded red', '#a03a30', '#a03a30'), ('pale blue', '#7f9db0', '#7f9db0'), ('white', '#d6d5cd', '#d6d5cd'), ('dark green', '#2c4a3c', '#2c4a3c'), ('mustard', '#b98d2c', '#b98d2c'), ('grey', '#6c7072', '#6c7072')]
CLAIM = dict(like='a compact five-door hatchback of the late 1980s and 1990s', length=(3.85, 4.15), width=(1.78, 1.98), height=(1.36, 1.46), wheelbase=(2.42, 2.55), source='usual compacts of the period: 3.9 to 4.1 m long, 1.66 to 1.70 m wide without mirrors, 1.40 m high, 2.45 to 2.50 m wheelbase')
CARD = ('#4a4d52', '#34363a', '#6a7076')
def spec():
    return dict(half=.845, track=1.45, wheel=(.295, .175), axles=(1.24, -1.24), arch=.345, archup=.005, z0=.17, sill=.27, bumper=.575, drive='f', lock=38, tub=.49,
        plan=[(0, 2.03), (.42, 2.01), (.68, 1.94), (.78, 1.82), (.828, 1.55), (.843, 1.1), (.845, .2), (.845, -1.0), (.83, -1.5), (.80, -1.82), (.72, -1.95), (.40, -1.985), (0, -1.99)],
        side=[(.15, .06), (.22, .03), (.30, .008), (.46, 0), (.60, .002), (.625, .010), (.66, .008), (.80, .014), (.95, .034)], front=[(.15, .10), (.22, .035), (.32, 0), (.52, 0), (.56, .012), (.585, .05), (.75, .07), (.85, .10)], rear=[(.15, .10), (.24, .03), (.34, 0), (.54, 0), (.565, .012), (.585, .045), (.95, .075)],
        top=[(2.05, .735), (1.8, .765), (1.2, .84), (.8, .885), (.4, .905), (-1.2, .925), (-2.0, .93)], crown=[(-2.0, .005), (.7, .035), (1.4, .045), (2.0, .025)], roll=.035,
        belt=[(0, .99, .89), (.40, .955, .888), (.63, .84, .888), (.71, .60, .90), (.735, 0, .91), (.735, -1.0, .925), (.70, -1.66, .93), (.45, -1.80, .93), (0, -1.83, .93)], roof=[(0, .36, 1.345), (.33, .34, 1.345), (.50, .27, 1.34), (.565, .12, 1.348), (.59, -.3, 1.355), (.59, -.95, 1.348), (.55, -1.33, 1.33), (.35, -1.43, 1.32), (0, -1.45, 1.32)], H=.44, kA=2, roofcrown=.04, back=dict(w=.56, b0=.035, top=.07), pillar=.042,
        hood_w=[(.69, .5), (.69, 1.4), (.66, 2.5)], prepare=prepare, cowl_w=.60, floor=.26, firewall=.90, cabin_back=-1.22, dash=(.52, .90), dash_deep=.36, drive_x=-.34, wheel_at=(-.34, .345, .83), tilt=25, wheel_r=.18, console=(-.36, .5, .26, .42), w=.09, screen=False, inside=('#33363a', '#3d4044', '#5f666e', '#b5b3aa'), posts=[-.30],
        doors=[(('f', .76, -.30, .27, [(.565, .935), (.10, 1.29), (-.26, 1.297), (-.26, .935)], 'front', CARD), {}), (('r', -.30, -1.06, .27, [(-.345, .935), (-.345, 1.297), (-.80, 1.292), (-.98, 1.20), (-1.02, .945)], 'front', CARD), {})],
        bumper_skin=('plastic', '#26282a'), rbumper_skin=('plastic', '#26282a'), nose_split=.572, handlec='#1b1c1e', sideglass=[], pose='chair',
        seats=[('driver', -.34, -.10, .47, .47, 'single'), ('front', .34, -.10, .47, .47, 'single'), ('back', 0, -.84, .49, 1.14, 'bench', 20)], seatback=.56, door_of=[('driver', 'door_fl'), ('front', 'door_fr'), ('back_1', 'door_rl'), ('back_2', 'door_rr')], exhaust=[dict(point=[-.42, -1.94, .22], dir=[0, -1, -.1])],
        parts=dict(hood=((0, 1.0, .89), (1, 0, 0), dict(lim=[0, 58])), hatch=((0, -1.43, 1.34), (-1, 0, 0), dict(lim=[0, 80]))))
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.012: poly(*p, r=r, k=3); L = S.L; a1 = float(ua(1.78)); lamp = q((.40, .588), (a1, .588), (a1, .708), (.40, .698)); amb = lamp.intersection(box(a1 - .19, 0, 9, 9)).buffer(-.01)
    C['front_end'] = dict(lamp_y=1.78, lamps=[(lamp, 'head', dict(parts=[(amb, 'turn', .03)], bulbs=[(.515, .653, .05, 'head')], depth=.07))], grilles=[(q((-.375, .592), (.375, .592), (.375, .698), (-.375, .698)), dict(kind='slats', n=5, slot='plastic', color='#2a2c2e', t=.009)), (q((-.38, .24), (.38, .24), (.38, .32), (-.38, .32)), dict(kind='slats', n=2))])
    C['sideglass'] = [S.side_poly([(-1.10, .955), (-1.075, 1.205), (-1.16, 1.27), (-1.27, 1.26), (-1.44, .97)], .03)]
    t = q((L - .74, .60), (L - .76, .78), (L - .55, .78), (L - .55, .60)); part = lambda z0, z1: t.intersection(box(-9, z0, 99, z1)).buffer(-.007)
    C['rear_end'] = dict(bumper=.578, part='hatch', cabpart='hatch', lamps=[(t, 'tail', dict(parts=[(part(.725, 9), 'turn', .018), (part(.655, .72), 'brake', .02), (part(0, .65), 'reverse', .02)], depth=.04))], lid=lambda S: S.wrap(L - .535, L + .535, .60).union(S.wrap(L - .66, L + .66, .795)), deck=lambda S: box(-.64, -9, .64, -1.60), hatch=lambda S: shapely.box(S.cu[-1] - .625, -.05, S.cu[-1] + .625, S.H - .025))
def extra(K, lod):
    K.mirror(lod, .56, .905, size=(.075, .055), stalk=.055, color='#1b1c1e'); b = K.m('body', lod); S = K.S; h = K.m('hatch', lod)
    if lod == 2: return
    K.plate(h, S.body.P(S.L, .70)[0] + v(0, -.004, 0), (0, -1, .08), lod, '2F 9136'); K.plate(b, S.body.P(0, .44)[0] + v(0, .01, 0), (0, 1, 0), lod, '2F 9136')
    B = S.body
    if lod == 0:
        B.panel(b, S.wrap(S.ua(1.24 - .37), S.ua(-1.24 + .37), .50, .535).difference(unary_union([S.wrap(S.ua(y) - .006, S.ua(y) + .006, .4, .6) for y in (.76, -.30)])).intersection(box(S.ua(.76) , 0, S.ua(-.86), 9)), 'plastic', '#26282a', 0, gap=.004, edge=.012, off=.011, mirror=True, twin=None) if 0 else None
        rod(b, (-.42, -1.8, .225), (-.42, -1.955, .215), .024, 10, 'metal', '#5d4c40', False); disc(b, (-.42, -1.94, .216), .022, (0, -1, 0), 10, 'plastic', '#0a0a0b'); turned(b, (-.42, -1.955, .215), [(0, .024), (0, .020), (-.04, .020)], 10, 'metal', '#3c3f42', axis=(0, -1, 0), inside=(-.02, 9))
        face(b, [v(-.58, -1.18, .87), v(.58, -1.18, .87), v(.56, -1.74, .90), v(-.56, -1.74, .90)], Z, 'fabric', '#26282a'); face(b, [v(-.58, -1.18, .865), v(.58, -1.18, .865), v(.56, -1.74, .895), v(-.56, -1.74, .895)], -Z, 'fabric', '#26282a')
        w, z, y0, y1 = .49, .42, -1.12, -1.90; face(b, [v(-w - .16, y0, z), v(w + .16, y0, z), v(w + .16, y1, z), v(-w - .16, y1, z)], Z, 'fabric', '#2b2d30'); face(b, [v(-w - .15, y1, z), v(w + .15, y1, z), v(w + .15, y1, .59), v(-w - .15, y1, .59)], Y, 'plastic', '#26282a'); [face(b, [v(sx * w, y0, z), v(sx * w, y1 + .02, z), v(sx * w, y1 + .02, .88), v(sx * w, y0, .86)], -X * sx, 'fabric', '#2b2d30') for sx in (1, -1)]; face(b, [v(-.66, y0 - .01, .28), v(.66, y0 - .01, .28), v(.60, y0 - .1, .86), v(-.60, y0 - .1, .86)], -Y, 'fabric', '#2b2d30')
        p = S.cab.P(S.cu[-1], .06)[0]; q = S.cab.P(S.cu[-1] - .40, .10)[0]; rod(h, p + v(0, -.012, 0), q + v(0, -.012, 0), .005, 5, 'rubber', BLACK)
        for sx in (1, -1): face(b, [v(sx * a, -1.885, c) for a, c in ((.49, .42), (.62, .42), (.62, .84), (.49, .84))], -Y, 'fabric', '#2b2d30')
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), steel, '#9da1a3', .172, extra, cap='#2a2c2e', deep=.02)
