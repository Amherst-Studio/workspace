"""Mountain bicycle: fat knobbed tyres, a sprung fork, disc brakes, wide flat bars. For the woods and the hills."""
from _bike import *
NAME = 'bike_mountain'; COLORS = [('forest', '#3d5a3a', '#1b1d1f'), ('orange', '#c8591c', '#1b1d1f'), ('slate blue', '#4a6478', '#1b1d1f'), ('matt black', '#2b2d2f', '#8c3a2c')]
CLAIM = dict(like='a 29 inch hardtail mountain bicycle', length=(1.84, 1.98), wheelbase=(1.13, 1.22), width=(.72, .80), source='usual size L hardtails; 29 x 2.25 tyre')
B = dict(wb=1.175, r=.370, tyre=.057, rim=.018, rimc='#1f2123', spokes=32, knobs=True, disc=True, head=67.5, seat=73.5, stay=.440, drop=.058, rake=.048, fork=.50, headtube=.115, st=.41, sit=.70, ss=.35, tt=.385, ttd=.03, tube=.0205, travel=.12, stack=.03, stem=.05, rise=.006, stemc=DARK, barc=DARK, gripc='#1d1e1f', gripr=.0168, saddle=(.27, .145), saddlec='#1c1d1f', postc=DARK, post=.0155, barr=.0145,
         bar=[(0, 0, 0), (.05, 0, .002), (.12, -.004, .016), (.24, -.026, .022), (.378, -.055, .026)], far=(0, 2, 4), grip=[(.25, -.028, .0222), (.378, -.055, .026)], hand=v(.315, -.04, .024), arm=.175, ring=.066, cog=.023, cogs=10, mech=.17, crank_at=0, ringc='#2b2d30', armc='#2b2d30', pose='bent', lean=40, lock=70, pedal=.05, pedm='metal')
def extra(V, l, B):
    P = V.P; b, s = V.m('body', l), V.m('steer', l); u = unit(P['bb'] - P['lo'])
    if l == 0:
        f = V.m('fork_lower', l); q = P['F'] + v(-.052, -.038, .08); rbox(f, q[0] - .016, q[0] + .016, q[1] - .02, q[1] + .02, q[2] - .03, q[2] + .032, .008, 'metal', '#303337', along='x'); q = P['R'] + v(-.052, .055, .072); rbox(b, q[0] - .016, q[0] + .016, q[1] - .03, q[1] + .03, q[2] - .018, q[2] + .018, .008, 'metal', '#303337', along='x')
        pipe(b, curve([P['lo'] + v(-.03, -.03, .03), P['lo'] + u * .3 + v(-.03, 0, -.01), P['bb'] + v(-.034, -.01, .02), P['R'] + v(-.06, .2, .02), P['R'] + v(-.055, .07, .085)], 4), .0026, 4, 'rubber', '#202122', False)
        for sgn in (1, -1): label(b, 'RIDGE', (P['lo'] + u * .3) + X * sgn * (B['tube'] * 1.12), (u if sgn < 0 else -u), np.cross(X * sgn, (u if sgn < 0 else -u)), .03, '#e8e4d6', 'carpaint', gap=.0012)
        g = P['R'] + v(0, -.0, 0); a = np.linspace(-.1, .9, 7)
        for i in range(6): two(b, [P['st'] + v(x * .035 * (1 if j else .4), -.02 - .19 * t, .03 + .05 * t + (.0 if abs(x) else .012)) for x, j, t in ((-1, 0, i / 6), (1, 0, i / 6), (1, 1, (i + 1) / 6), (-1, 1, (i + 1) / 6))], 'plastic', BLACK) if 0 else None
def more(V, B): return dict(lamps=[], plate=None, exhaust=None, cargo=[], collision=[dict(name='frame', lo=[-.1, -.97, .06], hi=[.1, .97, .76]), dict(name='bars', lo=[-.39, .12, .82], hi=[.39, .42, 1.1])], crumple=[])
def vehicle(): return make(NAME, __doc__.strip(), B, extra, more)
