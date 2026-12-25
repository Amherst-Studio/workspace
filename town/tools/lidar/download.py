"""Raw LAZ nodes (levels 7+) to the external drive. Runs ~55 s, exit 3 while work remains."""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from common import *
assert os.path.isdir(places.DATA), 'no folder for the scans: connect the external drive or set AMHERST_DATA'
nodes = json.load(open(W + '/nodes.json'))
want = sorted(k for k in nodes if int(k.split('-')[0]) >= 7)
d = f'{EXT}/{PROJECT}/ept-data'
os.makedirs(d, exist_ok=True)
have = {f[:-4] for f in os.listdir(d) if f.endswith('.laz')}
todo = [k for k in want if k not in have]
size = sum(os.path.getsize(f'{d}/{f}') for f in os.listdir(d))
if size > 11.8e9:
    sys.exit('cap reached')
t0 = time.time(); n = 0
with ThreadPoolExecutor(24) as ex:
    pend = set(); it = iter(todo)
    while True:
        while len(pend) < 48 and time.time() - t0 < 50:
            k = next(it, None)
            if k is None:
                break
            pend.add(ex.submit(fetch, f'ept-data/{k}.laz'))
        if not pend:
            break
        done, pend = wait(pend, return_when=FIRST_COMPLETED)
        for f in done:
            size += os.path.getsize(f.result()); n += 1
        if size > 11.8e9:
            break
print(f'got {n}, have {len(have)+n}/{len(want)}, {size/1e9:.2f} GB', flush=True)
sys.exit(0 if len(have) + n >= len(want) else 3)
