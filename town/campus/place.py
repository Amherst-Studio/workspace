"""Draws the whole plan and saves out/campus.json:   town/geo/run.sh py ../campus/place.py   [--planting: keep the last paving]"""
import plan, paving, time
import sys, pickle; t = time.time(); f = plan.D + '/out/cache/paved.pkl'
if '--planting' in sys.argv: P = pickle.load(open(f, 'rb'))
else: P = plan.Plan(); paving.build(P); pickle.dump(P, open(f, 'wb'))
try: import planting
except ImportError: planting = None
if planting: planting.build(P)
P.save(plan.D + '/out/campus.json'); from collections import Counter
import importlib.util
def load():
    s = importlib.util.spec_from_file_location('campus_check', plan.D + '/check.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
check = load()
for turn_ in range(3):                                                                                                # what still narrows a walk is taken away again
    check.bad.clear(); check.walks(); check.overlaps(); C = set(check.CUT)
    for s in check.bad.get('solid things overlap', []): C |= {('item', k) for k, i in enumerate(P.items) if check.tag(i) == s.split(' and ')[1]}
    if not C: break
    print('taken away', Counter(P.items[k][0] if t == 'item' else 'a tree' for t, k in C)); P.items = [i for k, i in enumerate(P.items) if ('item', k) not in C]; P.trees = [i for k, i in enumerate(P.trees) if ('tree', k) not in C]; P.save(plan.D + '/out/campus.json'); check = load()
print({k: len(getattr(P, k)) for k in ('items', 'flats', 'bays', 'doors', 'walks', 'paths', 'lawn', 'trees', 'shrubs')}, f'{plan.os.path.getsize(plan.D + "/out/campus.json") / 1e6:.1f} MB, {time.time() - t:.0f} s')
print(Counter(i[0] for i in P.items)); L = Counter((l[0], l[1], l[4].split(' toa')[0][:28]) for l in P.lost); print('not placed', len(P.lost), L.most_common(25))
