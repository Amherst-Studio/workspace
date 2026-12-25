"""Road bicycle: thin tyres, dropped bars, a long low frame. For the rail trail and the hills."""
from _bike import *
NAME = 'bike_road'; COLORS = [('scarlet', '#b3241f', '#15171a'), ('white and teal', '#e4e6e3', '#1d6f74'), ('deep blue', '#1d3c78', '#15171a'), ('graphite', '#3d4145', '#c9a227')]
CLAIM = dict(like='a road racing bicycle, 56 cm frame', length=(1.62, 1.74), wheelbase=(.97, 1.01), width=(.40, .46), source='UCI rules: 1.85 m at most; usual 56 cm frames; 700C x 25 tyre')
B = dict(wb=.99, r=.336, tyre=.026, rim=.030, rimc='#1c1e20', spokes=24, head=73, seat=73.5, stay=.410, drop=.070, rake=.045, fork=.372, headtube=.155, st=.50, sit=.745, ss=.455, tt=.475, tube=.0185, stack=.028, stem=.10, rise=.012, stemc=DARK, barc=DARK, gripc='#202224', gripm='fabric', gripr=.0148, saddle=(.27, .142), saddlec='#1c1d1f', forkc='trim', postc=DARK, post=.0145,
         bar=[(0, 0, 0), (.09, 0, .002), (.185, .012, 0), (.205, .078, -.006), (.208, .092, -.06), (.21, .055, -.118), (.212, -.02, -.128)], far=(0, 2, 4, 6), grip=[(.12, .002, .001), (.185, .012, 0), (.205, .078, -.006), (.208, .092, -.06), (.21, .055, -.118), (.212, -.02, -.128)], hoods=[(.205, .07, -.004), (.206, .105, .006), (.207, .135, .028)], hand=v(.206, .11, .016),
         arm=.1725, ring=.103, cog=.024, cogs=6, mech=.155, crank_at=0, ringc='#2b2d30', armc='#2b2d30', pose='low', lean=42, lock=60, pedal=.026, pedm='metal')
def extra(V, l, B):
    P = V.P; b, s = V.m('body', l), V.m('steer', l); u = unit(P['bb'] - P['lo'])
    if l == 0:
        o = P['lo'] + u * .29; n = v(0, -u[2], u[1]); n = n if n[2] > 0 else -n
        for q, col in ((o + n * .055, '#d7dadb'),): rod(b, q - u * .08, q + u * .06, .0365, 12, 'plastic', col); rod(b, q - u * .10, q - u * .08, .024, 12, 'plastic', 'accent', True, .0365); rod(b, q - u * .115, q - u * .10, .012, 10, 'plastic', DARK)
        for t in (-.05, .03): turned(b, o + n * .055 + u * t, [(-.002, .038), (.002, .038)], 12, 'metal', DARK, axis=u, inside=(0, 0))
        sd = unit(P['bb'] + unit(P['st'] - P['bb']) * B['ss'] - P['R'])
        for c0, d, e, m in ((P['F'], P['hd'], Y, s), (P['R'], sd, -Y, b)):                                                # rim brakes
            f = unit(e - d * (e @ d)) * .026; q = c0 + d * (B['r'] + .001) + f; rod(m, q - f * 1.1 + d * .03, q + f * .4 + d * .03, .006, 6, 'metal', STEEL)
            for x in (1, -1): pipe(m, curve([q + d * .032, q + d * .026 + X * x * .024, q + X * x * .029, q - d * .03 + X * x * .018], 2), .0065, 5, 'metal', '#3a3d40', flat=.6); k = q - d * .032 + X * x * .0165; t = unit(np.cross(d, X)) * .024; loft(m, [[k + t + X * u * .004 + d * w * .006 for u, w in ((1, 1), (-1, 1), (-1, -1), (1, -1))], [k - t + X * u * .004 + d * w * .006 for u, w in ((1, 1), (-1, 1), (-1, -1), (1, -1))]], 'rubber', BLACK, smooth=False)
        for sgn in (1, -1): label(b, 'VALLEY', (P['lo'] + u * .3) + X * sgn * (B['tube'] * 1.12), -u * -sgn if 0 else (u if sgn < 0 else -u) * 1., np.cross(X * sgn, (u if sgn < 0 else -u)), .024, 'trim', 'carpaint', gap=.0012)
        rbox(b, -.014, .014, P['sp'][1] - .105, P['sp'][1] - .095, P['sp'][2] - .1, P['sp'][2] - .07, .005, 'lamp', LAMP['tail'], along='y')
    elif l == 1: o = P['lo'] + u * .29 + v(0, -.03, .055) * .9; rod(b, o - u * .1, o + u * .06, .035, 6, 'plastic', '#d7dadb')
def more(V, B):
    P = V.P; r = lambda p: [round(float(c), 3) for c in p]
    return dict(lamps=[dict(kind='tail', point=r(P['sp'] + v(0, -.106, -.085)), dir=[0, -1, 0], part='body')], plate=None, exhaust=None, cargo=[], collision=[dict(name='frame', lo=[-.08, -.84, .06], hi=[.08, .84, .8]), dict(name='bars', lo=[-.22, .22, .78], hi=[.22, .58, 1.0])], crumple=[])
def vehicle(): return make(NAME, __doc__.strip(), B, extra, more)
