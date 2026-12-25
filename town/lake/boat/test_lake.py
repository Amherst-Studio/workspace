"""The skiff on the real lake of this folder: at its dock in wind, once round the lake, up the boat ramp.    ./run.sh py ../lake/boat/test_lake.py
Map y grows south, the boat's y north: boat = (x, -y)."""
import os, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/..']
import json, math, numpy as np, shapely, lk
from trials import *
L = json.load(open(D + '/../out/lake.json')); W = shapely.geometry.Polygon(); bad = 0; T = skiff.T
def ok(t, v, lo, hi):
    global bad
    g = lo <= v <= hi; bad += not g; print('ok ' if g else 'BAD', t, round(float(v), 3), f'({lo} to {hi})', flush=True)
poly = lk.lake(); poly = shapely.geometry.Polygon(poly.exterior); x0, y0, x1, y1 = [int(v) for v in poly.buffer(40).bounds]; X, Y = np.meshgrid(np.arange(x0, x1 + 2, 1.), np.arange(y0, y1 + 2, 1.)); H = (lk.height(X.ravel(), Y.ravel()).reshape(X.shape) - lk.LEVEL).tolist()
def bottom(x, y):
    u, v = x - x0, -y - y0; i, j = int(u), int(v)
    if not (0 <= i < len(H[0]) - 1 and 0 <= j < len(H) - 1): return 9.
    u -= i; v -= j; a, b = H[j], H[j + 1]; return (a[i] * (1 - u) + a[i + 1] * u) * (1 - v) + (b[i] * (1 - u) + b[i + 1] * u) * v
docks = [Dock(p[0], -p[1], p[2], -p[3], d['w'], d['deck']) for d in L['docks'] for p in [d['p']]]
def put(b): s = boat((), x=b['x'], y=-b['y'], heading=b['heading']); s.ground = bottom; s.docks = [d for d in docks if math.hypot(d.x - b['x'], d.y + b['y']) < 40]; return s
mine = next(b for b in L['boats'] if b['use'] == 'drive'); s = put(mine); ok('water under the boat at its place, m', -bottom(*s.p[:2]), .3, 9)
R = rot(s.q); at = [T['bow_eye'], T['cleats'][0], T['cleats'][1]]; far = 0
def world(a): return s.p[0] + R[0] * a[0] + R[1] * a[1], s.p[1] + R[3] * a[0] + R[4] * a[1]
ties = [(p[0], -p[1], mine and .3025 + .06) for p in mine['tied']]; own = []
for t in ties: a = min(at, key=lambda a: math.dist(world(a), t[:2])); own.append((a, t, max(math.dist(world(a), t[:2]) + .15, .5)))
for wind in range(0, 360, 45):
    s = put(mine); s.lines = [Line(*o) for o in own]; s.waves = Waves(7., wind, 500.); c = Input(); c.running = False; c.tilt = 65; c.wind = (7 * math.sin(math.radians(wind)), 7 * math.cos(math.radians(wind))); m = [0., 0., 0.]
    def see(q): m[0] = max(m[0], math.dist(q.p[:2], (mine['x'], -mine['y']))); m[1] = max(m[1], q.aground); m[2] = max(m[2], q.water)
    run(s, c, 60, each=see); ok(f'tied up, 7 m/s wind toward {wind} degrees: moves, m', m[0], 0, 1.6); ok('   pushed onto the ground, N', m[1], 0, 60); ok('   water in it, l', m[2] * 1000, 0, 5)
# once round the lake, 45 m from the shore, by a simple pilot who slows down for bends
core = poly.buffer(-85).buffer(40, quad_segs=24); way = max(getattr(core, 'geoms', [core]), key=lambda g: g.area).exterior; P = lambda d: (lambda q: (q.x, -q.y))(way.interpolate(d % way.length)); d = way.project(shapely.geometry.Point(mine['x'], mine['y'])); a, b = P(d), P(d + 5)
s = boat(('motor', 'bow'), x=a[0], y=a[1], heading=math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))); s.ground = bottom; s.waves = Waves(4., 120., 700.); c = Input(); c.gear = 1; end = d + way.length; hit = 0.; least = 9.; off = 0.; lean = 0.; toward = lambda q: math.degrees(math.atan2(q[0] - s.p[0], q[1] - s.p[1])); part = lambda a: (a + 180) % 360 - 180
while d < end and s.t < 1200:
    here = shapely.geometry.Point(s.p[0], -s.p[1]); e = way.project(here); d += clamp((e - d + way.length / 2) % way.length - way.length / 2, 0., 10.); turn = part(toward(P(d + 14)) - s.heading()); soon = part(toward(P(d + 45)) - s.heading()); want = 7. if abs(soon) < 20 else 3.6; c.steer = clamp(turn * .8 + math.degrees(s.w[2]) * .35, -28, 28); c.throttle = clamp(.55 + (want - s.speed()) * .5, 0., 1.)
    s.docks = [k for k in docks if math.hypot(k.x - s.p[0], k.y - s.p[1]) < 25]; run(s, c, .1); hit = max(hit, s.aground); least = min(least, -bottom(*s.p[:2])); off = max(off, way.distance(here)); lean = max(lean, abs(s.heel()))
ok('round the lake: way, m', way.length, 2000, 9000); ok('   time, s', s.t, 200, 1100); ok('   mean speed, mph', way.length / s.t * MPH, 7, 16); ok('   touches the ground, N', hit, 0, 0); ok('   least depth, m', least, .6, 20); ok('   farthest from the way, m', off, 0, 25); ok('   leans at most, degrees', lean, 0, 30); ok('   water in it, l', s.water * 1000, 0, 20)
# the boat ramp: slowly in from the lake, motor up in time, then with the oars until the keel sits on it
import places
from shapely.ops import nearest_points
r = np.array(places.RAMP).mean(0); q = nearest_points(shapely.geometry.Point(places.RAMP_END), poly.exterior)[1]; u = np.array([q.x - r[0], q.y - r[1]]); u /= math.hypot(*u); a = (q.x + u[0] * 25, q.y + u[1] * 25); s = boat(x=a[0], y=-a[1], heading=math.degrees(math.atan2(-u[0], u[1]))); s.ground = bottom; s.docks = [k for k in docks if math.hypot(k.x - a[0], k.y + a[1]) < 40]; c = Input(); c.gear = 1; c.throttle = .3
aim = (q.x - u[0] * 9, -(q.y - u[1] * 9)); err = lambda: part(math.degrees(math.atan2(aim[0] - s.p[0], aim[1] - s.p[1])) - s.heading()) + math.degrees(s.w[2]) * .4
while -bottom(s.p[0] - u[0] * 3, s.p[1] + u[1] * 3) > .75 and s.t < 60: c.steer = clamp(err(), -30, 30); run(s, c, .1)
c.gear = 0; c.throttle = 0.; c.tilt = 60.
while s.aground < 60 and s.t < 120: e = clamp(err() * .05, -.6, .6); c.oar_l = clamp(.6 + e, -1, 1); c.oar_r = clamp(.6 - e, -1, 1); run(s, c, .1)
c.oar_l = c.oar_r = 0.; run(s, c, 10); ok('boat ramp: keel sits on it, N', s.aground, 20, 1900); ok('   lies still, m/s', math.hypot(*s.v), 0, .03); ok('   ground under the bow, m', bottom(s.p[0] - u[0] * 1.95, s.p[1] + u[1] * 1.95), -.3, .4)
print('faults:', bad); sys.exit(bad > 0)
