"""Street views of the places that are new in Sprint 14 -> tools/s14.csv   (geo/run.sh py tools/s14views.py)"""
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places
import json, random, numpy as np, shapely as s
W = places.TOWN+'/'; G = W + 'geo/'
R = {r['id']: r for r in json.load(open(G + 'records/buildings.json'))}
P = {i: s.Polygon([(x + r['origin'][0], r['origin'][1] - y) for x, y in r['ring']]).buffer(0) for i, r in R.items()}
T = s.STRtree(list(P.values())); K = list(P)
def view(n, i, d=None, h=3.0, hour=13):
    r = R[i]; q = np.array([(x + r['origin'][0], r['origin'][1] - y) for x, y in r['ring']]); f = r['front'] or 0
    a, b = q[f], q[(f + 1) % len(q)]; m = (a + b) / 2; t = (b - a) / np.linalg.norm(b - a); c = np.array([t[1], -t[0]])
    if P[i].contains(s.Point(m + c * .5)): c = -c
    size = max(np.ptp(q[:, 0]), np.ptp(q[:, 1])); d = d or max(16, min(75, size * .75))
    for turn in (.45, -.45, .15, -.15, .8, -.8, 0):
        for k in (1, .8, .6):
            v = c * np.cos(turn) + t * np.sin(turn); e = m + v * d * k; l = s.LineString([e, m + c * .4])
            if not [K[j] for j in T.query(s.Point(e).buffer(1.5)) if P[K[j]].intersects(s.Point(e).buffer(1.5))] and not [K[j] for j in T.query(l) if K[j] != i and P[K[j]].intersects(l)]:
                return f'{n},{e[0]:.1f},{e[1]:.1f},{m[0]:.1f},{m[1]:.1f},{h},70,{hour},0,free,7'
    print('no free view', n)
o = ['name,eyeX,eyeZ,aimX,aimZ,eyeHeightAboveGround,fovDegrees,hour,weather,mode,settleSeconds']
for n, i, h in (('homedepot', 'ma-113334_901587', 4), ('mountainfarms', 'ma-113143_900839', 5), ('lowes', 'ma-112366_900936', 4), ('bigy', 'toa-16870', 4), ('agystore', 'ma-111501_900033', 2.5), ('fieldstone', 'ma-115540_904285', 3), ('worcester', 'ma-115601_905255', 3)):
    o.append(view(n, i, h=h))
random.seed(14); H = [r for r in R.values() if not r['protected'] and r['use'] and 'amily' in r['use'] and r['kind'] == 'house' and r['front'] is not None]
H = H or [r for r in R.values() if not r['protected'] and r['kind'] == 'house']
for k, (lo, hi) in enumerate(((1700, 1830), (1830, 1880), (1880, 1915), (1915, 1945), (1945, 1962), (1962, 1980), (1980, 2000), (2000, 2030))):
    c = [r for r in H if r['year'] and lo <= r['year'] < hi]; random.shuffle(c)
    for r in c[:1]: o.append(view(f"h{r['year']}", r['id'], d=20, h=1.7))
open(W + 'tools/s14.csv', 'w').write('\n'.join(x for x in o if x) + '\n'); print(len(o), 'lines'); print('\n'.join(x or '-' for x in o))
