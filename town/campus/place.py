"""Draws the whole plan and saves out/campus.json:   town/geo/run.sh py ../campus/place.py   (about two minutes; the steps before it are cached in out/cache)"""
import plan, paving, time
P = plan.Plan(); t = time.time(); paving.build(P)
try: import planting
except ImportError: planting = None
if planting: planting.build(P)
P.save(plan.D + '/out/campus.json'); from collections import Counter
print({k: len(getattr(P, k)) for k in ('items', 'flats', 'bays', 'doors', 'walks', 'paths', 'lawn', 'trees', 'shrubs')}, f'{plan.os.path.getsize(plan.D + "/out/campus.json") / 1e6:.1f} MB, {time.time() - t:.0f} s')
print(Counter(i[0] for i in P.items)); L = Counter((l[0], l[1], l[4].split(' toa')[0][:28]) for l in P.lost); print('not placed', len(P.lost), L.most_common(25))
