"""Do the models stand on the same wheels as the physics? Prints a table; changes nothing.   town/geo/run.sh py ../vehicles/compare.py
Compared: wheelbase, track of each axle (for twin wheels the middle of the pair) and wheel radius. More than 3 cm apart counts as a difference."""
import json, os
D = os.path.dirname(os.path.abspath(__file__)); V = json.load(open(D + '/specs.json'))['vehicles']; OLD = dict(fireengine='fire_engine', townbus='bus'); LIMIT = .03   # the physics rows are to take over the names of the models
if __name__ == '__main__':
    print('| Vehicle | | Model | Physics | Model minus physics, cm |\n|---|---|---|---|---|'); none = []; same = []
    for n, e in V.items():
        if 'shape' not in e: continue
        p = e.get('physics') or V.get(OLD.get(n), {}).get('physics')
        if not p or 'sockets' not in p: none.append(n); continue
        s = e['shape']; W = {q: s['parts']['wheel_' + q]['pivot'] for q in ('fr', 'fl', 'rr', 'rl')}; k = p['sockets']; r = s['wheel_radius']                    # sockets: x right, y up, z forward; front pair first
        T = [('wheelbase', W['fr'][1] - W['rr'][1], k[0][2] - k[2][2]), ('track, front', W['fr'][0] - W['fl'][0], k[0][0] - k[1][0]), ('track, rear', W['rr'][0] - W['rl'][0], k[2][0] - k[3][0]), ('wheel radius, front', r, p['radius'][0]), ('wheel radius, rear', r, p['radius'][1])]
        bad = [(w, a, b) for w, a, b in T if abs(a - b) > LIMIT]; same += [] if bad else [n]
        for w, a, b in bad: print(f'| {n} | {w} | {a:.3f} | {b:.3f} | {(a - b) * 100:+.1f} |')
    print('\nWithin 3 cm in everything: ' + (', '.join(same) or 'none') + '.\nNo physics row with wheels yet: ' + ', '.join(none) + '.')
