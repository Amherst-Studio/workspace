"""Delivery van: high roof, sliding doors on both sides, barn doors at the back, racks and parcels inside. Invented courier livery."""
from _car import *
from _car import _sector
NAME = 'van'; COLORS = [('white', '#dcdcd6', '#2f6f73'), ('courier teal', '#2f6f73', '#e4e0d2'), ('grey', '#8b8f90', '#8b8f90'), ('dark blue', '#22354f', '#d8a53a'), ('white, plain, old', '#cfcec4', '#cfcec4')]
CLAIM = dict(like='a full-size high-roof cargo van of about 2015', length=(5.98, 6.09), width=(2.38, 2.54), height=(2.76, 2.82), wheelbase=(3.72, 3.78), source='published sizes of a common 2015 high-roof cargo van with the long wheelbase: 6.03 m long (237.6 in), 2.065 m wide without mirrors (81.3 in), 2.80 m high (110.1 in), wheelbase 3.75 m (147.6 in)')
CARD = ('#4b4d50', '#36383b', '#5f6265'); PL = ('plastic', '#2a2c2e'); AY = 1.875; R_, W_ = .356, .235
def spec():
    return dict(fine=True, half=1.016, track=1.735, wheel=(R_, W_), axles=(AY, -AY), arch=.398, archup=.022, flare=.004, flare_w=.10, z0=.27, sill=.43, bumper=.70, drive='r', lock=38, tub=.60, tub2=.65, bay_w=.55, step=(.21, .12), cabstep=(.28, .22), roofround=.34, roll=.055, roofroll=.14, bulge=.030,
        plan=[(0, 2.888), (.50, 2.865), (.80, 2.76), (.94, 2.58), (.993, 2.28), (1.014, 1.75), (1.016, .8), (1.016, -2.5), (1.010, -2.95), (.986, -3.08), (.92, -3.132), (.4, -3.135), (0, -3.135)],
        side=[(.24, .055), (.34, .022), (.46, .006), (.62, .002), (.80, 0), (1.10, 0), (1.30, .008), (1.42, .024)], front=[(.26, .09), (.36, .025), (.48, 0), (.66, 0), (.72, .028), (.86, .050), (1.00, .095), (1.14, .175), (1.30, .29), (1.45, .42)], rear=[(.26, .06), (.36, .008), (.48, 0), (.62, 0), (.68, .034), (.75, .040), (1.45, .052)],
        lines=[dict(z=[(2.3, 1.02), (1.6, 1.10), (-3.1, 1.12)], h=[(2.3, 0), (2.0, .004), (-2.9, .004), (-3.1, 0)], up=.04, dn=.11)],
        top=[(2.9, .99), (2.65, 1.12), (2.35, 1.24), (2.0, 1.34), (1.7, 1.39), (1.4, 1.40), (0, 1.40), (-3.2, 1.40)], crown=[(-3.2, .003), (1.5, .02), (2.3, .05), (2.9, .028)], decklines=[([(2.0, .60), (2.8, .46)], .012, .07, 1.95, 2.84)],
        belt=[(0, 2.20, 1.285), (.50, 2.13, 1.29), (.80, 1.94, 1.305), (.935, 1.56, 1.345), (.985, .9, 1.36), (.99, -2.2, 1.36), (.975, -2.97, 1.36), (.60, -3.062, 1.36), (0, -3.068, 1.36)],
        roof=[(0, 1.22, 2.715), (.46, 1.18, 2.715), (.70, 1.06, 2.71), (.82, .80, 2.72), (.872, .2, 2.728), (.878, -2.1, 2.728), (.865, -2.85, 2.715), (.52, -2.965, 2.70), (0, -2.975, 2.70)], H=1.385, kA=2, roofcrown=.068, header=.55, back=dict(w=.76, b0=.20, top=.62), pillar=.055,
        hood_w=[(.91, .5), (.90, 1.95), (.83, 2.5), (.72, 3.0)], prepare=prepare, cowl_w=.80, cowl=.07, floor=.58, firewall=2.02, cabin_back=.42, dash=(1.57, 1.34), dash_deep=.40, drive_x=-.46, wheel_at=(-.46, 1.36, 1.28), tilt=38, wheel_r=.20, screen=True, inside=('#3b3d3f', '#46494c', '#4f5457', '#b9b9b2'), posts=[], pose='truck', seatback=.62, win_r=.05,
        doors=[(('f', 1.66, .62, .44, [(1.55, 1.415), (1.22, 1.93), (1.07, 2.03), (.72, 2.04), (.72, 1.415)], 'front', CARD), dict(zb=1.17)), (('s', .60, -.68, .44, None, 'front', CARD), dict(zb=1.17, hinge_kind='slide', travel=1.24))], bumper_skin=PL, rbumper_skin=PL, sill_skin=PL, lip=PL, lipout=.008, nose_split=.70, handlec='#1b1c1e', trim_from=.60, sidecut=None,
        seats=[('driver', -.46, .86, .97, .54, 'single', 14), ('front', .46, .86, .97, .54, 'single', 14)], door_of=[('driver', 'door_fl'), ('front', 'door_fr')], exhaust=[dict(point=[.6, -2.7, .31], dir=[.2, -1, -.2])], boxes=[dict(name='nose', lo=[-.99, 1.98, .27], hi=[.99, 2.89, 1.30]), dict(name='body', lo=[-1.016, -3.135, .27], hi=[1.016, 1.98, 1.40]), dict(name='upper', lo=[-.93, -3.0, 1.40], hi=[.93, 1.55, 2.78])],
        parts=dict(hood=((0, 2.22, 1.30), (1, 0, 0), dict(lim=[0, 50])), back_r=((.93, -3.075, 1.2), (0, 0, 1), dict(lim=[-170, 0])), back_l=((-.93, -3.075, 1.2), (0, 0, 1), dict(lim=[0, 170]))))
def prepare(S, C):
    ua = S.ua; q = lambda *p, r=.018: poly(*p, r=r, k=3); L = S.L
    # tall lamps that climb back along the wings
    lamp = q((.630, .835), (.90, .815), (float(ua(2.40)), .930), (float(ua(2.16)), 1.215), (float(ua(2.36)), 1.215), (.690, .985), r=.022); amb = lamp.intersection(box(float(ua(2.33)), 1.07, 9, 9)).buffer(-.012); brow = lamp.difference(shapely.affinity.translate(lamp, 0, -.022)).intersection(box(.70, 0, float(ua(2.33)), 9)).buffer(-.003)
    C['front_end'] = dict(lamp_y=2.14, lamps=[(lamp, 'head', dict(parts=[(amb, 'turn', .028), (brow, 'white', .018)], bulbs=[(.78, .895, .050, 'head'), (.93, .955, .044, 'head')], depth=.07, bucket='#8b9093'))],
        grilles=[(q((-.50, .735), (.50, .735), (.575, .935), (.50, 1.000), (-.50, 1.000), (-.575, .935), r=.03), dict(kind='slats', n=3, t=.026, slot='chrome', color='#9da2a5', depth=.06, frame=('plastic', '#1b1c1e'))), (q((-.56, .36), (.56, .36), (.50, .56), (-.50, .56), r=.04), dict(kind='mesh', n=4, nx=13, t=.010, depth=.06)), (q((.70, .42), (.88, .44), (.88, .54), (.70, .54), r=.035), dict(kind='open', depth=.05))])
    t = q((L - 1.00, .80), (L - 1.00, 1.335), (L - .945, 1.355), (L - .915, 1.33), (L - .915, .80), r=.02); part = lambda z0, z1: t.intersection(box(-9, z0, 99, z1)).buffer(-.008)
    C['rear_end'] = dict(bumper=.64, part='back', split=True, thick=.03, inside='#c4c6c4', lamps=[(t, 'tail', dict(parts=[(part(1.12, 9), 'brake', .016), (part(.98, 1.11), 'turn', .018), (part(0, .97), 'reverse', .018)], depth=.04, bucket='#4a0f12'))], lid=lambda S: S.wrap(L - .895, L + .895, .66), deck=lambda S: box(-.895, -9, .895, -3.0), hatch=lambda S: shapely.box(S.cu[-1] - .82, -.05, S.cu[-1] + .82, S.H - .05))
def shelves(b, sx, y0, y1, P):
    for i, yy in enumerate((y0, (y0 + y1) / 2, y1)): [b.box(*sorted((sx * a, sx * c)), yy - .015, yy + .015, .86 if i == 1 else .62, 1.95, 'metal', '#8b8f91') for a, c in ((.80, .83), (.42, .445))]     # the middle post stands on the wheel box
    R = random.Random(5 + sx)
    for z in (.87, 1.29, 1.71):
        b.box(*sorted((sx * .42, sx * .83)), y0, y1, z, z + .025, 'metal', '#a3a7a8'); y = y0 + .03
        while y < y1 - .25: w, h, d = R.uniform(.18, .42), R.uniform(.12, .34), R.uniform(.24, .36); b.box(*sorted((sx * .82, sx * (.82 - d))), y, min(y + w, y1), z + .025, z + .025 + h, 'paint', R.choice(['#a98458', '#b8946a', '#9a7447', '#c9c2b0']), 'd'); y += w + R.uniform(.02, .12)
def hold(K, lod, wall='#c4c6c4', back=.42, end=-3.0):
    """Inside of the load space: floor, walls to the roof, and the wall behind the seats."""
    b = K.m('body', lod); S = K.S; zf = K.C['floor'] + .03; w = .91; top = 2.64; face(b, [v(-w, end, zf), v(w, end, zf), v(w, back, zf), v(-w, back, zf)], Z, 'metal', '#5d6163'); face(b, [v(-w, back, zf), v(w, back, zf), v(.85, back, top), v(-.85, back, top)], -Y, 'metal_panel', wall)
    if lod: return
    face(b, [v(-w, end, zf), v(w, end, zf), v(w, end - .075, zf + .07), v(-w, end - .075, zf + .07)], Z, 'metal', '#3c4043')          # step up to the sill of the doors
    ys = sorted({*np.linspace(back, end, 14), -AY + .48, -AY + .40, -AY + .24, -AY, -AY - .24, -AY - .40, -AY - .48}, reverse=True)
    over = lambda y: max(zf, R_ + math.sqrt(max(0., .25 - (y + AY) ** 2)))                                          # the wall ends on the wheel box, clear of the arch
    for sx in (1, -1):
        for a, c in zip(ys, ys[1:]):
            m = (a + c) / 2
            if -.70 < m < .60: continue
            face(b, [v(sx * w, a, over(a)), v(sx * w, c, over(c)), v(sx * w, c, 1.33), v(sx * w, a, 1.33)], -X * sx, 'metal_panel', wall)
        turned(b, v(0, -AY, R_), [(sx * w * .999, .50), (sx * .62, .50)], 12, 'metal', '#8b8f90', inside=(sx * .7, 0), arc=(200, 340)); face(b, [v(sx * .62, -AY + .5 * math.cos(t), R_ + .5 * math.sin(t)) for t in np.linspace(.45, math.pi - .45, 11)], -X * sx, 'metal', '#8b8f90')
    face(b, [v(-w, back + .03, zf), v(w, back + .03, zf), v(.85, back + .03, top), v(-.85, back + .03, top)], Y, 'plastic', '#4b4e51')
def slots(R): return [_sector(R, 2 * math.pi * i / 8, .26, .34, .58, .84, .018) for i in range(8)]
def outside(K, lod):
    b = K.m('body', lod); S = K.S; K.mirror2(lod, 1.52, 1.43, size=(.082, .170, .085), reach=.112, color='#1b1c1e')
    if lod == 2:
        [K.m('door_f' + n, 2).box(*sorted((sx * 1.08, sx * 1.235)), 1.48, 1.56, 1.43, 1.73, 'plastic', '#1b1c1e') for sx, n in ((1, 'r'), (-1, 'l'))]; return
    pl = K.m('back_l', lod); K.plate(pl, S.body.P(S.L + .46, .86)[0] + v(0, -.003, 0), (0, -1, 0), lod); K.plate(b, S.body.P(0, .63)[0] + v(0, .001, 0), (0, 1, 0), lod)
    if lod: return
    # caps over the wheel nuts
    for n, sx, y in (('fr', 1, AY), ('fl', -1, AY), ('rr', 1, -AY), ('rl', -1, -AY)): turned(K.m('wheel_' + n, 0), v(sx * K.C['track'] / 2, y, R_), [(sx * .062, .092), (sx * .088, .086), (sx * .102, .060), (sx * .108, 0)], 18, 'metal', '#b4b8ba', inside=(0, 0))
    S.body.panel(b, box(S.ua(-.72), 1.265, S.ua(-2.08), 1.305), 'plastic', '#141516', 0, gap=0, edge=.012, off=.003, mirror=True)      # rail of the sliding door
    for n, sx in (('back_r', 1), ('back_l', -1)): m = K.m(n, 0); rbox(m, *sorted((sx * .05, sx * .09)), -3.108, -3.078, 1.04, 1.22, .01, 'plastic', '#1b1c1e', along='z'); [b.box(*sorted((sx * .865, sx * .898)), -3.112, -3.055, z - .05, z + .05, 'metal', '#2a2c2e') for z in (.84, 1.24)]
    rbox(b, -.80, .80, -3.134, -3.06, .53, .575, .015, 'plastic', '#1b1c1e', along='x')                                                   # rear step
    rod(b, (.6, -1.4, .34), (.6, -2.7, .31), .032, 10, 'metal', '#5a4a40')
    for sx in (1, -1): b.box(*sorted((sx * .62, sx * .84)), .75, 1.5, .40, .43, 'plastic', '#141516'); b.box(*sorted((sx * .42, sx * .56)), -3.0, 2.55, .33, .46, 'metal', '#232527')
    face(b, [v(-.93, 2.02, .58), v(.93, 2.02, .58), v(.93, .40, .58), v(-.93, .40, .58)], -Z, 'plastic', UNDER)
def extra(K, lod):
    outside(K, lod); S = K.S; b = K.m('body', lod); G = S.cab
    if lod < 2:
        hold(K, lod)
        band(K, lod, S.wrap(S.ua(1.40), S.ua(-1.40), .64, .76), 'plastic', '#222426')
        # livery: a plain band and two words
        q = S.side_poly([(-.82, 1.46), (-1.02, 1.80), (-2.76, 1.80), (-2.76, 1.46)]); G.panel(b, q, 'carpaint', 'trim', lod, gap=0, edge=0, off=(.004, .02)[lod], step=(.14, .12) if lod == 0 else None, mirror=True)
        if lod == 0:
            [shelves(b, sx, -2.75, -.78, None) for sx in (1, -1)]
            for sx in (1, -1): a = S.ab(-1.81, 2.05)[0]; p = S.cab.P(*a)[0] * [sx, 1, 1]; n = S.cab.N(*a)[0] * [sx, 1, 1]; r = v(0, sx, 0); label(b, 'QUABBIN PARCEL', p + n * .012, r, np.cross(n, r), .17, 'trim', 'carpaint')
def vehicle(): return assemble(NAME, __doc__.strip(), spec(), slots, '#8d9194', .232, extra, cap='#54585a', deep=.02)
