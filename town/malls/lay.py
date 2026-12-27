"""Writes out/malls.json with a fixed seed: town/geo/run.sh py ../malls/lay.py [part ...]     parts: lots fronts service small verge finish"""
import time, pickle; from kit import *; import big
t0 = time.time(); want = sys.argv[1:] or ['lots', 'small', 'fronts', 'service', 'verge', 'finish']; P = Mall(); tick = lambda s: print(f'-- {s}: {len(P.items)} things, {len(P.bays)} bays, {len(P.trees)} trees, {time.time() - t0:.0f} s', flush=True)
if 'resume' in want: want = ['resume']
if 'lots' in want:
    for n, L in LOTS.items(): big.ways_in(P, n)
    for n in ('Hampshire Mall lot', 'Mountain Farms lot', 'Mountain Farms west lot', 'Home Depot lot', 'Supermarket lot', 'Hampshire Mall west lot'):
        big.big(P, n, full=.92 if 'west' not in n else .5); tick(n)
    done = 0
    for i in (MALL, FARMS, DEPOT, MARKET):
        got = []
        for d in sorted([d for d in doors(i) if d['w'] > 1.5], key=lambda d: -d['w']):          # doors for customers, not the staff doors at the back
            if all(math.dist((d['x'], d['y']), o) > 15 for o in got) and big.crossing(P, d): got.append((d['x'], d['y'])); done += 1
    print('crossings', done)
for part in ('fronts', 'service', 'small', 'verge'):
    if part in want and os.path.exists(f'{HERE}/{part}.py'): __import__(part).run(P); tick(part)
if 'lots' in want:
    for n in LOTS:
        if LOTS[n]['use'] in ('big', 'back', 'far'): big.rim(P, n)
    tick('rims')
CACHE = os.environ.get('MALLS_CACHE')                                           # a file: the state before the finishing steps is kept there; `lay.py resume` goes on from it
if CACHE and not {'resume', 'write'} & {*want}: pickle.dump(P, open(CACHE, 'wb'))
if 'resume' in want: P = pickle.load(open(CACHE, 'rb')); want += ['finish']
if 'write' in want: P = pickle.load(open(CACHE + '.done', 'rb'))
if 'finish' in want:
    import settle, finish, wear
    BIG = shapely.union_all([L['g'] for L in LOTS.values() if L['use'] in ('big', 'back', 'far', 'yard')]).buffer(3); shapely.prepare(BIG); spot = finish.spot
    def flat_spot(P, x, y):
        """In the great lots, in truck yards and close to a lane only what lies in the ground: a mended place, a drain, a hatched corner. Elsewhere as downtown."""
        if not BIG.contains(Point(x, y)) and STB.distance(Point(x, y)) > 3.4: return spot(P, x, y)
        R = P.R; h = R.uniform(0, 180); o = R.random(); P.patch(x, y, h, R.uniform(1.6, 3), R.uniform(3, 6.5), R.choice(('asphalt_patch', 'asphalt_new'))); P.put('drain' if o < .6 else 'manhole', *turn(x, y, h, R.uniform(-1, 1), 5), h, clear=False)
    finish.spot = flat_spot; finish.reach = lambda P, k: True                  # settle tests afterwards whether every car still gets in
    settle.run(P); tick('settled'); finish.run(P); tick('filled'); settle.run(P); tick('settled again'); wear.run(P); settle.run(P); tick('finish'); CACHE and pickle.dump(P, open(CACHE + '.done', 'wb'))
P.trees[:] = [t for t in P.trees if int(kind(t[1], t[2])) not in (STREET, BUILDING, WALK)]
for k, v in paving(P).items(): setattr(P, k, v)
OUT = HERE + '/out/malls.json'; P.save(OUT); J = json.load(open(OUT)); J['trees'], J['shrubs'] = P.trees, P.shrubs
J['about'].update(trees='[name in town/flora/out3, x, y, heading, height in metres, seed]: scale the model to that height', shrubs='the same', walks=J['about']['walks'].replace('It takes the place of the walk and asphalt cells of the map.', 'The map shows no walks and no lots here: this is a layout of ours, not a survey.'), lawn='empty here', beds='empty here', fill='all of `walks`: the map shows open ground there')
def guard_drive_throughs(rows):
    """Keep posts beside the order points and on the traffic side of service props.
    Work after seeded layout so the new solid positions cannot reroll later lots.
    Match both original positions so a changed layout needs a fresh review.
    """
    guards = (
        # Original post, protected fixture, metres right and ahead of the fixture.
        ((-2873.684, 3446.948), ('order_post', -2869.75, 3444.527), -1.9, -1.55),
        ((-3438.167, 3821.025), ('order_post', -3434.924, 3820.025), -1.9, -1.25),
        ((-2851.528, 3442.67), ('kegs', -2857.217, 3447.737), 0, 2.1),
        ((-3418.239, 3814.829), ('dumpster_small', -3423.929, 3818.645), 0, 3.1),
    )
    placed = {tuple(row[:3]): row for row in rows}
    for xy, fixture, right, ahead in guards:
        post = placed.get(('bollard_pipe', *xy))
        anchor = placed.get(fixture)
        if post and anchor and post[7].get('front'):
            post[1:3] = [round(v, 3) for v in turn(*anchor[1:4], right, ahead)]


guard_drive_throughs(J['placements'])
# Keep the rear post at the edge of the service paving and the row of
# three together on the opposite verge. The near verge meets the building.
verge = {
    ('bollard_pipe', -3129.378, 3599.128, 355313): (-3132.098, 3596.408),
    ('bollard_pipe', -2860.157, 3471.574, 861236): (-2865.677, 3476.044),
    ('bollard_pipe', -2862.719, 3467.875, 349308): (-2868.239, 3472.345),
    ('bollard_pipe', -2865.281, 3464.175, 965926): (-2870.801, 3468.645),
}
for post in J['placements']:
    xy = verge.get((*post[:3], post[6]))
    if xy:
        post[1:3] = xy

import ramps; ramps.write(ramps.apply(J), OUT)
print({k: len(v) for k, v in J.items()}, round(os.path.getsize(OUT) / 1e6, 2), 'MB')
from collections import Counter; print(Counter((l[0].split(' ')[0], l[1], l[4].split(' ', 1)[-1] if l[4][0].isdigit() else l[4]) for l in P.lost).most_common(25))
