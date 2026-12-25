"""Writes out/malls.json with a fixed seed: town/geo/run.sh py ../malls/lay.py [part ...]     parts: lots fronts service small verge finish"""
import time; from kit import *; import big
t0 = time.time(); want = sys.argv[1:] or ['lots', 'small', 'fronts', 'service', 'verge', 'finish']; P = Mall(); tick = lambda s: print(f'-- {s}: {len(P.items)} things, {len(P.bays)} bays, {len(P.trees)} trees, {time.time() - t0:.0f} s', flush=True)
if 'lots' in want:
    for n, L in LOTS.items(): big.ways_in(P, n)
    for n in ('Hampshire Mall lot', 'Mountain Farms lot', 'Mountain Farms west lot', 'Home Depot lot', 'Supermarket lot', 'Hampshire Mall west lot'):
        big.big(P, n, full=.92 if 'west' not in n else .5); tick(n)
    done = 0
    for i in (MALL, FARMS, DEPOT, MARKET):
        got = []
        for d in sorted(doors(i), key=lambda d: -d['w']):
            if all(math.dist((d['x'], d['y']), o) > 15 for o in got) and big.crossing(P, d): got.append((d['x'], d['y'])); done += 1
    print('crossings', done)
for part in ('fronts', 'service', 'small', 'verge'):
    if part in want and os.path.exists(f'{HERE}/{part}.py'): __import__(part).run(P); tick(part)
if 'lots' in want:
    for n in LOTS:
        if LOTS[n]['use'] in ('big', 'back', 'far'): big.rim(P, n)
    tick('rims')
if 'finish' in want:
    import settle, finish, wear
    settle.run(P); finish.run(P); settle.run(P) and finish.run(P); wear.run(P); settle.run(P); tick('finish')
J = P.data(); J.update(paving(P)); J['areas'] = P.areas; J['trees'], J['shrubs'] = P.trees, P.shrubs; json.dump(J, open(HERE + '/out/malls.json', 'w'), separators=(',', ':')); print({k: len(v) for k, v in J.items() if hasattr(v, '__len__')}, round(os.path.getsize(HERE + '/out/malls.json') / 1e6, 2), 'MB')
from collections import Counter; print(Counter((l[0].split(' ')[0], l[1], l[4].split(' ', 1)[-1] if l[4][0].isdigit() else l[4]) for l in P.lost).most_common(25))
