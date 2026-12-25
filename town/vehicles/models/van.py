"""Delivery van: high roof, sliding doors on both sides, barn doors at the back, racks and parcels inside. Invented courier livery."""
from _car import *
NAME = 'van'; COLORS = [('white', '#dcdcd6', '#2f6f73'), ('courier teal', '#2f6f73', '#e4e0d2'), ('grey', '#8b8f90', '#8b8f90'), ('dark blue', '#22354f', '#d8a53a'), ('white, plain, old', '#cfcec4', '#cfcec4')]
CLAIM = dict(like='a full-size high-roof cargo van', length=(5.75, 6.10), width=(2.30, 2.55), height=(2.45, 2.75), wheelbase=(3.55, 3.80), source='usual full-size high-roof vans: 5.9 to 6.0 m long, 2.02 to 2.06 m wide without mirrors, 2.5 to 2.7 m high, 3.66 to 3.75 m wheelbase')
CARD = ('#4b4d50', '#36383b', '#5f6265'); PL = ('plastic', '#2a2c2e')
def spec():
    return dict(half=1.02, track=1.74, wheel=(.36, .235), axles=(1.83, -1.83), arch=.425, archup=.02, z0=.26, sill=.42, bumper=.66, drive='r', lock=38, tub=.58, bay_w=.55, step=(.24, .15), cabstep=(.28, .24), roofround=.35,
        plan=[(0, 2.78), (.48, 2.75), (.80, 2.62), (.93, 2.40), (.99, 2.0), (1.015, 1.5), (1.02, .8), (1.02, -2.4), (1.015, -2.95), (.985, -3.10), (.90, -3.145), (.4, -3.15), (0, -3.15)],
        side=[(.24, .05), (.32, .02), (.44, .004), (.62, .010), (.66, 0), (.95, .0), (1.25, .012), (1.35, .02)], front=[(.24, .08), (.34, .02), (.48, 0), (.62, 0), (.70, .015), (.9, .06), (1.05, .13), (1.25, .24)], rear=[(.24, .06), (.34, .01), (.46, 0), (.60, 0), (.64, .035), (.70, .045), (1.35, .055)],
        top=[(2.8, .98), (2.5, 1.06), (2.1, 1.18), (1.7, 1.27), (1.4, 1.30), (0, 1.30), (-3.2, 1.30)], crown=[(-3.2, .003), (1.5, .02), (2.2, .05), (2.8, .03)], roll=.035,
        belt=[(0, 2.12, 1.20), (.50, 2.05, 1.205), (.80, 1.86, 1.225), (.93, 1.50, 1.27), (.975, .8, 1.28), (.98, -2.2, 1.28), (.965, -2.98, 1.28), (.60, -3.075, 1.28), (0, -3.08, 1.28)], roof=[(0, 1.10, 2.47), (.46, 1.06, 2.47), (.70, .95, 2.465), (.80, .70, 2.475), (.845, .2, 2.48), (.85, -2.1, 2.48), (.835, -2.82, 2.47), (.50, -2.93, 2.46), (0, -2.94, 2.46)], H=1.21, kA=2, roofcrown=.06, bulge=.035, header=.42, back=dict(w=.74, b0=.16, top=.42), pillar=.055,
        hood_w=[(.90, .5), (.88, 1.9), (.78, 2.5), (.70, 3.0)], prepare=prepare, cowl_w=.80, cowl=.07, floor=.56, firewall=1.98, cabin_back=.42, dash=(1.52, 1.30), dash_deep=.40, drive_x=-.46, wheel_at=(-.46, 1.32, 1.24), tilt=38, wheel_r=.20, screen=True, inside=('#3b3d3f', '#46494c', '#4f5457', '#b9b9b2'), posts=[], pose='truck', seatback=.62,
        doors=[(('f', 1.62, .62, .43, [(1.42, 1.33), (1.05, 1.83), (.98, 1.93), (.70, 1.935), (.70, 1.33)], 'front', CARD), dict(zb=1.12)), (('s', .60, -.66, .43, None, 'front', CARD), dict(zb=1.10, hinge_kind='slide', travel=1.22))], bumper_skin=PL, rbumper_skin=PL, sill_skin=PL, lip=PL, lipout=.010, nose_split=.66, handlec='#1b1c1e', trim_from=.60, sidecut=None,
        seats=[('driver', -.46, .84, .93, .54, 'single', 14), ('front', .46, .84, .93, .54, 'single', 14)], door_of=[('driver', 'door_fl'), ('front', 'door_fr')], exhaust=[dict(point=[.6, -2.6, .3], dir=[.2, -1, -.2])], boxes=[dict(name='nose', lo=[-.98, 1.98, .26], hi=[.98, 2.78, 1.2]), dict(name='body', lo=[-1.02, -3.15, .26], hi=[1.02, 1.98, 1.3]), dict(name='upper', lo=[-.93, -3.0, 1.3], hi=[.93, 1.45, 2.53])],
        parts=dict(hood=((0, 2.13, 1.2), (1, 0, 0), dict(lim=[0, 50])), back_r=((.93, -3.09, 1.2), (0, 0, 1), dict(lim=[-170, 0])), back_l=((-.93, -3.09, 1.2), (0, 0, 1), dict(lim=[0, 170]))))
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.018: poly(*p, r=r, k=3); L = S.L; a1 = float(ua(2.18)); lamp = q((.58, .74), (.86, .74), (a1, 1.0), (a1 - .10, 1.04), (.66, .93)); amb = lamp.intersection(box(a1 - .24, 0, 9, 9)).buffer(-.014)
    C['front_end'] = dict(lamp_y=2.18, lamps=[(lamp, 'head', dict(parts=[(amb, 'turn', .03)], bulbs=[(.76, .83, .055, 'head')], depth=.07))], grilles=[(q((-.52, .70), (.52, .70), (.56, .88), (-.56, .88)), dict(kind='slats', n=4, t=.014, color='#24272a')), (q((-.55, .34), (.55, .34), (.55, .46), (-.55, .46)), dict(kind='slats', n=2))])
    t = q((L - .99, .74), (L - .99, 1.16), (L - .905, 1.16), (L - .905, .74), r=.01); part = lambda z0, z1: t.intersection(box(-9, z0, 99, z1)).buffer(-.008)
    C['rear_end'] = dict(bumper=.62, part='back', split=True, thick=.03, inside='#c4c6c4', lamps=[(t, 'tail', dict(parts=[(part(1.02, 9), 'brake', .018), (part(.88, 1.01), 'turn', .02), (part(0, .87), 'reverse', .02)], depth=.04))], lid=lambda S: S.wrap(L - .885, L + .885, .64), deck=lambda S: box(-.885, -9, .885, -3.0), hatch=lambda S: shapely.box(S.cu[-1] - .80, -.05, S.cu[-1] + .80, S.H - .05))
def shelves(b, sx, y0, y1, P):
    for yy in (y0, (y0 + y1) / 2, y1): b.box(*sorted((sx * .80, sx * .83)), yy - .015, yy + .015, .62, 1.85, 'metal', '#8b8f91'); b.box(*sorted((sx * .42, sx * .445)), yy - .015, yy + .015, .62, 1.85, 'metal', '#8b8f91')
    R = random.Random(5 + sx)
    for z in (.72, 1.16, 1.60):
        b.box(*sorted((sx * .42, sx * .83)), y0, y1, z, z + .025, 'metal', '#a3a7a8'); y = y0 + .03
        while y < y1 - .25: w, h, d = R.uniform(.18, .42), R.uniform(.12, .34), R.uniform(.24, .36); b.box(*sorted((sx * .82, sx * (.82 - d))), y, min(y + w, y1), z + .025, z + .025 + h, 'paint', R.choice(['#a98458', '#b8946a', '#9a7447', '#c9c2b0']), 'd'); y += w + R.uniform(.02, .12)
def hold(K, lod, wall='#c4c6c4', back=.42, end=-3.02):
    """Inside of the load space: floor, walls to the roof, and the wall behind the seats."""
    b = K.m('body', lod); S = K.S; zf = K.C['floor'] + .03; w = .90; face(b, [v(-w, end, zf), v(w, end, zf), v(w, back, zf), v(-w, back, zf)], Z, 'metal', '#5d6163'); face(b, [v(-w, back, zf), v(w, back, zf), v(.84, back, 2.40), v(-.84, back, 2.40)], -Y, 'metal_panel', wall)
    if lod: return
    ys = [y for y in np.linspace(back, end, 14)]
    for sx in (1, -1):
        for a, c in zip(ys, ys[1:]):
            m = (a + c) / 2
            if -.68 < m < .60: continue
            face(b, [v(sx * w, a, zf), v(sx * w, c, zf), v(sx * w, c, 1.27), v(sx * w, a, 1.27)], -X * sx, 'metal_panel', wall)
        turned(b, v(0, -1.83, .36), [(sx * w * .999, .50), (sx * .60, .50)], 12, 'metal', '#8b8f90', inside=(sx * .7, 0), arc=(200, 340)); face(b, [v(sx * .60, -1.83 + .5 * math.cos(t), .36 + .5 * math.sin(t)) for t in np.linspace(.4, math.pi - .4, 11)], -X * sx, 'metal', '#8b8f90')
    face(b, [v(-w, back + .03, zf), v(w, back + .03, zf), v(.84, back + .03, 2.40), v(-.84, back + .03, 2.40)], Y, 'plastic', '#4b4e51')
def outside(K, lod):
    b = K.m('body', lod); S = K.S; K.mirror(lod, 1.50, 1.33, size=(.095, .16), stalk=.08, color='#1b1c1e')
    if lod == 2: return
    pl = K.m('back_l', lod); K.plate(pl, S.body.P(S.L + .45, .80)[0] + v(0, -.004, 0), (0, -1, 0), lod, 'V26 814'); K.plate(b, S.body.P(0, .56)[0] + v(0, .012, 0), (0, 1, 0), lod, 'V26 814')
    if lod == 0:
        for sx in (1, -1): S.body.panel(b, S.wrap(S.ua(-.70), S.ua(-2.0 + .0) , 1.20, 1.235).intersection(box(S.ua(-.70), 0, S.ua(-2.02), 9)), 'metal', '#2a2c2e', 0, gap=0, edge=.02, off=.006, mirror=True) if sx > 0 else None
        for n, sx in (('back_r', 1), ('back_l', -1)): m = K.m(n, 0); rbox(m, *sorted((sx * .05, sx * .09)), -3.13, -3.10, 1.0, 1.18, .01, 'plastic', '#1b1c1e', along='z'); [b.box(*sorted((sx * .89, sx * .935)), -3.125, -3.06, z - .04, z + .04, 'metal', '#2a2c2e') for z in (.80, 1.18)]
        rod(b, (.6, -1.4, .33), (.6, -2.6, .30), .032, 10, 'metal', '#5a4a40')
        for sx in (1, -1): b.box(*sorted((sx * .62, sx * .84)), .75, 1.5, .40, .43, 'plastic', '#141516')
    face(b, [v(-.93, 1.98, .56), v(.93, 1.98, .56), v(.93, .40, .56), v(-.93, .40, .56)], -Z, 'plastic', UNDER) if lod == 0 else None
def extra(K, lod):
    outside(K, lod); S = K.S; b = K.m('body', lod); G = S.cab; H = S.H
    # livery: a plain band and two words
    if lod < 2:
        hold(K, lod); q = S.side_poly([(-.74, 1.36), (-.96, 1.70), (-2.74, 1.70), (-2.74, 1.36)]); G.panel(b, q, 'carpaint', 'trim', lod, gap=0, edge=0, off=(.004, .02)[lod], step=(.14, .12) if lod == 0 else None, mirror=True)
        if lod == 0:
            [shelves(b, sx, -2.75, -.75, None) for sx in (1, -1)]
            for sx in (1, -1): p = S.cab.P(*S.ab(-1.95, 1.93)[0])[0] * [sx, 1, 1]; n = S.cab.N(*S.ab(-1.95, 1.93)[0])[0] * [sx, 1, 1]; r = v(0, sx, 0); label(b, 'QUABBIN PARCEL', p + n * .012, r, np.cross(n, r), .17, 'trim', 'carpaint')
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), steel, '#8d9194', .208, extra, cap='#54585a', deep=.02)
