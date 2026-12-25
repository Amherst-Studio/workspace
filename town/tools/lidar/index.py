"""Walk the hierarchy for nodes over buildings; write nodes.json {key:count}. Resumable."""
import sys, json, time, collections
from concurrent.futures import ThreadPoolExecutor
from common import *
e = ept()
B = [b for b in records() if not too_new(b)]
boxes = np.array([bbox3857(b) for b in B])
def hit(k):
    x, y, z, w = node_box(e, k)
    if z > 400 or z + w < -20:
        return False
    return bool(np.any((x <= boxes[:, 2]) & (x + w >= boxes[:, 0]) & (y <= boxes[:, 3]) & (y + w >= boxes[:, 1])))
nodes, t0 = {}, time.time()
todo = ['0-0-0-0']
with ThreadPoolExecutor(8) as ex:
    while todo:
        files = list(ex.map(lambda n: fetch('ept-hierarchy/' + n + '.json'), todo))
        nxt = []
        for n, f in zip(todo, files):
            for k, c in json.load(open(f)).items():
                if not hit(k):
                    continue
                if c == -1:
                    nxt.append(k)
                elif c > 0:
                    nodes[k] = c
        todo = nxt
        print('hierarchy', len(nodes), 'nodes', len(todo), 'pending', f'{time.time()-t0:.0f}s', flush=True)
json.dump(nodes, open(W + '/nodes.json', 'w'))
by = collections.Counter(); pts = collections.Counter()
for k, c in nodes.items():
    l = int(k.split('-')[0]); by[l] += 1; pts[l] += c
for l in sorted(by):
    print(l, by[l], pts[l])
