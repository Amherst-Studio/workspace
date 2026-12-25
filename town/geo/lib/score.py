"""Match of a finished model with the laser scan.   ./run.sh py lib/score.py <record id>"""
import json, os, sys
import numpy as np
import scan
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
i = sys.argv[1]
r = next(r for r in json.load(open(G + '/records/buildings.json')) if r['id'] == i)
p = np.load(f'{G}/scan/{i}.npz')['p'] / 100.
t = np.load(f'{G}/out/landmarks/{i}.npz')['pos0'].reshape(-1, 3, 3)
e, L, N, inn = scan.compare(r, p, t)
print(e, '(wanted: match 0.90 or more, offset within 0.3)')
d = np.where(inn & (L > -1e8) & (N > -1e8), N - L, np.nan)
print('model minus scan in metres, coarse map, north at the top as the scan grid runs:')
k = max(1, max(d.shape) // 24)
for v in range(0, d.shape[0], k):
    print(' '.join('  .  ' if np.isnan(d[v:v+k, u:u+k]).all() else f'{np.nanmedian(d[v:v+k, u:u+k]):+5.1f}' for u in range(0, d.shape[1], k)))
