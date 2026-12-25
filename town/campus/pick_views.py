"""Where to stand for the pictures: on a walk, with a clear view of the subject. ./run.sh py ../campus/pick_views.py -> views.json"""
from plan import *
WANT = dict(pond_walk=(-960, 80, 60, 110), pond_east=(-930, 60, 40, 90), library_south=(-1078, 20, 35, 60), union=(-1086, -100, 30, 60), quad=(-1100, -230, 35, 70), honors=(-1270, 236, 25, 50), honors_yard=(-1290, 268, 15, 60), isenberg=(-835, 300, 25, 75), fac=(-880, 245, 45, 75),
            works=(-1190, -420, 30, 60), north=(-1050, -330, 35, 65), woods=(-640, -400, 30, 60), hill=(-700, 60, 30, 60), dining=(-1160, 285, 25, 55), street=(-860, -330, 30, 70), field=(-1176, 380, 45, 80), west=(-1290, 40, 25, 55))
J = json.load(open(D + '/out/campus.json')); T = shapely.STRtree([Point(t[1], t[2]) for t in J['trees']]); walls = shapely.STRtree([b.poly for b in ALL]); things = shapely.STRtree([Point(i[1], i[2]) for i in J['placements'] if i[0] not in ('leaves', 'drain', 'manhole', 'tactile', 'grass_tuft', 'cover_low', 'reeds')])
out = {}
for n, (x, y, near, far) in WANT.items():
    best = None
    for p in J['paths']:
        l = LineString(list(zip(p['p'][::2], p['p'][1::2])))
        if p['m'] == 'paint' or l.distance(Point(x, y)) > far: continue
        for s in np.arange(1, l.length, 3.):
            q = l.interpolate(s); d = q.distance(Point(x, y))
            if not near <= d <= far or not AREA.buffer(-12).contains(q) or (len(BUILDS := walls.query(q.buffer(7), 'intersects'))): continue
            sight = LineString([q, (x + (q.x - x) * .25, y + (q.y - y) * .25)])
            if len(walls.query(sight, 'intersects')): continue
            t_ = len(T.query(sight.buffer(1.2), 'intersects')); close = len(T.query(q.buffer(6), 'intersects')); th = len(things.query(q.buffer(2.6), 'intersects')); u = l.interpolate(min(l.length, s + 6)); w = l.interpolate(max(0, s - 6)); a = heading(w.x, w.y, u.x, u.y); b = heading(q.x, q.y, x, y); k = abs(math.cos(math.radians(a - b)))
            score = 2.2 * k - .7 * t_ - 1.2 * close - .8 * th + min(12, len(things.query(sight.buffer(9), 'intersects'))) * .12 + p['w'] * .15
            if best is None or score > best[0]: best = (score, round(q.x, 1), round(q.y, 1))
    if best: out[n] = dict(eye=[best[1], best[2]], at=[x, y], aim=3)
    print(n, best)
open(D + '/views.json', 'w').write('{' + ',\n '.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in out.items()) + '}\n')
