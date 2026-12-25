"""All tests of the skiff's motion against public figures and against plain sense.    python3 test_boat.py [--md]"""
import sys
from trials import *
T = skiff.T; rows = []; bad = 0
def row(what, goal, got, lo, hi, src, unit=''):
    global bad
    ok = lo <= got <= hi; bad += not ok; rows.append((what, goal, f'{got:.2f}'.rstrip('0').rstrip('.') + unit, 'yes' if ok else 'NO', src)); print('ok ' if ok else 'BAD', what, '| goal', goal, '| got', round(got, 3), unit, flush=True)
def off(): c = Input(); c.running = False; return c
def full(**k): c = Input(); c.gear = 1; c.throttle = 1.; [setattr(c, a, b) for a, b in k.items()]; return c
# floating, against the table in BOAT.md (worked out from the hull's own surface)
for who, z, trim, heel in (((), .070, .17, .1), (('motor',), .070, 2.03, 7.1), (('motor', 'rower', 'bow'), .153, -1.51, 6.93)):
    b = run(boat(who), off(), 15); n = f'{len(who)} aboard: '; row(n + 'water over the keel, m', z, -b.p[2], z - .012, z + .012, 'BOAT.md'); row(n + 'bow up, degrees', trim, b.trim(), trim - .8, trim + .8, 'BOAT.md'); row(n + 'leans right, degrees', heel, b.heel(), heel - 1.5, heel + 1.5, 'BOAT.md'); row(n + 'creeps when left alone, m/s', 0, abs(b.v[0]) + abs(b.v[1]), 0, .06, 'must rest')
# motor
b = boat(); b.lines = [Line((0, -2.05, .4), (0, -5., .3), 2.9)]; run(b, full(), 15); row('pull at a post, propeller of 8 inch pitch, N', '551 (124 lb)', b.thrust, 500, 600, '1'); row('engine speed at the post, a minute', '3700 to 3800', b.rpm, 3550, 3950, '1')
old = hull(48, 7)
for who, kg, goal in ((('motor',), 52, 17.4), (('motor', 'rower'), (52, 59), 16.), (('motor', 'rower', 'bow'), (52, 59, 82), 15.)): row(f'light 14 foot hull (48 kg), 6 hp, {len(who)} aboard, mph', f'{goal} by GPS', top(boat(who, kg), 45), goal * .86, goal * 1.14, '2')
T['mass'] = old
one = top(boat(), 45); two = top(boat(('motor', 'rower')), 45); three = top(boat(('motor', 'rower', 'bow')), 45)
row('our boat, one of 80 kg, mph', '12 to 17 (owners)', one, 12, 17.4, '2, 3'); row('our boat, two, mph', '9 to 16 (owners)', two, 9, 16, '2, 3'); row('our boat, three of 80 kg, mph', '5 to 16 (owners)', three, 5, 16, '2, 3')
b = boat(); c = full(); peak = [0.]; run(b, c, 4, each=lambda q: peak.__setitem__(0, max(peak[0], q.trim()))); run(b, c, 16); row('bow rises while it starts, degrees', '(~5 to 11)', peak[0], 5, 11, 'estimate'); row('bow up at full speed, degrees', '(~1 to 5)', b.trim(), 1, 5, 'estimate')
c.steer = -.2; h0 = b.heading(); run(b, c, 5); row('strays at full speed, tiller almost straight, degrees a second', '(under 3)', abs((b.heading() - h0 + 180) % 360 - 180) / 5, 0, 3, 'estimate')
c.steer = 15; h0 = b.heading(); q = copy.deepcopy(b); tr = []; run(q, c, 14, each=lambda s: tr.append((s.p[0], s.p[1], s.heel(), s.heading()))); xs, ys = [t[0] for t in tr[350:]], [t[1] for t in tr[350:]]; row('tiller 15 degrees left: turns right (degrees in 2 s)', 'more than 20', (tr[100][3] - h0) % 360, 20, 150, 'BOAT.md'); row('circle, tiller 15 degrees, m across', '(~15 to 40)', (max(xs) - min(xs) + max(ys) - min(ys)) / 2, 15, 40, 'estimate'); row('leans into the bend, degrees', '(~3 to 18)', max(t[2] for t in tr), 3, 18, 'estimate'); row('ships no water in it, l', 0, q.water * 1000, 0, 1, 'plain sense')
q = copy.deepcopy(b); p0 = q.p[:]; run(q, Input(), 25); row('runs on after throttle off, m', '(~8 to 40)', math.hypot(q.p[0] - p0[0], q.p[1] - p0[1]), 8, 40, 'estimate')
b = boat(); c = full(); c.gear = -1; run(b, c, 12); row('astern, mph', '(~2 to 5)', -b.speed() * MPH, 2, 5, 'estimate')
b = boat(); c = full(); c.tilt = 60; run(b, c, 6); row('motor tilted up: no push, N', 0, abs(b.thrust), 0, 5, 'plain sense')
# oars and paddle
def pace(b, c): v = []; run(b, c, 30); run(b, c, 20, each=lambda q: v.append(q.speed())); return sum(v) / len(v)
c = off(); c.tilt = 65; c.oar_l = c.oar_r = .6; row('rowing at ease, knots', '(~2 to 3)', pace(boat(('rower',)), c) * 1.944, 2, 3, 'estimate'); c.oar_l = c.oar_r = 1.; row('rowing hard, knots', '3 to 4', pace(boat(('rower',)), c) * 1.944, 2.85, 4, '4')
c.oar_l = -1.; b = boat(('rower',)); a = [0., b.heading()]
def turned(q): a[0] += (q.heading() - a[1] + 180) % 360 - 180; a[1] = q.heading()
run(b, c, 10, each=turned); row('one oar ahead, one astern: turns on the spot, degrees in 10 s', '(~90 to 270)', abs(a[0]), 90, 270, 'estimate'); row('and stays there, m', '(under 2)', math.hypot(*b.p[:2]), 0, 2, 'estimate')
c = off(); c.tilt = 65; c.push = (0, 13.3 * 3, 0); b = run(boat(('rower',)), c, 60); row('towed with 40 N, knots', '(~2.6 to 3.4; a narrower boat needs 22 N for 3)', b.speed() * 1.944, 2.6, 3.4, '5')
c = off(); c.tilt = 65; c.paddle = 1.; b = boat(('paddler',)); run(b, c, 25); h = [b.heading()]; row('paddle on the right only: turns left', 'left', 1. if 180 < h[0] < 360 else 0., 1, 1, 'plain sense')
def alt(q): c.paddle_side = 1 if int(q.t / 4) % 2 else -1
b = boat(('paddler',)); run(b, c, 40, each=alt); row('paddle, changing sides, knots', '(~1.2 to 2.5)', math.hypot(*b.v[:2]) * 1.944, 1.0, 2.6, 'estimate')
# people moving
c = off()
for x, lo, hi in ((.15, 2, 8), (.3, 5, 14), (.55, 12, 35)):
    b = boat(('paddler',)); b.people[0].to = (x, -.75, .003); run(b, c, 20); row(f'one stands {x} m to the right: leans, degrees', f'({lo} to {hi})', b.heel(), lo, hi, 'estimate')
b = boat(('motor',)); run(b, c, 5); h = b.trim(); b.people[0].to = (0, 1.12, .427); run(b, c, 15); row('walks from the motor to the bow: bow goes down, degrees', '(3 to 7)', h - b.trim(), 3, 7, 'estimate')
b = boat(()); [b.people.append(Person(80, (0, y, .36))) for y in (-1.4, -.6, .2, .8)]; run(b, c, 3); [setattr(p, 'to', (.6, p.at[1], .5)) for p in b.people]; run(b, c, 15); row('four rush to one side: goes over', 'over', float(b.over), 1, 1, 'plain sense'); row('all in the water', 4, sum(not p.aboard for p in b.people), 4, 4, 'plain sense'); run(b, c, 30); row('floats bottom up, keel over the water, m', '(.1 to .5)', b.p[2], .1, .5, 'estimate'); row('lies still, m/s', 0, math.hypot(*b.v), 0, .1, 'plain sense')
b.right(); run(b, c, 20); row('turned back: upright', 1, float(not b.over and abs(b.heel()) < 25), 1, 1, 'plain sense'); row('and still full, l', '(over 300)', b.water * 1000, 300, 1300, 'plain sense')
c.bail = 5.; run(b, c, 300); row('bailed out with a bucket, 5 l a second, 5 minutes: left, l', '(under 60)', b.water * 1000, 0, 60, 'plain sense'); c.bail = 0.
b = boat(('motor', 'rower')); b.water = .7; run(b, c, 40); row('full of water with two aboard: does not sink (foam under the seats), keel, m', '(over -0.6)', b.p[2], -.6, 0, '6'); row('and stays upright, degrees', '(under 25)', abs(b.heel()), 0, 25, '6')
# wind and waves on a lake 1 km long
w = Waves(5., 0., 900.); row('waves at 5 m/s wind over 900 m: height, m', '0.08 (JONSWAP)', w.hs, .07, .09, '7'); row('their time, s', '1.1', w.tp, .95, 1.25, '7')
v = [w.height(3., 5., i * .05) for i in range(8000)]; row('the four trains add up to that height', w.hs.__round__(3), 4 * math.sqrt(sum(a * a for a in v) / len(v)), w.hs * .9, w.hs * 1.1, 'own')
c = off(); c.wind = (0., 5.); b = boat(('rower',), heading=90); b.waves = w; run(b, c, 90); row('drifts in 5 m/s wind, m/s', '(~0.15 to 0.45)', b.v[1], .12, .5, 'estimate'); row('no water comes in, l', 0, b.water * 1000, 0, 3, 'plain sense')
b = boat(('motor', 'rower')); b.waves = Waves(9., 180., 900.); c = full(throttle=.45); c.wind = (0, -9.); hv = []; run(b, c, 40, each=lambda q: hv.append(q.trim())); row('against 9 m/s wind, half throttle: pitches, degrees up and down', '(2 to 14)', max(hv[500:]) - min(hv[500:]), 2, 14, 'estimate'); row('stays dry enough, l', '(under 40)', b.water * 1000, 0, 40, 'plain sense')
# beach, dock, ropes
beach = lambda x, y: -1.2 + .12 * max(0., y)
b = boat(); b.ground = beach; c = full(throttle=.35); c.tilt = 0; run(b, c, 4.2); c.throttle = 0.; c.gear = 0; c.tilt = 60; run(b, c, 30); y = b.p[1]; row('runs up a beach: keel on the sand', 1, float(b.aground > 20), 1, 1, 'plain sense'); row('sticks there, m/s', 0, math.hypot(*b.v), 0, .02, 'plain sense'); c.wind = (0, -4.); run(b, c, 30); row('light wind does not take it off, m', 0, abs(b.p[1] - y), 0, .1, 'plain sense'); c.push = (0, -350., 150.); run(b, c, 1.5); c.push = (0, 0, 0); run(b, c, 4); row('one pushes it off, m', '(over 1)', y - b.p[1], 1, 12, 'plain sense')
d = Dock(1.6, -8, 1.6, 8, 1.52, .3025); c = off(); c.push = (60, 0, 0); b = boat(()); b.docks = [d]; run(b, c, 20); row('pushed against the dock: side stays at its edge, m', '(0 to 0.06 in)', b.p[0] + .72 - .84, -.02, .06, 'plain sense')
c = off(); c.wind = (-8., 3.); b = boat((), x=.1); b.docks = [d]; b.waves = Waves(8., 290., 500.); b.lines = [Line(T['bow_eye'], (.9, 3.2, .35), 1.6), Line(T['cleats'][0], (.9, -3.0, .35), 1.3)]; far = [0., 0.]
def tied(q): far[0] = max(far[0], math.hypot(q.p[0], q.p[1])); far[1] = max(far[1], max(l.pull for l in q.lines))
run(b, c, 120, each=tied); row('tied with two ropes, 8 m/s wind off the dock for 2 minutes: farthest, m', '(under 1.6)', far[0], 0, 1.6, 'plain sense'); row('hardest pull on a rope, N', '(under 600)', far[1], 20, 600, 'plain sense')
n = boat(); run(n, full(), 10, dt=1 / 60); m_ = boat(); run(m_, full(), 10, dt=.02); row('same ride with frames of 1/60 and 1/50 s: apart, m', 0, abs(n.p[1] - m_.p[1]), 0, .6, 'own')
if '--md' in sys.argv: open('table.md', 'w').write('| Test | Goal | Result | Reached | Source |\n|---|---|---|---|---|\n' + ''.join('| ' + ' | '.join(str(v) for v in r) + ' |\n' for r in rows))
print('faults:', bad, 'of', len(rows)); sys.exit(bad > 0)
