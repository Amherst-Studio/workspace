"""The dam at the west end and the culvert under Locks Pond Road, placed as on the 2025 aerial picture. Heights and shapes of the walls are invented to fit the surveyed ground.
x east, y north of ORIGIN. dam: z = 0 is the lake's level; culvert: z = 0 is the road."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shore import *
import places as pl, json
IDS = ['dam', 'culvert']; O = (6495., -12440.); L = lambda p: (p[0] - O[0], -(p[1] - O[1])); A, B, C, E = map(L, pl.APRON); BX, BY = pl.BRIDGE
_l = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../out/land.json')); RIV = [[p[0], p[1]] for s in _l['streams'] if s['name'] == 'Sawmill River' for p in s['p']]; ROAD = next(r[3] for r in _l['roads'] if r[0] == 'Locks Pond Road' and min(math.hypot(x - BX, y - BY) for x, y in zip(r[3][::2], r[3][1::2])) < 25)
def cross():
    from shapely.geometry import LineString
    a = LineString(RIV); b = LineString(list(zip(ROAD[::2], ROAD[1::2]))); p = a.intersection(b); p = p if p.geom_type == 'Point' else p.geoms[0]; t = b.project(p); q, r = b.interpolate(t - 4), b.interpolate(t + 4); d = math.hypot(r.x - q.x, r.y - q.y); return p.x, p.y, ((r.x - q.x) / d, -(r.y - q.y) / d)
X, Y, U = cross()
REC = dict(dam=dict(id='dam', ring=[[-9, -36], [15, -36], [15, 22], [-9, 22]], origin=[*O], level='lake', roof=None), culvert=dict(id='culvert', ring=[[-7, -7], [7, -7], [7, 7], [-7, 7]], origin=[round(X, 2), round(Y, 2)], level='road', roof=None))
CON, OLD, STONE, DARK = '#b1ada2', '#96928a', '#87837a', '#1b1e1f'
def wall(m, a, b, w, z0, z1, slot='concrete', col=CON, z2=None):
    """Wall from a to b, w thick to the right of the way, top from z1 to z2."""
    d = math.dist(a, b); n = ((b[1] - a[1]) / d * w, -(b[0] - a[0]) / d * w); P = [a, (a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]), b]; T = [z1, z1, z2 if z2 is not None else z1, z2 if z2 is not None else z1]
    for i in range(4): j = (i + 1) % 4; m.poly([(*P[i], z0), (*P[j], z0), (*P[j], T[j]), (*P[i], T[i])], slot, col)
    m.poly([(*p, t) for p, t in zip(P, T)], slot, col)
def build(b, lod, m, P): (dam if b['id'] == 'dam' else culvert)(m, lod == 0, P)
def dam(m, near, P):
    d = math.dist(A, B); u = ((B[0] - A[0]) / d, (B[1] - A[1]) / d); n = (u[1], -u[0]); n = n if (C[0] - B[0]) * n[0] + (C[1] - B[1]) * n[1] > 0 else (-n[0], -n[1]); at = lambda t, o: (A[0] + u[0] * t + n[0] * o, A[1] + u[1] * t + n[1] * o); fall = lambda o: -.3 - .12 * o
    bx(m, [at(-.4, -.25), at(d + .4, -.25), at(d + .4, .3), at(-.4, .3)], -1.8, -.03, 'concrete', OLD)     # crest
    S = 6 if near else 1; W = 5.4
    for i in range(S): o0, o1 = .3 + (W - .3) * i / S, .3 + (W - .3) * (i + 1) / S; q = [(*at(0, o0), fall(o0)), (*at(0, o1), fall(o0) - .02), (*at(d, o1), fall(o0) - .02), (*at(d, o0), fall(o0))]; q = q if (q[1][0] - q[0][0]) * (q[2][1] - q[1][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[1][0]) > 0 else q[::-1]; m.poly(q, 'wood', ['#4b4138', '#43392f', '#52473b'][i % 3]); r = [(*at(0, o1), fall(o0) - .02), (*at(0, o1), fall(o0) - .5), (*at(d, o1), fall(o0) - .5), (*at(d, o1), fall(o0) - .02)]; k = (r[1][0] - r[2][0], r[1][1] - r[2][1]); m.poly(r if k[1] * n[0] - k[0] * n[1] < 0 else r[::-1], 'wood', '#3a3129')
    bx(m, [at(-5.4, -.55), at(0, -.55), at(0, .65), at(-5.4, .65)], -1.8, .5, 'concrete', CON); bx(m, [at(-.35, .65), at(0, .65), at(0, W + .5), at(-.35, W + .5)], -2.2, .12, 'concrete', CON)
    bx(m, [at(d, -.6), at(d + 1.7, -.6), at(d + 1.7, 1.), at(d, 1.)], -1.8, .62, 'concrete', CON); bx(m, [at(d, 1.), at(d + .35, 1.), at(d + .35, W + .5), at(d, W + .5)], -2.2, .12, 'concrete', CON)
    # downstream wall of the dam, dry stone with a concrete cap, and its pipe railing
    Q = [(-2.2, 3.4), (-5.4, -4.), (-6., -12.), (-6., -26.), (-5., -33.)]; T = [.62, .66, .75, .95, 1.25]
    for i in range(4):
        wall(m, Q[i], Q[i + 1], .5, -2.6, T[i] - .12, 'stone', STONE, T[i + 1] - .12); a, c = Q[i], Q[i + 1]; wall(m, a, c, .62, T[i] - .12, T[i], 'concrete', CON, T[i + 1])
        if near:
            L_ = math.dist(a, c); k = max(1, round(L_ / 2.4)); f = lambda t: (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t, T[i] + (T[i + 1] - T[i]) * t)
            for j in range(k + (i == 3)): p = f(j / k); m.tube((p[0] - .15, p[1], p[2] - .05), (p[0] - .15, p[1], p[2] + 1.02), .024, n=6, slot='metal', color='#7f8587')
            for h in (.52, 1.0): p, q = f(0), f(1); m.tube((p[0] - .15, p[1], p[2] + h), (q[0] - .15, q[1], q[2] + h), .02, n=6, slot='metal', color='#7f8587')
    # gate house over the outlet
    gx, gy = -2.1, -12.6; ring = [(gx - 1.4, gy - 1.7), (gx + 1.4, gy - 1.7), (gx + 1.4, gy + 1.7), (gx - 1.4, gy + 1.7)]; bx(m, [(x + (.3 if x > gx else -.3), y + (.3 if y > gy else -.3)) for x, y in ring], -.6, .72, 'concrete', CON); roof(m, ring, 'gable', 2.95, 26, .25, 'roof_seam', '#54595c', 'block', '#a5a198', axis=(0, 1), trim='#e8e4d8', lod=0 if near else 1)
    for p, q in zip(ring, ring[1:] + ring[:1]): m.poly([(*p, .72), (*q, .72), (*q, 2.95), (*p, 2.95)], 'block', '#a5a198')
    x = gx - 1.4; m.poly([(x - .02, gy + .5, .76), (x - .02, gy - .5, .76), (x - .02, gy - .5, 2.75), (x - .02, gy + .5, 2.75)], 'metal', '#3d5243')
    if near: m.tube((gx + 2.2, gy, .3), (gx + 2.2, gy, 1.35), .05, n=8, slot='metal', color='#4a4f50'); [m.tube((gx + 2.2 + .3 * math.cos(k * math.pi / 4), gy + .3 * math.sin(k * math.pi / 4), 1.35), (gx + 2.2 + .3 * math.cos((k + 1) * math.pi / 4), gy + .3 * math.sin((k + 1) * math.pi / 4), 1.35), .016, n=5, slot='metal', color='#8a2f28') for k in range(8)]; bar(m, (gx + 1.92, gy, 1.35), (gx + 2.48, gy, 1.35), .03, .02, '#8a2f28', 'metal')
    bx(m, [(gx + 1.7, gy - .5), (gx + 2.9, gy - .5), (gx + 2.9, gy + .5), (gx + 1.7, gy + .5)], -1.6, .3, 'concrete', OLD)
def culvert(m, near, P):
    n = (U[1], -U[0]); at = lambda s, t, o: (U[0] * t * s + n[0] * o * s, U[1] * t * s + n[1] * o * s)
    for s in (1, -1):
        o = 4.6; w, h0, h1 = 2.2, -4.1, -1.5; col = CON
        for t0, t1, z0, z1 in ((-3.6, -w, -5.2, .12), (w, 3.6, -5.2, .12), (-w, w, h1, .12)): bx(m, [at(s, t0, o - .4), at(s, t1, o - .4), at(s, t1, o), at(s, t0, o)], z0, z1, 'concrete', col, True)
        q = [(*at(s, -w, o - .35), h0 - 1), (*at(s, w, o - .35), h0 - 1), (*at(s, w, o - .35), h1), (*at(s, -w, o - .35), h1)]; m.poly(q, 'concrete', DARK); m.poly(q[::-1], 'concrete', DARK)
        for k in (-1, 1) if near else (): a, c = at(s, k * 3.6, o - .1), at(s, k * 6.4, o + 3.2); f = (a, c) if (k * s > 0) == (s > 0) else (c, a); g = [(*f[0], 0), (*f[1], 0)]; z = {a: .12, c: -2.4}; wall(m, f[0], f[1], .35, -5.2, z[f[0]], 'concrete', col, z[f[1]])
