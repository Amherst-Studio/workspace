"""Decode downloaded nodes and keep only points near buildings (external drive). Resumable, ~55 s, exit 3 while work remains.
The LAZ decoder is laspy, which uv fetches the first time."""
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../geo/lib'));import places;os.makedirs(places.SCRATCH,exist_ok=True)
import os, sys, time, glob, json
if 'laspy' not in sys.modules:
    try:
        import laspy
    except ImportError:
        import subprocess
        os.environ.pop('PYTHONPATH', None)
        sys.exit(subprocess.call(['uv', 'run', '-q', '--no-project', '--python', '3.12'] + [x for p in ('numpy', 'shapely', 'pyproj', 'laspy[lazrs]') for x in ('--with', p)] + ['python', '-B', __file__] + sys.argv[1:]))
sys.path[:0]=[places.TOWN+'/tools/lidar',places.GEO+'/lib']
import numpy as np, laspy
from common import *
src,out=f'{EXT}/{PROJECT}/ept-data',places.SCRATCH+'/ext'
B=[b for b in json.load(open(G+'/records/buildings.json')) if b['protected']]
want=json.load(open(places.SCRATCH+'/nodes_locked.json'))
K,N=map(int,sys.argv[1].split(','))
todo=[k for k in want[K::N] if not os.path.exists(f'{out}/{k}.npy') and os.path.exists(f'{src}/{k}.laz')]
print(len(want),'nodes, mine to do',len(todo),flush=True)
boxes = np.array([bbox3857(b) for b in B])
RES = 1.5
x0, y0 = boxes[:, 0].min(), boxes[:, 1].min()
mask = np.zeros((int((boxes[:, 3].max() - y0) / RES) + 2, int((boxes[:, 2].max() - x0) / RES) + 2), bool)
for a, b, c, d in boxes:
    mask[int((b - y0) / RES):int((d - y0) / RES) + 1, int((a - x0) / RES):int((c - x0) / RES) + 1] = True
t0 = time.time()
n = 0
for k in todo:
    if time.time() - t0 > 80:
        break
    l = laspy.read(f'{src}/{k}.laz', laz_backend=laspy.LazBackend.Lazrs)
    x, y = np.asarray(l.x), np.asarray(l.y)
    i, j = ((y - y0) / RES).astype(int), ((x - x0) / RES).astype(int)
    q = (i >= 0) & (j >= 0) & (i < mask.shape[0]) & (j < mask.shape[1]) & (np.asarray(l.withheld) == 0)
    q[q] = mask[i[q], j[q]]
    lon, lat = FROM3857.transform(x[q], y[q])
    cls = np.asarray(l.classification)[q]
    last = np.asarray(l.return_number)[q] == np.asarray(l.number_of_returns)[q]
    a = np.empty(int(q.sum()), dtype=[('x', 'f4'), ('s', 'f4'), ('z', 'f4'), ('c', 'u1'), ('last', 'u1')])
    a['x'], a['s'], a['z'], a['c'], a['last'] = (lon + 72.515) * 82350, (42.39 - lat) * 111090, np.asarray(l.z)[q], cls, last
    np.save(f'{out}/{k}.part.npy', a[~np.isin(cls, (7, 18))])
    os.replace(f'{out}/{k}.part.npy', f'{out}/{k}.npy')
    n += 1
left = sum(not os.path.exists(f'{out}/{k}.npy') for k in want)
print(f'extracted {n}, {left} of {len(want)} left', flush=True)
sys.exit(3 if left else 0)
